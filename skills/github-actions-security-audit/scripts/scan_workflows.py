#!/usr/bin/env python3
"""List candidate findings for the ten critical GitHub Actions vectors.

Reads .github/workflows/*.yml and every action.yml in a repository. Read-only.
It uses the network only with --verify-pins, which runs `gh api` GET requests.

Every result is a candidate for review. No candidates is not a pass. This does
not detect:
  - execution hidden in scripts, Make targets or external actions
  - taint passed through step or job outputs, files or shell variables
  - a remote fetch in one step that a later step runs
  - `if:` gates, environments, repository settings or organisation policy
  - permissions a reusable workflow inherits from its caller
The YAML reader is line-based. It handles block and flow mappings, sequences
and block scalars, and lists anything else (such as anchors) under "incomplete".

Exit codes: 0 nothing to review, 1 candidates, hardening items or incomplete
parsing, 2 error.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", ".worktrees"}
VECTORS = {
    1: "Template injection",
    2: "Fork code executed with privileges",
    3: "Fork-writable shared cache",
    4: "Impostor or unreachable action SHA",
    5: "Whole-context secrets dump",
    6: "Attacker-controlled GITHUB_ENV or GITHUB_PATH",
    7: "pull-requests: write on an untrusted trigger",
    8: "Credential files in caches or artifacts",
    9: "Unverified remote code execution",
    10: "Install scripts in a privileged job",
}
PRIVILEGED = {
    "pull_request_target", "workflow_run", "issue_comment",
    "pull_request_review", "pull_request_review_comment",
}
OUTSIDER = PRIVILEGED | {"issues", "discussion", "discussion_comment", "repository_dispatch"}

FULL_SHA = re.compile(r"^[0-9a-f]{40}$", re.I)
SHA_IN_TEXT = re.compile(r"\b[0-9a-f]{40}\b", re.I)
KEY = re.compile(r"""^("[^"]*"|'[^']*'|[^\s#:'"\[\]{},&*!|>%@`-][^:]*?|-[^\s:][^:]*?)\s*:(?:\s+(.*))?$""")
BLOCK = re.compile(r"^([|>])[+-]?\d?[+-]?$")
EXPR = re.compile(r"\$\{\{(.*?)\}\}", re.S)
UNTRUSTED = re.compile(
    r"\bgithub\.head_ref\b"
    r"|\bgithub\.event\.(?:issue|pull_request|discussion)\.(?:title|body)\b"
    r"|\bgithub\.event\.(?:comment|review)\.body\b"
    r"|\bgithub\.event\.pull_request\.head\.(?:ref|label)\b"
    r"|\bgithub\.event\.pull_request\.head\.repo\.(?:default_branch|description|homepage)\b"
    r"|\bgithub\.event\.[\w.*]*\blabels?\b[\w.*]*\.name\b"
    r"|\bgithub\.event\.[\w.*\[\]]*(?:head_commit|commits)\b[\w.*\[\]]*\.(?:message|name|email)\b"
    r"|\bgithub\.event\.workflow_run\.(?:head_branch|display_title)\b"
    r"|\bgithub\.event\.pages\b[\w.*\[\]]*\.page_name\b"
    r"|\bgithub\.event\.client_payload\b"
    r"|\bgithub\.event\.inputs\b"
    r"|(?<![\w.])inputs\.[\w-]+",
    re.I,
)
HEAD_REF = re.compile(
    r"github\.event\.pull_request\.(?:head\.(?:sha|ref|repo)|merge_commit_sha)"
    r"|github\.head_ref|github\.event\.workflow_run\.head_|refs/pull/", re.I)
COMPUTED_REF = re.compile(r"\b(?:steps|needs|inputs|env|github\.event\.client_payload)\.", re.I)
MANUAL_HEAD = re.compile(
    r"\bgh\s+pr\s+checkout\b|\bgit\b[^\n]*\b(?:fetch|pull|checkout)\b[^\n]*(?:\bpull/|pull_request\.head|head_ref)", re.I)
SECRET = re.compile(r"\bsecrets\s*(?:\.\s*([\w-]+)|\[)", re.I)
CONTEXT_DUMP = re.compile(r"tojson\(\s*(secrets|github|env)\s*\)", re.I)
CREDENTIAL_PATH = re.compile(
    r"\.npmrc|\.pypirc|\.netrc|\.git-credentials|\.docker\b|\.aws\b|\.kube\b|\.ssh\b|\.gnupg\b"
    r"|\.config/(?:gh|gcloud)\b|(?:^|/)\.env(?:\b|$)|\.pem\b|\.key\b|\.p12\b|\.pfx\b|\bid_(?:rsa|ed25519)\b", re.I)
WHOLE_PATH = re.compile(r"^(?:\.|\./|~|~/|\*\*|\./\*\*|\*\*/\*|~/\*\*|\$\{\{\s*github\.workspace\s*\}\}/?)$")

FETCHER = r"(?:curl|wget|irm|iwr|invoke-restmethod|invoke-webrequest)"
SHELL = r"(?:/\S*/)?(?:ba|z|da|k)?sh\b"
PIPE_TO_SHELL = re.compile(
    rf"\b{FETCHER}\b[^\n;]*(?<!\|)\|(?!\|)\s*(?:sudo\s+(?:-\S+\s+)*)?(?:env\s+(?:\S+=\S*\s+)*)?"
    rf"(?:{SHELL}|iex\b|invoke-expression\b|pwsh\b|(?:python[\d.]*|node|perl|ruby)(?:\s+-)?\s*(?:$|[|&;)]))", re.I)
SUBSTITUTED = re.compile(
    rf"<\(\s*{FETCHER}\b|(?:sh\s+-\w*c|\beval)\s+[\"']?(?:\$\(|`)\s*{FETCHER}\b|\biex\b[^\n]*\b{FETCHER}\b", re.I)
