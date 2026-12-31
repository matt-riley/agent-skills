#!/usr/bin/env python3
"""Generate and verify SHA-256 manifests, audit dependency pins, gate promotion.

Commands:
  generate DIR   write DIR/INTEGRITY.json (the only command that writes; it
                 refuses to replace an existing manifest without --force)
  verify DIR     compare DIR with its manifest: MISSING, MODIFIED, UNTRACKED
  audit DIR      list dependencies that are not pinned to an exact version
  gate DIR       verify, required files and audit together, for promotion

Limits:
  - The manifest is not a signature. Someone who can change the package can
    regenerate INTEGRITY.json too, so pass --manifest a copy from a trusted place.
  - .git, __pycache__, node_modules, .venv, .pytest_cache, .DS_Store and
    Thumbs.db are never hashed. Excluded directories that exist are listed.
  - Symbolic links inside the package are an error, because their targets can
    change outside it.
  - audit reads package.json, requirements*.txt, pyproject.toml (Python 3.11+)
    and .mcp.json at the top of DIR. It does not read lockfiles or nested
    packages, and it does not look up known vulnerabilities.

Exit codes: 0 pass, 1 findings, 2 error or a check that could not be completed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

MANIFEST = "INTEGRITY.json"
EXCLUDE_DIRS = {".git", "__pycache__", "node_modules", ".venv", ".pytest_cache"}
EXCLUDE_FILES = {".DS_Store", "Thumbs.db"}
PLUGIN_MANIFESTS = (".github/plugin/plugin.json", ".claude-plugin/plugin.json")
HEX_DIGEST = re.compile(r"^[0-9a-f]{64}$")
EXACT_NPM = re.compile(r"^=?v?\d+\.\d+\.\d+(?:[-+][\w.+-]+)?$")
FULL_SHA = re.compile(r"(?:#|@)[0-9a-f]{40}\b", re.I)


class CheckError(Exception):
    """A check could not be completed, so the result must not count as a pass."""


def hash_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def raise_error(error):
    raise error


def hash_tree(root):
    """Return ({relative path: digest}, [excluded directories])."""
    files, excluded = {}, []
    for folder, dirs, names in os.walk(root, onerror=raise_error):
        base = Path(folder)
        for name in list(dirs):
            path = base / name
            if name in EXCLUDE_DIRS:
                excluded.append(path.relative_to(root).as_posix())
                dirs.remove(name)
            elif path.is_symlink():
                raise CheckError(f"symbolic link in package: {path.relative_to(root).as_posix()}")
        for name in names:
            path = base / name
            rel = path.relative_to(root).as_posix()
            if name in EXCLUDE_FILES or rel == MANIFEST:
                continue
            if path.is_symlink() or not path.is_file():
                raise CheckError(f"not a regular file: {rel}")
            files[rel] = hash_file(path)
    return dict(sorted(files.items())), sorted(excluded)


def chain_hash(files):
    return hashlib.sha256("".join(files[key] for key in sorted(files)).encode("ascii")).hexdigest()


def generate(root):
    files, excluded = hash_tree(root)
    if not files:
        raise CheckError(f"no files to hash in {root}")
    return {
        "plugin_name": root.name,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "algorithm": "sha256",
        "file_count": len(files),
        "files": files,
        "manifest_hash": chain_hash(files),
    }, excluded


def load_json(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        raise CheckError(f"{path.name} is not valid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise CheckError(f"{path.name} must hold a JSON object")
    return data


def verify(root, manifest_path=None):
    path = Path(manifest_path) if manifest_path else root / MANIFEST
    if not path.is_file():
        raise CheckError(f"manifest not found: {path}")
    manifest = load_json(path)
    recorded = manifest.get("files")
    if (
        manifest.get("algorithm") != "sha256"
        or not isinstance(recorded, dict) or not recorded
        or not all(isinstance(v, str) and HEX_DIGEST.match(v) for v in recorded.values())
    ):
        raise CheckError("manifest needs algorithm sha256 and a non-empty map of file digests")
    if manifest.get("manifest_hash") != chain_hash(recorded) or manifest.get("file_count") != len(recorded):
        raise CheckError("manifest_hash or file_count does not match the recorded files; the manifest was edited")
    current, excluded = hash_tree(root)
    errors = [f"MISSING: {rel}" for rel in recorded if rel not in current]
    errors += [f"MODIFIED: {rel}" for rel in recorded if rel in current and current[rel] != recorded[rel]]
    errors += [f"UNTRACKED: {rel}" for rel in current if rel not in recorded]
    return {"passed": not errors, "errors": errors, "file_count": len(recorded), "not_checked": excluded}


def finding(source, package, version, fix, severity="MEDIUM"):
    return {"file": source, "package": package, "version": version, "severity": severity, "fix": fix}


def npm_pinned(spec):
    if spec.startswith(("workspace:", "file:", "link:")):
        return True
    if spec.startswith("npm:"):
        spec = spec.rpartition("@")[2]
    return bool(EXACT_NPM.match(spec) or FULL_SHA.search(spec))


def audit_package_json(path):
    data = load_json(path)
    for section in ("dependencies", "devDependencies", "optionalDependencies"):
        for name, spec in (data.get(section) or {}).items():
            if not npm_pinned(str(spec)):
                loose = spec in ("", "*", "latest", "next")
                yield finding(path.name, name, spec, "pin an exact version or full commit", "HIGH" if loose else "MEDIUM")


def audit_requirement(source, line):
    """Check one PEP 508 requirement. Hashes and environment markers are ignored."""
    spec = re.split(r"\s+--|;", line, maxsplit=1)[0].strip()
    name = re.split(r"[\s\[<>=!~@;]", spec, maxsplit=1)[0]
    if FULL_SHA.search(spec) or "#sha256=" in spec or re.search(r"={2,3}\s*[^\s,*]+$", spec):
        return
    bare = not re.search(r"[<>=~@]", spec)
    yield finding(source, name, spec, "pin with == or a full commit", "HIGH" if bare else "MEDIUM")


def audit_requirements(path, notes):
    text = re.sub(r"\\\n", " ", path.read_text(encoding="utf-8"))
    for line in text.splitlines():
        line = re.sub(r"(?:^|\s)#.*$", "", line).strip()
        if line.startswith(("-e", "--editable")):
            line = re.sub(r"^(?:-e|--editable)[\s=]+", "", line)
            if "://" not in line or FULL_SHA.search(line):
                continue
            yield finding(path.name, line, line, "pin a full commit")
        elif re.match(r"(?:-r|-c|--requirement|--constraint)\b", line):
            notes.append(f"{path.name}: included file was not followed: {line}")
        elif line and not line.startswith("-"):
            yield from audit_requirement(path.name, line)


def audit_pyproject(path):
    try:
        import tomllib
    except ImportError as exc:
        raise CheckError("pyproject.toml needs Python 3.11 or later") from exc
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        raise CheckError(f"pyproject.toml is not valid TOML: {exc}") from exc
    project = data.get("project", {})
    groups = [data.get("build-system", {}).get("requires", []), project.get("dependencies", [])]
    groups += list(project.get("optional-dependencies", {}).values()) + list(data.get("dependency-groups", {}).values())
    for group in groups:
        for item in group:
            if isinstance(item, str):
                yield from audit_requirement(path.name, item)
    poetry = data.get("tool", {}).get("poetry", {})
    tables = [poetry.get("dependencies", {}), poetry.get("dev-dependencies", {})]
    tables += [group.get("dependencies", {}) for group in poetry.get("group", {}).values()]
    for table in tables:
        for name, spec in table.items():
            if name == "python" or (isinstance(spec, dict) and "path" in spec):
                continue
            if isinstance(spec, dict) and re.match(r"^[0-9a-f]{40}$", str(spec.get("rev", ""))):
                continue
            version = str(spec.get("version", "") if isinstance(spec, dict) else spec)
            if not re.match(r"^(?:==\s*)?\d[\w.+!-]*$", version):
                yield finding(path.name, name, version or "unversioned", "pin an exact version or full commit")


PYTHON_LAUNCHERS = ("uvx", "pipx")
# Options that name a package to install, and other options that take a value.
PACKAGE_OPTIONS = {"npm": ("-p", "--package"), "python": ("--from", "--with", "--spec")}
VALUE_OPTIONS = {"npm": ("-c", "--call", "--registry"), "python": ("-p", "--python", "--index", "--index-url", "--default-index")}


def launcher_packages(ecosystem, args):
    """Return the packages a launcher installs, leaving out arguments for the server itself."""
    packages, command, main_named = [], None, False
    words = iter(args)
    for word in words:
        option, equals, value = word.partition("=")
        if option in PACKAGE_OPTIONS[ecosystem]:
            packages.append(value if equals else next(words, ""))
            main_named = main_named or option != "--with"
        elif option in VALUE_OPTIONS[ecosystem]:
            if not equals:
                next(words, "")
        elif not word.startswith("-") and word not in ("dlx", "run", "exec"):
            command = word
            break
    if not main_named:
        packages.insert(0, command or "unknown package")
    return packages


def launcher_pinned(ecosystem, package):
    if FULL_SHA.search(package):
        return True
    if ecosystem == "python":
        return bool(re.search(r".(?:@|==)\d+(?:\.\d+)+[\w.+-]*$", package))
    name, _, version = package.rpartition("@")
    return bool(name and EXACT_NPM.match(version))


def audit_mcp(path, notes):
    """Check packages that MCP launchers download at start-up."""
    for name, server in (load_json(path).get("mcpServers") or {}).items():
        command = Path(str(server.get("command", ""))).name if isinstance(server, dict) else ""
        args = [str(arg) for arg in server.get("args", [])] if command else []
        if command == "docker":
            if not any("@sha256:" in arg for arg in args):
                yield finding(path.name, name, "docker image", "pin the image by @sha256 digest")
            continue
        if command not in ("npx", "bunx", "pnpm", "yarn", *PYTHON_LAUNCHERS):
            notes.append(f"{path.name}: server {name} runs {command or 'a remote URL'}; its version was not checked")
            continue
        ecosystem = "python" if command in PYTHON_LAUNCHERS else "npm"
        for package in launcher_packages(ecosystem, args):
            if launcher_pinned(ecosystem, package):
                continue
            severity = "HIGH" if "@latest" in package or not re.search(r".[@=<>~]", package) else "MEDIUM"
            yield finding(path.name, name, package, "pin the package to an exact version", severity)


def audit(root):
    findings, notes, files = [], [], []
    readers = [("package.json", audit_package_json), ("pyproject.toml", audit_pyproject),
               (".mcp.json", lambda path: audit_mcp(path, notes))]
    readers += [(path.name, lambda path: audit_requirements(path, notes)) for path in sorted(root.glob("requirements*.txt"))]
    for name, reader in readers:
        if (root / name).is_file():
            files.append(name)
            findings += reader(root / name)
    if not files:
        notes.append("no supported dependency files found")
    return {"passed": not findings, "findings": findings, "files": files, "not_checked": notes}


def gate(root, manifest_path=None, required=("README.md",)):
    """Run every promotion check. A check that errors fails the gate."""
    def attempt(check):
        try:
            return check()
        except (CheckError, OSError, UnicodeDecodeError) as exc:
            return {"passed": False, "error": str(exc)}

    missing = [name for name in required if not (root / name).is_file()]
    if not any((root / name).is_file() for name in PLUGIN_MANIFESTS):
        missing.append(" or ".join(PLUGIN_MANIFESTS))
    checks = {
        "integrity": attempt(lambda: verify(root, manifest_path)),
        "required_files": {"passed": not missing, "missing": missing},
        "pinned_deps": attempt(lambda: audit(root)),
    }
    return {"passed": all(check["passed"] for check in checks.values()), "checks": checks}


def print_result(result, indent=""):
    for error in result.get("errors", []):
        print(f"{indent}{error}")
    for item in result.get("findings", []):
        print(f"{indent}{item['severity']} {item['file']}: {item['package']} ({item['version']}): {item['fix']}")
    for name in result.get("missing", []):
        print(f"{indent}MISSING REQUIRED: {name}")
    if result.get("error"):
        print(f"{indent}ERROR: {result['error']}")
    for note in result.get("not_checked", []):
        print(f"{indent}NOT CHECKED: {note}")
    for name, check in result.get("checks", {}).items():
        print(f"{name}: {'pass' if check['passed'] else 'FAIL'}")
        print_result(check, "  ")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("generate", "verify", "audit", "gate"):
        sub = commands.add_parser(name)
        sub.add_argument("dir", help="package directory")
        sub.add_argument("--json", action="store_true", help="print JSON")
        if name == "generate":
            sub.add_argument("--force", action="store_true", help="replace an existing manifest after review")
        if name in ("verify", "gate"):
            sub.add_argument("--manifest", help="trusted manifest to use instead of DIR/INTEGRITY.json")
        if name == "gate":
            sub.add_argument("--require", action="append", metavar="FILE",
                             help="required file, repeatable (default: README.md)")
    args = parser.parse_args(argv)
    try:
        root = Path(args.dir).resolve()
        if not root.is_dir():
            raise CheckError(f"not a directory: {args.dir}")
        if args.command == "generate":
            target = root / MANIFEST
            if target.exists() and not args.force:
                raise CheckError(f"{MANIFEST} exists; run verify, or use --force after reviewing the change")
            manifest, excluded = generate(root)
            target.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
            result = {"passed": True, "file_count": manifest["file_count"],
                      "manifest_hash": manifest["manifest_hash"], "not_checked": excluded}
        elif args.command == "verify":
            result = verify(root, args.manifest)
        elif args.command == "audit":
            result = audit(root)
        else:
            result = gate(root, args.manifest, args.require or ("README.md",))
    except (CheckError, OSError, UnicodeDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print_result(result)
        size = f" ({result['file_count']} files)" if "file_count" in result else ""
        print(f"{args.command}: {'PASS' if result['passed'] else 'FAIL'}{size}")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
