#!/usr/bin/env python3
"""Report Git signing configuration and signer reachability, read-only.

Checks which config scope sets each signing value, whether the signing program
exists, and for SSH whether the agent answers and holds the configured key.
Key values, key comments and agent output are never printed. It never signs,
unlocks, writes config, runs `op`, or runs gpg.

A clean result does not prove that signing works, and a problem here does not
prove that it is broken: only the real signed Git command does. It cannot see
whether 1Password is locked or its SSH agent setting is on. `op-ssh-sign` talks
to the 1Password app, so agent results do not apply to it.

Exit codes: 0 no problem found, 1 problems found, 2 error.
"""

from __future__ import annotations

import argparse
import base64
import binascii
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path

KEYS = (
    "gpg.format", "gpg.program", "gpg.openpgp.program", "gpg.x509.program", "gpg.ssh.program",
    "gpg.ssh.defaultKeyCommand", "gpg.ssh.allowedSignersFile", "user.signingKey",
    "commit.gpgSign", "tag.gpgSign", "push.gpgSign",
)
PRIVATE = {"user.signingKey", "gpg.ssh.defaultKeyCommand"}
DEFAULT_PROGRAM = {"openpgp": "gpg", "ssh": "ssh-keygen", "x509": "gpgsm"}
PUBLIC_KEY = re.compile(r"(?:ssh-|ecdsa-|sk-)[\w@.-]+\s+([A-Za-z0-9+/=]+)")


class DiagnoseError(Exception):
    pass