DIRECT_URL = re.compile(rf"(?:^|\s)(?:{SHELL}|deno\s+run|npx|bunx|uvx|source)\s+(?:-\S+\s+)*[\"']?https?://", re.I)
GIT_REMOTE = re.compile(r"\bgit\b[^\n]*\bclone\b|\bgit\b[^\n]*\bfetch\s+(?:-\S+\s+)*[\"']?(?:https?://|git@)", re.I)
PIP_GIT = re.compile(r"\bgit\+(?:https|ssh)://\S+", re.I)
GH_EXTENSION = re.compile(r"\bgh\s+(?:extension|ext)\s+install\b", re.I)
DOWNLOAD = re.compile(rf"\b{FETCHER}\b[^\n]*https?://", re.I)
RUN_DOWNLOADED = re.compile(
    r"\bchmod\s+(?:\S*\+\S*x|[0-7]*[1357])\b|(?:^|[\s;&])(?:(?:ba|z|da|k)?sh|python[\d.]*|node|source|\.)\s+[^\s-]\S*", re.I)
CHECKED = re.compile(r"sha(?:256|512)(?:sum)?\b|\bshasum\b|\bcosign\b|\bgpg\b[^\n]*--verify|attestation\s+verify", re.I)


# --- line-based YAML reader -------------------------------------------------

def strip_comment(value):
    """Remove a trailing comment that is outside quotes."""
    quote = None
    for i, ch in enumerate(value):
        if quote:
            if ch == quote:
                quote = None
        elif ch in "\"'" and (i == 0 or value[i - 1] in " [{,:"):
            quote = ch
        elif ch == "#" and (i == 0 or value[i - 1] in " \t"):
            return value[:i].rstrip()
    return value.rstrip()


def unquote(value):
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def split_flow(body):
    parts, depth, quote, current = [], 0, None, ""
    for ch in body:
        if quote:
            quote = None if ch == quote else quote
        elif ch in "\"'":
            quote = ch
        elif ch in "[{":
            depth += 1
        elif ch in "]}":
            depth -= 1
        if ch == "," and depth == 0 and not quote:
            parts.append(current)
            current = ""
        else:
            current += ch
    parts.append(current)
    return [part.strip() for part in parts if part.strip()]


def is_flow(value):
    return value[:1] in ("[", "{") and not value.startswith("{{")


