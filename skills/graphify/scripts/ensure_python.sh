#!/usr/bin/env bash
# Record the Python interpreter that Graphify uses in graphify-out/.graphify_python.
# Run from the project root (the directory that holds graphify-out/).
#
#   ensure_python.sh --setup [INPUT_PATH]  Fresh build: find the interpreter, install graphifyy if it
#                                          cannot be imported, and record the scan root (default: .)
#   ensure_python.sh --guard               Subcommands: recover a missing marker; never installs
set -u

usage() { sed -n '2,8s/^# \{0,1\}//p' "$0"; }

# Shebang interpreter of the graphify binary; empty if absent or not a plain path.
shebang_python() {
    local bin line
    bin=$(command -v graphify 2>/dev/null) || return 0
    line=$(head -1 "$bin" | tr -d '#!')
    case "$line" in
        *[!a-zA-Z0-9/_.-]*) ;;
        *) printf '%s' "$line" ;;
    esac
}

uv_python() {
    command -v uv >/dev/null 2>&1 || return 0
    uv tool run graphifyy python -c "import sys; print(sys.executable)" 2>/dev/null
}

write_marker() {
    mkdir -p graphify-out
    "$1" -c "import sys; open('graphify-out/.graphify_python', 'w', encoding='utf-8').write(sys.executable)"
}

case "${1:-}" in
    --guard)
        [ -f graphify-out/.graphify_python ] && exit 0
        PYTHON=$(shebang_python)
        write_marker "${PYTHON:-python3}"
        ;;
    --setup)
        INPUT_PATH=${2:-.}
        ROOT=$(cd "$INPUT_PATH" 2>/dev/null && pwd) || { echo "error: no such directory: $INPUT_PATH" >&2; exit 1; }
        PYTHON=$(uv_python)                 # uv tool installs
        if [ -z "$PYTHON" ]; then           # pipx and direct pip installs
            PYTHON=$(shebang_python)
            if [ -n "$PYTHON" ] && ! "$PYTHON" -c "import graphify" 2>/dev/null; then PYTHON=""; fi
        fi
        PYTHON=${PYTHON:-python3}
        if ! "$PYTHON" -c "import graphify" 2>/dev/null; then
            if command -v uv >/dev/null 2>&1; then
                uv tool install --upgrade graphifyy -q 2>&1 | tail -3
                UV_PYTHON_PATH=$(uv_python)
                PYTHON=${UV_PYTHON_PATH:-$PYTHON}
            else
                "$PYTHON" -m pip install graphifyy -q 2>/dev/null \
                    || "$PYTHON" -m pip install graphifyy -q --break-system-packages 2>&1 | tail -3
            fi
        fi
        # The installers are piped through tail, so check the result, not their exit code.
        "$PYTHON" -c "import graphify" 2>/dev/null || { echo "error: could not install graphifyy" >&2; exit 1; }
        write_marker "$PYTHON" || exit 1
        # `graphify update` without arguments reads the scan root from here.
        echo "$ROOT" > graphify-out/.graphify_root
        ;;
    -h|--help) usage ;;
    *) usage >&2; exit 2 ;;
esac