def run(command, cwd=None):
    """Return (exit code, stdout). Missing programs and timeouts give code None."""
    try:
        proc = subprocess.run(command, cwd=cwd, text=True, capture_output=True, timeout=10, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        return None, ""
    return proc.returncode, proc.stdout


def read_config(repo, runner=run):
    """Return {key: [(scope, origin, value)]}; the last entry is the effective one."""
    config = {}
    for key in KEYS:
        code, out = runner(["git", "config", "--show-scope", "--show-origin", "-z", "--get-all", key], repo)
        if code not in (0, 1):
            raise DiagnoseError("could not read Git config (Git 2.26 or later is needed)")
        fields = out.split("\0")[:-1]
        config[key] = [tuple(fields[i:i + 3]) for i in range(0, len(fields), 3)]
    return config


def fingerprint(text):
    match = PUBLIC_KEY.search(text)
    if not match:
        return None
    try:
        blob = base64.b64decode(match.group(1), validate=True)
    except (binascii.Error, ValueError):
        return None
    return "SHA256:" + base64.b64encode(hashlib.sha256(blob).digest()).decode().rstrip("=")


def signing_key(value, fmt, repo):
    """Describe the key without showing it."""
    if not value:
        return {"kind": "unset"}
    if fmt != "ssh":
        return {"kind": "key id or user id"}
    if value.startswith("key::") or PUBLIC_KEY.match(value):
        return {"kind": "literal public key", "fingerprint": fingerprint(value)}
    path = Path(repo, os.path.expanduser(value))
    result = {"kind": "key file", "exists": path.is_file(), "fingerprint": None}
    public = path if path.suffix == ".pub" else Path(f"{path}.pub")
    if public.is_file():
        result["fingerprint"] = fingerprint(public.read_text(errors="replace"))
    if path.is_file():
        own = fingerprint(path.read_text(errors="replace"))
        # Given a public key file, ssh-keygen also tries the private key beside it (NAME.pub -> NAME).
        result["fingerprint"] = own or result["fingerprint"]
        result["private_key_on_disk"] = own is None or (path.suffix == ".pub" and path.with_suffix("").is_file())
    return result


def agent_state(key, environ, runner=run):
    socket = environ.get("SSH_AUTH_SOCK")
    if not socket:
        return {"status": "SSH_AUTH_SOCK is not set"}
    try:
        if not stat.S_ISSOCK(os.stat(socket).st_mode):
            return {"status": "SSH_AUTH_SOCK is not a socket"}
    except OSError:
        return {"status": "SSH_AUTH_SOCK points to a missing path"}
    code, out = runner(["ssh-add", "-l", "-E", "sha256"])
    if code == 1:
        return {"status": "agent has no keys", "keys": 0}
    if code != 0:
        return {"status": "agent did not answer"}
    prints = set(re.findall(r"SHA256:[A-Za-z0-9+/]+", out))
    held = key["fingerprint"] in prints if key.get("fingerprint") else None
    return {"status": "ok", "keys": len(prints), "holds_signing_key": held}


def diagnose(repo=".", environ=None, runner=run):
    environ = os.environ if environ is None else environ
    if not Path(repo).is_dir():
        raise DiagnoseError(f"not a directory: {repo}")
    code, _ = runner(["git", "rev-parse", "--git-dir"], repo)
    if code is None:
        raise DiagnoseError("git is not available")
    if code:
        raise DiagnoseError(f"not a Git repository: {repo}")
    config = read_config(repo, runner)

    def value(key):
        return config[key][-1][2] if config[key] else None

    problems = []
    fmt = value("gpg.format") or "openpgp"
    if fmt not in DEFAULT_PROGRAM:
        raise DiagnoseError("gpg.format is not openpgp, ssh or x509")
    configured = value(f"gpg.{fmt}.program") or (value("gpg.program") if fmt == "openpgp" else None)
    program = os.path.expanduser(configured or DEFAULT_PROGRAM[fmt])
    resolved = shutil.which(program, path=environ.get("PATH"))
    if not resolved:
        problems.append(f"signing program not found or not executable: {program}")

    for key, entries in config.items():
        if len({entry[2] for entry in entries}) > 1:
            scopes = " then ".join(entry[0] for entry in entries)
            problems.append(f"{key} has different values in {scopes}; the last one applies")

    key = signing_key(value("user.signingKey"), fmt, repo)
    uses_1password = Path(program).name.startswith("op-ssh-sign")
    agent = None
    if fmt == "ssh":
        if key["kind"] == "unset" and not value("gpg.ssh.defaultKeyCommand"):
            problems.append("neither user.signingKey nor gpg.ssh.defaultKeyCommand is set")
        if key.get("exists") is False:
            problems.append("user.signingKey names a file that does not exist")
        if not uses_1password:
            agent = agent_state(key, environ, runner)
            needs_agent = key["kind"] == "literal public key" or key.get("private_key_on_disk") is False
            if needs_agent and agent["status"] != "ok":
                problems.append(f"the key must come from the agent, but {agent['status']}")
            elif needs_agent and agent.get("holds_signing_key") is False:
                problems.append("the agent does not hold the configured signing key")
    not_checked = ["whether a signature can be made: retry the signed Git command"]
    if uses_1password:
        not_checked.append("1Password lock state and SSH agent setting: ask the user")
    if fmt == "openpgp":
        not_checked.append("GPG secret key, expiry and pinentry")
        if not environ.get("GPG_TTY"):
            not_checked.append("GPG_TTY is unset, which breaks terminal pinentry")
    return {
        "format": fmt,
        "program": {"configured": configured, "default": configured is None, "resolved": resolved},
        "signing_key": key,
        "agent": agent,
        "config": {
            name: [{"scope": scope, "origin": origin, "value": "<set>" if name in PRIVATE else shown}
                   for scope, origin, shown in entries]
            for name, entries in config.items() if entries
        },
        "problems": problems,
        "not_checked": not_checked,
    }


def print_text(report):
    program = report["program"]
    print(f"format: {report['format']}")
    print(f"program: {program['configured'] or '(default)'} -> {program['resolved'] or 'NOT FOUND'}")
    print("signing key: " + ", ".join(f"{k} {v}" for k, v in report["signing_key"].items()))
    if report["agent"]:
        print("agent: " + ", ".join(f"{k} {v}" for k, v in report["agent"].items()))
    print("config:")
    for name, entries in report["config"].items():
        for entry in entries:
            print(f"  {name} = {entry['value']} ({entry['scope']}, {entry['origin']})")
    print("problems:" if report["problems"] else "problems: none found")
    for item in report["problems"]:
        print(f"  - {item}")
    print("not checked:")
    for item in report["not_checked"]:
        print(f"  - {item}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("repo", nargs="?", default=".", help="repository path (default: current directory)")
    parser.add_argument("--json", action="store_true", help="print JSON")
    args = parser.parse_args(argv)
    try:
        report = diagnose(args.repo)
    except (DiagnoseError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2)) if args.json else print_text(report)
    return 1 if report["problems"] else 0


if __name__ == "__main__":
    sys.exit(main())