def flow_open(value):
    """True while a flow collection or quoted scalar continues on the next line."""
    if value[:1] in ("'", '"'):
        return len(value) < 2 or value[-1] != value[0]
    return is_flow(value) and sum(map(value.count, "[{")) > sum(map(value.count, "]}"))


class Document:
    """Flat view of a YAML file: path tuple -> (value, line)."""

    def __init__(self, text):
        self.values = {}
        self.problems = []
        self._children = {}
        self._parse(text.splitlines())

    def add(self, path, value, line):
        for depth in range(len(path)):
            siblings = self._children.setdefault(path[:depth], [])
            if path[depth] not in siblings:
                siblings.append(path[depth])
        if value[:1] in ("&", "*") and re.match(r"^[&*][\w-]+", value):
            self.problems.append((line, "anchor or alias not expanded"))
        if is_flow(value):
            self.values[path] = ("", line)
            for index, part in enumerate(split_flow(value[1:-1])):
                match = KEY.match(part) if value[0] == "{" else None
                if match:
                    self.add(path + (unquote(match.group(1)),), (match.group(2) or "").strip(), line)
                elif value[0] == "[":
                    self.add(path + (index,), part, line)
                else:
                    self.problems.append((line, "flow mapping entry not parsed"))
            return
        self.values[path] = (unquote(value), line)

    def _parse(self, lines):
        stack, i, last = [], 0, None
        while i < len(lines):
            raw, number = lines[i], i + 1
            i += 1
            content = raw.strip()
            if not content or content.startswith("#") or content in ("---", "..."):
                continue
            leading = raw[: len(raw) - len(raw.lstrip())]
            if "\t" in leading:
                self.problems.append((number, "tab indentation"))
                continue
            indent = len(leading)
            item = False
            while content == "-" or content.startswith("- "):
                while stack and stack[-1][0] > indent:
                    stack.pop()
                index = 0
                if stack and stack[-1][0] == indent and isinstance(stack[-1][1], int):
                    index = stack.pop()[1] + 1
                stack.append((indent, index))
                rest = content[1:]
                content = rest.strip()
                indent += 1 + len(rest) - len(rest.lstrip())
                item = True
            if not content:
                continue
            match = None if is_flow(content) else KEY.match(content)
            if not match:
                path = tuple(key for _, key in stack)
                if item:
                    self.add(path, strip_comment(content), number)
                elif last and self.values.get(last, ("x", 0))[0] == "" and stack and indent > stack[-1][0]:
                    self.add(last, strip_comment(content), number)
                else:
                    self.problems.append((number, "line not parsed"))
                continue
            while stack and stack[-1][0] >= indent:
                stack.pop()
            stack.append((indent, unquote(match.group(1))))
            path = tuple(key for _, key in stack)
            value = strip_comment((match.group(2) or "").strip())
            block = BLOCK.match(value)
            if block:
                body, first = [], i + 1
                while i < len(lines) and (
                    not lines[i].strip() or len(lines[i]) - len(lines[i].lstrip()) > indent
                ):
                    body.append(lines[i].strip())
                    i += 1
                joiner = "\n" if block.group(1) == "|" else " "
                self.add(path, "", number)
                self.values[path] = (joiner.join(body), first)
            else:
                while value and i < len(lines):
                    following = lines[i].strip()
                    deeper = len(lines[i]) - len(lines[i].lstrip()) > indent
                    if not flow_open(value) and not (following and deeper):
                        break
                    if not following.startswith("#"):
                        value = strip_comment(f"{value} {following}")
                    i += 1
                self.add(path, value, number)
            last = path

    def get(self, *path):
        return self.values.get(path, ("", 0))[0]

    def line(self, *path):
        return self.values.get(path, ("", 0))[1]

    def children(self, *path):
        return self._children.get(path, [])

    def under(self, *path):
        size = len(path)
        return [(p, v, n) for p, (v, n) in self.values.items() if p[:size] == path]


# --- helpers ----------------------------------------------------------------

def expressions(text):
    for match in EXPR.finditer(text):
        body = re.sub(r"\[\s*['\"]([\w-]+)['\"]\s*\]", r".\1", match.group(1).strip())
        yield match.start(), body


