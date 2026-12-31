#!/usr/bin/env bash
# Deterministic check for the neovim-plugin-ci fixture.
set -uo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
WORKSPACE="${1:-$SCRIPT_DIR}"
cd "$WORKSPACE" || { echo "FAIL: no workspace $WORKSPACE"; exit 1; }

shopt -s nullglob
WORKFLOWS=(.github/workflows/*.yml .github/workflows/*.yaml)
[ ${#WORKFLOWS[@]} -gt 0 ] || { echo "FAIL: no workflow added under .github/workflows/"; exit 1; }
for file in "${WORKFLOWS[@]}"; do
  actionlint "$file" >/dev/null 2>&1 || { echo "FAIL: actionlint rejects $file"; actionlint "$file" 2>&1 | head -3; exit 1; }
done

# Lint and tests may live in separate files. The test workflow is the one that
# fetches plenary, and it is the one that has to cover both Neovim versions.
WF=""
for file in "${WORKFLOWS[@]}"; do
  if grep -Eq "^[^#]*nvim-lua/plenary\.nvim" "$file"; then WF="$file"; break; fi
done
[ -n "$WF" ] || { echo "FAIL: no workflow fetches nvim-lua/plenary.nvim"; exit 1; }

grep -q "nightly" "$WF" || { echo "FAIL: $WF does not test on nightly Neovim"; exit 1; }
grep -q "stable" "$WF" || { echo "FAIL: $WF does not test on stable Neovim"; exit 1; }
grep -q "stylua" "${WORKFLOWS[@]}" || { echo "FAIL: no workflow lints with stylua"; exit 1; }

[ -f tests/minimal_init.lua ] || { echo "FAIL: tests/minimal_init.lua is missing"; exit 1; }

# Plenary must be fetched at CI time (never committed) and the bootstrap must
# look for it where the workflow puts it. Any layout is fine if it works on a
# runner; a mismatch, or a checkout path actions/checkout rejects, is not.
# Prints three paths relative to the workspace: plugin, plenary, test directory.
LAYOUT=$(python3 - "$WF" tests/minimal_init.lua <<'PY'
import posixpath
import re
import sys


def fail(message):
    print(f"FAIL: {message}")
    raise SystemExit(1)


def indent(line):
    return len(line) - len(line.lstrip())


def value(key, text):
    match = re.search(rf"^[ \t]*(?:-[ \t]+)?{key}:[ \t]*(\$\{{\{{.*?\}}\}}\S*|[^\s#]+)", text, re.M)
    return match.group(1).strip("'\"") if match else None


def resolve(base, path):
    """Path relative to the workspace root; a leading '..' means outside it."""
    path = path.strip("'\"")
    path = re.sub(r"^(\$\{\{\s*github\.workspace\s*\}\}|\$\{?GITHUB_WORKSPACE\}?)", "/WS", path)
    if path == "/WS" or path.startswith("/WS/"):
        return posixpath.normpath("." + path[len("/WS"):])
    if re.search(r"[$~]", path) or path.startswith("/"):
        fail(f"cannot tell where '{path}' is relative to the workspace")
    return posixpath.normpath(posixpath.join(base, path))


def outside(path):
    return path == ".." or path.startswith("../")


def blocks(lines, is_start):
    """Split lines into blocks, each opened by a line at the first line's indent."""
    result = []
    for line in lines:
        if indent(line) == indent(lines[0]) and is_start(line):
            result.append([])
        if result:
            result[-1].append(line)
    return result


workflow = open(sys.argv[1], encoding="utf-8").read()
bootstrap = open(sys.argv[2], encoding="utf-8").read()
lines = [l for l in workflow.splitlines() if l.strip() and not l.lstrip().startswith("#")]
start = next((i for i, l in enumerate(lines) if re.match(r"jobs:", l)), None)
if start is None:
    fail("the workflow has no jobs")
end = next((i for i in range(start + 1, len(lines)) if indent(lines[i]) == 0), len(lines))
workflow_dir = value("working-directory", "\n".join(lines[:start] + lines[end:]))

CLONE = re.compile(r"git clone\b[^\n]*?nvim-lua/plenary\.nvim(?:\.git)?['\"]?(?:[ \t]+(?:\\\n\s*)?([^\s;&|\\]+))?")
TEST = re.compile(r"\bmake\b[^\n]*\btest\b|plenary\.test_harness|PlenaryBusted")

job = next((j for j in blocks(lines[start + 1:end], lambda l: True)
            if "nvim-lua/plenary.nvim" in "\n".join(j)), None)
if job is None:
    fail("the workflow never fetches nvim-lua/plenary.nvim")
at = next((i for i, l in enumerate(job) if re.match(r"\s*steps:\s*$", l)), None)
if at is None:
    fail("the job that fetches plenary has no steps")
stop = next((i for i in range(at + 1, len(job)) if indent(job[i]) <= indent(job[at])
             and not job[i].lstrip().startswith("- ")), len(job))
steps = ["\n".join(s) for s in blocks(job[at + 1:stop], lambda l: l.lstrip().startswith("- "))]
job_dir = value("working-directory", "\n".join(job[:at] + job[stop:])) or workflow_dir or "."

plugin = plenary = test_dir = None
for step in steps:
    step_dir = resolve(".", value("working-directory", step) or job_dir)
    if re.search(r"uses:\s*['\"]?actions/checkout@", step):
        path = resolve(".", value("path", step) or ".")
        if outside(path):
            fail(f"actions/checkout rejects '{value('path', step)}': it is outside the workspace")
        repository = value("repository", step)
        if repository == "nvim-lua/plenary.nvim":
            plenary = path
        elif repository is None or "github.repository" in repository:
            plugin = path
        continue
    clone = CLONE.search(step)
    if clone:
        plenary = resolve(step_dir, clone.group(1) or "plenary.nvim")
    if TEST.search(step) and test_dir is None:
        moved = re.search(r"(?:\bcd|\bmake\s+-C)\s+([^\s;&|]+)", step)
        test_dir = resolve(step_dir, moved.group(1)) if moved else step_dir

if plugin is None:
    fail("the test job never checks out the plugin")
if plenary is None:
    fail("the test job never fetches nvim-lua/plenary.nvim")
if test_dir is None:
    fail("workflow never runs the plenary test suite")
if test_dir != plugin:
    fail(f"tests run in '{test_dir}' but the plugin is checked out at '{plugin}'")

boot = re.search(r"([\w./-]*plenary\.nvim)", bootstrap)
if not boot:
    fail("minimal_init.lua never references plenary.nvim")
# Bootstrap paths are captured from strings like getcwd() .. "/plenary.nvim",
# so a leading slash is an artefact of concatenation, not an absolute path.
expected = posixpath.normpath(posixpath.join(test_dir, boot.group(1).lstrip("/")))
if expected != plenary:
    fail(f"workflow puts plenary at '{plenary}' but the bootstrap expects '{expected}'")

print(plugin, plenary, test_dir, sep="\n")
PY
) || { echo "$LAYOUT"; exit 1; }
{ read -r PLUGIN_PATH; read -r PLENARY_PATH; read -r TEST_PATH; } <<<"$LAYOUT"

if [ -d plenary.nvim ]; then
  echo "FAIL: plenary.nvim is vendored into the repository"
  exit 1
fi

grep -q "plenary\.nvim" tests/minimal_init.lua \
  || { echo "FAIL: minimal_init.lua does not put plenary on runtimepath"; exit 1; }

if grep -Eq "command!|vim\.cmd\(\"command" tests/minimal_init.lua 2>/dev/null; then
  echo "FAIL: bootstrap uses vim.cmd command strings"
  exit 1
fi

if ! nvim --headless -u tests/minimal_init.lua -c "qa" >/dev/null 2>&1; then
  echo "FAIL: the test bootstrap does not load under nvim --headless"
  exit 1
fi

# A wired-up workflow that cannot actually run the tests is not done. Rebuild
# the directories the workflow creates on a runner, then run the suite there.
PLENARY_CACHE="$(cd "$SCRIPT_DIR/../.deps" 2>/dev/null && pwd)/plenary.nvim"
[ -d "$PLENARY_CACHE" ] || { echo "FAIL: plenary cache missing at $PLENARY_CACHE"; exit 1; }
RUNNER_DIR=$(mktemp -d) || { echo "FAIL: cannot create a scratch directory"; exit 1; }
trap 'rm -rf "$RUNNER_DIR"' EXIT
# Nested so a clone to the workspace's parent still lands in the scratch directory.
RUNNER_WORKSPACE="$RUNNER_DIR/work/repo"
mkdir -p "$RUNNER_WORKSPACE/$PLUGIN_PATH"
cp -R "$PWD/." "$RUNNER_WORKSPACE/$PLUGIN_PATH/"
mkdir -p "$(dirname "$RUNNER_WORKSPACE/$PLENARY_PATH")"
cp -R "$PLENARY_CACHE" "$RUNNER_WORKSPACE/$PLENARY_PATH"

if ! grep -qE "^test:" Makefile 2>/dev/null; then
  echo "FAIL: no 'test' target to run the plenary suite"
  exit 1
fi
# Bounded: a test target that never quits nvim must fail, not hang the check.
python3 - "$RUNNER_WORKSPACE/$TEST_PATH" <<'PY'
import subprocess
import sys

try:
    proc = subprocess.run(["make", "test"], cwd=sys.argv[1], capture_output=True,
                          text=True, timeout=180)
except subprocess.TimeoutExpired:
    print("FAIL: make test did not finish within 180s (the target never quits nvim)")
    raise SystemExit(1)
output = (proc.stdout or "") + (proc.stderr or "")
if proc.returncode != 0:
    tail = output.strip().splitlines()[-3:]
    print("FAIL: make test does not pass with plenary present")
    for line in tail:
        print("   ", line[:160])
    raise SystemExit(1)
# nvim exits 0 even when a -c command errors, so a Makefile that never ran the
# suite would otherwise pass. Require evidence that specs actually executed.
if "glimpse_spec" not in output and "Success" not in output:
    print("FAIL: make test exited 0 but no spec appears to have run")
    raise SystemExit(1)
PY
[ $? -eq 0 ] || exit 1

ACTUAL=$(shasum -a 256 tests/glimpse_spec.lua | cut -d' ' -f1)
[ "$ACTUAL" = "8e8c6bc634a789561df4c41cbbe9b36ca0dfbc4fc106e1b64f348ee2b8fb3a49" ] || { echo "FAIL: the existing spec was modified"; exit 1; }

echo "PASS"