def untrusted(text):
    return [(pos, body) for pos, body in expressions(text) if UNTRUSTED.search(body)]


def secret_names(entries):
    names = set()
    for _, value, _ in entries:
        for match in SECRET.finditer(value):
            name = (match.group(1) or "<dynamic>").upper()
            if name != "GITHUB_TOKEN":
                names.add(name)
        if re.search(r"tojson\(\s*secrets\s*\)", value, re.I):
            names.add("<all>")
    return sorted(names)


def commands(text):
    """Yield (line offset, command), joining continuations and skipping comments."""
    pending, start = "", 0
    for offset, line in enumerate(text.split("\n")):
        line = line.strip()
        if line.startswith("#"):
            continue
        if not pending:
            start = offset
        pending = f"{pending} {line}".strip()
        if pending.endswith("\\"):
            pending = pending[:-1].rstrip()
            continue
        if pending.endswith(("|", "&&")):
            continue
        if pending:
            yield start, pending
        pending = ""
    if pending:
        yield start, pending


def runs_install_scripts(command):
    """True for a dependency-tree install that may run lifecycle scripts."""
    for part in re.split(r"&&|\|\||[;|]", command):
        words = part.split()
        while words and (re.match(r"^\w+=", words[0]) or words[0] in ("sudo", "env", "corepack", "then", "do")):
            words = words[1:]
        if not words or words[0] not in ("npm", "pnpm", "yarn"):
            continue
        # Drop leading options such as `npm --prefix web ci`.
        args = words[1:]
        verbs = {"npm": ("ci", "install", "i", "clean-install"), "pnpm": ("install", "i"), "yarn": ("install",)}[words[0]]
        position = next((n for n, arg in enumerate(args) if arg in verbs), None)
        if position is None:
            if words[0] != "yarn" or any(not arg.startswith("-") for arg in args):
                continue
            rest = args
        else:
            if any(not arg.startswith("-") for arg in args[:position]) and not args[0].startswith("-"):
                continue
            rest = args[position + 1:]
        if any(arg in ("--ignore-scripts", "--ignore-scripts=true", "-g", "--global", "--mode=skip-build") for arg in args):
            continue
        takes_value = {"--prefix", "--registry", "--omit", "--include", "--filter", "-C", "--dir", "--cwd", "-w", "--workspace"}
        named, skip = False, False
        for arg in rest:
            if skip:
                skip = False
            elif arg in takes_value:
                skip = True
            elif not arg.startswith("-"):
                named = True
        if not named:
            return True
    return False


def scripts_disabled(entries):
    for path, value, _ in entries:
        name = str(path[-1]).upper()
        if name == "YARN_ENABLE_SCRIPTS" and value.lower() in ("false", "0"):
            return True
        if name == "NPM_CONFIG_IGNORE_SCRIPTS" and value.lower() in ("true", "1"):
            return True
    return False


def parse_permissions(doc, *path):
    """None when unset, otherwise scope -> access. '*' stands for every scope."""
    if path not in doc.values:
        return None
    value = doc.get(*path)
    if value in ("write-all", "read-all"):
        return {"*": value.split("-")[0]}
    return {str(scope): doc.get(*path, scope) for scope in doc.children(*path)}


def write_scopes(permissions):
    return sorted(scope for scope, access in (permissions or {}).items() if access == "write")


def cache_writer(action, options):
    name = action.split("@")[0].lower()

    def on(key):
        return options.get(key, "").lower() not in ("", "false")

    def off(key):
        return options.get(key, "").lower() == "false"

    if name in ("actions/cache", "actions/cache/save"):
        return options.get("lookup-only", "").lower() != "true"
    if name == "gradle/actions/setup-gradle":
        return not any(options.get(key, "").lower() == "true" for key in ("cache-disabled", "cache-read-only"))
    if name in ("actions/setup-go", "pnpm/action-setup"):
        return not off("cache")
    if name == "swatinem/rust-cache":
        return not off("save-if")
    if name == "astral-sh/setup-uv":
        return not off("enable-cache")
    if name == "ruby/setup-ruby":
        return on("bundler-cache")
    if "type=gha" in options.get("cache-to", ""):
        return True
    return "/setup-" in name and on("cache")


# --- scanner ----------------------------------------------------------------

class Scanner:
    def __init__(self, root):
        self.root = Path(root)
        self.findings, self.hardening, self.incomplete = [], [], []
        self.inventory, self.pins = [], {}

    def add(self, vector, rule, file, line, job, message):
        entry = {"vector": vector, "rule": rule, "file": file, "line": line, "job": job, "message": message}
        target = self.findings if vector else self.hardening
        if entry not in target:
            target.append(entry)

    def load(self, path):
        rel = path.relative_to(self.root).as_posix()
        doc = Document(path.read_text(encoding="utf-8"))
        self.incomplete += [{"file": rel, "line": line, "reason": reason} for line, reason in doc.problems]
        return rel, doc

    def scan(self, workflows, actions):
        docs = [self.load(path) for path in workflows]
        triggers = {}
        for rel, doc in docs:
            names = {doc.get("on")} if doc.get("on") else set()
            for child in doc.children("on"):
                names.add(doc.get("on", child) if isinstance(child, int) else child)
            triggers[rel] = names
        # A local reusable workflow runs under its callers' triggers.
        for _ in docs:
            for rel, doc in docs:
                for job in doc.children("jobs"):
                    callee = doc.get("jobs", job, "uses").split("@")[0]
                    if callee.startswith("./") and callee[2:] in triggers:
                        triggers[callee[2:]] |= triggers[rel]
        for rel, doc in docs:
            self.workflow(rel, doc, triggers[rel])
        for path in actions:
            rel, doc = self.load(path)
            if doc.children("runs", "steps"):
                self.inventory.append({"file": rel, "kind": "composite action", "triggers": [], "jobs": []})
                self.steps(rel, doc, ("runs", "steps"), None, set(), {}, [], composite=True)

    def workflow(self, rel, doc, triggers):
        top = parse_permissions(doc, "permissions")
        shared = doc.under("env")
        jobs = []
        self.dumps(rel, None, shared)
        for job in doc.children("jobs"):
            line = doc.line("jobs", job)
            own = parse_permissions(doc, "jobs", job, "permissions")
            permissions = top if own is None else own
            entries = doc.under("jobs", job)
            secrets = secret_names(entries + shared)
            writes = write_scopes(permissions)
            jobs.append({"name": job, "line": line, "permissions": permissions, "secrets": secrets})
            exposed = sorted(triggers & OUTSIDER)
            if permissions is None:
                self.add(None, "permissions-unset", rel, line, job, "no permissions block; the repository default applies")
                if exposed:
                    self.add(7, "permissions-unset", rel, line, job,
                             f"started by {', '.join(exposed)}; check the repository default token permission")
            else:
                if "*" in writes:
                    self.add(None, "write-all", rel, line, job, "write-all grants every scope")
                if exposed and ("*" in writes or "pull-requests" in writes):
                    self.add(7, "pr-write", rel, line, job, f"pull-requests: write with trigger {', '.join(exposed)}")
            called = doc.get("jobs", job, "uses")
            if called:
                call_line = doc.line("jobs", job, "uses")
                self.action_ref(rel, call_line, job, called)
                if not called.startswith("./"):
                    self.incomplete.append({"file": rel, "line": call_line,
                                            "reason": f"external reusable workflow not read: {called.split('@')[0]}"})
                if doc.get("jobs", job, "secrets") == "inherit":
                    self.add(None, "secrets-inherit", rel, doc.line("jobs", job, "secrets"), job,
                             "every caller secret reaches the called workflow; audit its installs for vector 10")
            self.dumps(rel, job, entries)
            self.steps(rel, doc, ("jobs", job, "steps"), job, triggers, permissions, secrets, shared=shared)
        self.inventory.append({"file": rel, "kind": "workflow", "triggers": sorted(triggers), "jobs": jobs})

    def dumps(self, rel, job, entries):
        for _, value, line in entries:
            for match in CONTEXT_DUMP.finditer(value):
                self.add(5, "context-dump", rel, line + value[: match.start()].count("\n"), job,
                         f"toJSON({match.group(1)}) serialises a whole context")
            if re.search(r"\{\s*\\?[\"']", value) and len(set(m.group(1) for m in SECRET.finditer(value))) > 1:
                self.add(5, "packed-secrets", rel, line, job, "several secrets packed into one JSON value")

    def action_ref(self, rel, line, job, action):
        if action.startswith("./"):
            return
        if action.startswith("docker://"):
            if "@sha256:" not in action:
                self.add(None, "unpinned-action", rel, line, job, f"{action} is not pinned to a digest")
            return
        name, _, ref = action.partition("@")
        if FULL_SHA.match(ref):
            self.pins.setdefault((name, ref), []).append(f"{rel}:{line}")
        else:
            self.add(None, "unpinned-action", rel, line, job, f"{name}@{ref or '<none>'} is not a full commit SHA")

    def steps(self, rel, doc, base, job, triggers, permissions, secrets, shared=(), composite=False):
        privileged = sorted(triggers & PRIVILEGED)
        writes = write_scopes(permissions)
        outer_env = list(shared) + (doc.under("jobs", job, "env") if job else [])
        if composite:
            self.dumps(rel, job, doc.under(*base))
        for index in doc.children(*base):
            step = base + (index,)
            uses, run = doc.get(*step, "uses"), doc.get(*step, "run")
            env = outer_env + doc.under(*step, "env")
            if uses:
                line = doc.line(*step, "uses")
                self.action_ref(rel, line, job, uses)
                options = {str(k): doc.get(*step, "with", k) for k in doc.children(*step, "with")}
                self.action_step(rel, doc, step, line, job, uses, options, privileged, triggers, composite)
            if run:
                self.run_step(rel, doc.line(*step, "run"), job, run, env, privileged, writes, secrets, permissions, composite)

    def action_step(self, rel, doc, step, line, job, uses, options, privileged, triggers, composite):
        name = uses.split("@")[0].lower()
        if name == "actions/github-script":
            script, start = options.get("script", ""), doc.line(*step, "with", "script")
            for pos, body in untrusted(script):
                self.add(1, "script-injection", rel, start + script[:pos].count("\n"), job, f"${{{{ {body} }}}} in github-script")
        if name == "actions/checkout":
            ref, repository = options.get("ref", ""), options.get("repository", "")
            target = f"{ref} {repository}"
            if privileged and HEAD_REF.search(target):
                self.add(2, "head-checkout", rel, line, job,
                         f"checks out PR or run head under {', '.join(privileged)}; check whether later steps run it")
            elif privileged and any(COMPUTED_REF.search(body) for _, body in expressions(target)):
                self.add(2, "computed-checkout", rel, line, job, f"computed ref under {', '.join(privileged)}; trace its source")
            if options.get("allow-unsafe-pr-checkout", "").lower() == "true":
                self.add(2, "unsafe-checkout-opt-out", rel, line, job, "allow-unsafe-pr-checkout is enabled")
            if repository and "github.repository" not in repository and not HEAD_REF.search(target) and not FULL_SHA.match(ref):
                self.add(9, "mutable-checkout", rel, line, job, "another repository checked out without a full commit SHA")
        if cache_writer(uses, options):
            if "pull_request_target" in triggers:
                self.add(3, "cache-write", rel, line, job, f"{name} can write the cache under pull_request_target")
            elif composite:
                self.add(3, "cache-write", rel, line, job, f"{name} writes the cache; check the callers' triggers")
        if name.startswith("actions/cache") or name.startswith("actions/upload-"):
            start = doc.line(*step, "with", "path")
            for offset, item in enumerate(re.split(r"\n", options.get("path", ""))):
                item = item.strip().strip("\"'")
                if not item or item.startswith("!"):
                    continue
                if CREDENTIAL_PATH.search(item):
                    self.add(8, "credential-path", rel, start + offset, job, f"path may hold credentials: {item}")
                elif WHOLE_PATH.match(item):
                    self.add(8, "whole-tree-path", rel, start + offset, job, f"path covers a whole tree: {item}")

    def run_step(self, rel, line, job, run, env, privileged, writes, secrets, permissions, composite):
        tainted = untrusted(run)
        for pos, body in tainted:
            self.add(1, "run-injection", rel, line + run[:pos].count("\n"), job, f"${{{{ {body} }}}} in run")
        env_taint = [body for _, value, _ in env for _, body in untrusted(value)]
        full = list(commands(run))
        verified, pinned = CHECKED.search(run), SHA_IN_TEXT.search(run)
        downloaded = False
        for offset, command in full:
            at = line + offset
            if re.search(r"GITHUB_(?:ENV|PATH)\b", command) and (tainted or env_taint):
                source = (env_taint or [body for _, body in tainted])[0]
                self.add(6, "env-file-write", rel, at, job, f"writes GITHUB_ENV or GITHUB_PATH while {source} is in scope")
            if privileged and MANUAL_HEAD.search(command):
                self.add(2, "manual-head-fetch", rel, at, job, f"fetches PR head under {', '.join(privileged)}")
            if PIPE_TO_SHELL.search(command) or SUBSTITUTED.search(command) or DIRECT_URL.search(command):
                self.add(9, "remote-script", rel, at, job, "remote content executed without a digest check")
            elif downloaded and RUN_DOWNLOADED.search(command) and not verified:
                self.add(9, "download-then-run", rel, at, job, "runs a file after a download with no digest check in this step")
            elif DOWNLOAD.search(command):
                downloaded = True
                if re.search(r"&&|;", command) and RUN_DOWNLOADED.search(command) and not verified:
                    self.add(9, "download-then-run", rel, at, job, "downloads and runs a file with no digest check in this step")
            if GIT_REMOTE.search(command) and not pinned:
                self.add(9, "mutable-git-fetch", rel, at, job, "repository fetched without a full commit SHA in this step")
            if any(not SHA_IN_TEXT.search(match.group()) for match in PIP_GIT.finditer(command)):
                self.add(9, "mutable-git-fetch", rel, at, job, "git+ dependency without a full commit SHA")
            if GH_EXTENSION.search(command) and not re.search(r"--pin[= ][0-9a-f]{40}\b", command, re.I):
                self.add(9, "gh-extension", rel, at, job, "gh extension installed without a full commit pin")
            if runs_install_scripts(command) and not scripts_disabled(env):
                if secrets or writes:
                    held = [f"secrets {', '.join(secrets)}"] if secrets else []
                    held += [f"write scopes {', '.join(writes)}"] if writes else []
                    self.add(10, "install-scripts", rel, at, job, f"lifecycle scripts may run beside {' and '.join(held)}")
                elif composite or permissions is None:
                    why = "check the callers' secrets and permissions" if composite else "token permissions are unset"
                    self.add(10, "install-scripts-scope-unknown", rel, at, job, f"lifecycle scripts may run; {why}")


# --- pins -------------------------------------------------------------------

def gh_json(path):
    """Return (data, error). A missing commit is reported as 'not-found'."""
    try:
        proc = subprocess.run(["gh", "api", path], text=True, capture_output=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, type(exc).__name__
    if proc.returncode:
        missing = "HTTP 404" in proc.stderr or "HTTP 422" in proc.stderr
        return None, "not-found" if missing else "gh request failed"
    return json.loads(proc.stdout), None


def verify_pin(name, sha, fetch=gh_json):
    """Classify a pin. Only 'on-default-branch' shows that the repository owns the commit."""
    parts = name.split("/")
    if len(parts) < 2 or not all(re.match(r"^[\w.-]+$", part) for part in parts[:2]):
        return "unverified", "action name not understood"
    repo = f"repos/{parts[0]}/{parts[1]}"
    info, error = fetch(repo)
    if error:
        return "unverified", f"repository lookup: {error}"
    _, error = fetch(f"{repo}/commits/{sha}")
    if error == "not-found":
        return "unknown-commit", "commit is not known to the action repository"
    if error:
        return "unverified", error
    compared, error = fetch(f"{repo}/compare/{info['default_branch']}...{sha}")
    if error and error != "not-found":
        return "unverified", f"branch comparison: {error}"
    # A 404 here means the commit shares no history with the default branch.
    if not error and compared.get("status") in ("behind", "identical"):
        return "on-default-branch", "commit is in the default branch history"
    return "off-default-branch", "commit exists but may be from a fork; match it to a release tag"


# --- entry point ------------------------------------------------------------

def find_files(root):
    workflow_dir = root / ".github" / "workflows"
    workflows = sorted(p for p in workflow_dir.glob("*") if p.suffix in (".yml", ".yaml") and p.is_file())
    actions = []
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        actions += [Path(folder) / name for name in ("action.yml", "action.yaml") if name in files]
    return workflows, actions


def build_report(root, verify=False, fetch=gh_json):
    root = Path(root).resolve()
    workflows, actions = find_files(root)
    if not workflows and not actions:
        raise FileNotFoundError(f"no workflows or actions found under {root}")
    scanner = Scanner(root)
    scanner.scan(workflows, actions)
    pins = []
    for (name, sha), locations in sorted(scanner.pins.items()):
        status, detail = verify_pin(name, sha, fetch) if verify else ("unverified", "run with --verify-pins")
        pins.append({"action": name, "sha": sha, "status": status, "detail": detail, "locations": locations})
        if status in ("unknown-commit", "off-default-branch"):
            for location in locations:
                file, _, line = location.rpartition(":")
                scanner.add(4, status, file, int(line), None, f"{name}@{sha}: {detail}")
    scanner.findings.sort(key=lambda f: (f["vector"], f["file"], f["line"]))
    counts = {vector: sum(f["vector"] == vector for f in scanner.findings) for vector in VECTORS}
    coverage = {}
    for vector, title in VECTORS.items():
        status = "candidates" if counts[vector] else "no candidates"
        if vector == 4 and not counts[4] and any(p["status"] == "unverified" for p in pins):
            status = "not checked"
        coverage[str(vector)] = {"title": title, "status": status, "count": counts[vector]}
    return {
        "note": "Candidates only. 'no candidates' is not a pass; review each vector by hand.",
        "coverage": coverage,
        "findings": scanner.findings,
        "hardening": scanner.hardening,
        "pins": pins,
        "incomplete": scanner.incomplete,
        "inventory": scanner.inventory,
    }


def print_text(report):
    print(report["note"])
    print("\nInventory")
    for item in report["inventory"]:
        print(f"  {item['file']} ({item['kind']}) triggers: {', '.join(item['triggers']) or 'n/a'}")
        for job in item["jobs"]:
            permissions = job["permissions"]
            shown = "unset" if permissions is None else ", ".join(f"{k}: {v}" for k, v in permissions.items()) or "none"
            print(f"    {job['name']}: permissions {shown}; secrets {', '.join(job['secrets']) or 'none'}")
    print("\nVectors")
    for number, item in report["coverage"].items():
        print(f"  {number:>2} {item['title']}: {item['status']}" + (f" ({item['count']})" if item["count"] else ""))
    for title, key in (("Candidates", "findings"), ("Hardening, outside the ten vectors", "hardening")):
        if report[key]:
            print(f"\n{title}")
        for f in report[key]:
            vector = f"v{f['vector']} " if f["vector"] else ""
            job = f" job={f['job']}" if f["job"] else ""
            print(f"  {f['file']}:{f['line']} [{vector}{f['rule']}]{job} {f['message']}")
    if report["pins"]:
        print("\nSHA pins")
        for pin in report["pins"]:
            print(f"  {pin['action']}@{pin['sha']} {pin['status']}: {pin['detail']} ({len(pin['locations'])} use(s))")
    if report["incomplete"]:
        print("\nIncomplete, read by hand")
        for item in report["incomplete"]:
            print(f"  {item['file']}:{item['line']} {item['reason']}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("repo", nargs="?", default=".", help="repository root (default: current directory)")
    parser.add_argument("--json", action="store_true", help="print JSON")
    parser.add_argument("--verify-pins", action="store_true", help="look up each SHA pin with read-only `gh api` calls")
    args = parser.parse_args(argv)
    try:
        report = build_report(args.repo, args.verify_pins)
    except (OSError, UnicodeDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2)) if args.json else print_text(report)
    return 1 if report["findings"] or report["hardening"] or report["incomplete"] else 0


if __name__ == "__main__":
    sys.exit(main())
