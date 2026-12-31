#!/usr/bin/env python3
"""Group TypeScript compiler output so shared causes come before leaf errors.

Reads `tsc --pretty false` output (pretty output also works) from a file or
stdin. Read-only; it does not run tsc.

Groups share an error code and the first name quoted in the message. They are
ordered by tier (config, syntax, module, declaration, contract, leaf), then by
size. The order is a heuristic from the code and count, not proof of a cause:
the script does not read source files or follow imports.

With --before FILE it also reports which diagnostics went away and which are
new, ignoring line numbers.

Exit codes: 0 no diagnostics, 1 diagnostics found, 2 unreadable or
unrecognised input. Check the exit code of tsc itself too.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter

ANSI = re.compile(r"\x1b\[[0-9;]*m")
LOCATED = re.compile(
    r"^(?P<file>.+?)(?:\((?P<line>\d+),(?P<col>\d+)\)|:(?P<line2>\d+):(?P<col2>\d+))"
    r"(?::| -) error (?P<code>TS\d+): (?P<message>.*)$")
GLOBAL = re.compile(r"^error (?P<code>TS\d+): (?P<message>.*)$")
QUOTED = re.compile(r"'([^']+)'")
SUMMARY = re.compile(r"^Found \d+ errors?\b")
# Pretty output also prints numbered source lines, "..." for skipped lines and a table header.
PRETTY = re.compile(r"^(?:\d+(?:\s.*)?|\.\.\.|Errors\s+Files)$")

TIERS = ("config", "syntax", "module", "declaration", "contract", "leaf")
MODULE = {1192, 1259, 1479, 2305, 2306, 2307, 2497, 2613, 2614, 2616, 2688, 2691, 2724, 2732, 2792, 2834, 2835, 7016}
DECLARATION = {2300, 2304, 2318, 2451, 2503, 2552, 2580, 2582, 2583, 2584, 2694, 2717}
CONTRACT = {2314, 2315, 2344, 2415, 2416, 2420, 2430, 2536, 2707, 4023, 7006, 7031}


def tier(code, file):
    number = int(code[2:])
    if file is None or 5000 <= number < 7000 or number == 18003:
        return "config"
    for name, codes in (("module", MODULE), ("declaration", DECLARATION), ("contract", CONTRACT)):
        if number in codes:
            return name
    return "syntax" if number < 2000 else "leaf"


def parse(text):
    """Return unique diagnostics and the number of unrecognised top-level lines."""
    found, unknown = {}, 0
    for raw in text.splitlines():
        line = ANSI.sub("", raw).rstrip()
        match = LOCATED.match(line) or GLOBAL.match(line)
        if not match:
            if line and not line[0].isspace() and not SUMMARY.match(line) and not PRETTY.match(line):
                unknown += 1
            continue
        part = match.groupdict()
        number = part.get("line") or part.get("line2")
        item = {
            "file": part.get("file"),
            "line": int(number) if number else None,
            "code": part["code"],
            "message": part["message"],
        }
        # Project references can report the same diagnostic more than once.
        found[(item["file"], number, part.get("col") or part.get("col2"), item["code"], item["message"])] = item
    return list(found.values()), unknown


def group(diagnostics):
    groups = {}
    for item in diagnostics:
        quoted = QUOTED.search(item["message"])
        name = quoted.group(1).strip('"') if quoted else None
        entry = groups.setdefault((item["code"], name), {
            "tier": tier(item["code"], item["file"]), "code": item["code"], "name": name,
            "count": 0, "files": Counter(), "example": item})
        entry["count"] += 1
        entry["files"][item["file"] or "<global>"] += 1
    ordered = sorted(groups.values(), key=lambda g: (TIERS.index(g["tier"]), -g["count"], g["code"], g["name"] or ""))
    for entry in ordered:
        entry["files"] = dict(entry["files"].most_common())
    return ordered


def compare(before, after):
    def keyed(items):
        return Counter((i["file"], i["code"], i["message"]) for i in items)

    old, new = keyed(before), keyed(after)

    def rows(counter):
        return [{"file": f, "code": c, "message": m, "count": n} for (f, c, m), n in counter.items()]

    return {"resolved": rows(old - new), "new": rows(new - old),
            "new_codes": sorted({i["code"] for i in after} - {i["code"] for i in before})}


def read(path):
    if path == "-":
        text = sys.stdin.read()
    else:
        with open(path, encoding="utf-8", errors="replace") as handle:
            text = handle.read()
    diagnostics, unknown = parse(text)
    if unknown and not diagnostics:
        raise ValueError(f"no tsc diagnostics recognised in {path} ({unknown} other lines)")
    return diagnostics, unknown


def show(value, width=150):
    return value if len(value) <= width else value[: width - 3] + "..."


def print_text(report, top):
    print(f"{report['total']} diagnostics in {len(report['files'])} files, {len(report['groups'])} groups")
    for entry in report["groups"][:top]:
        name = f" '{show(entry['name'], 60)}'" if entry["name"] else ""
        print(f"\n[{entry['tier']}] {entry['code']}{name}: {entry['count']} in {len(entry['files'])} file(s)")
        first = entry["example"]
        where = f"{first['file']}:{first['line']}" if first["file"] else "<global>"
        print(f"  {where} {show(first['message'])}")
        others = [f"{name} ({count})" for name, count in entry["files"].items()][:5]
        print(f"  files: {', '.join(others)}" + (" ..." if len(entry["files"]) > 5 else ""))
    if len(report["groups"]) > top:
        print(f"\n{len(report['groups']) - top} more groups; raise --top to see them")
    print("\nFiles with most errors: " + ", ".join(f"{n} ({c})" for n, c in list(report["files"].items())[:5]))
    if report["unrecognised_lines"]:
        print(f"{report['unrecognised_lines']} lines were not tsc diagnostics")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input", nargs="?", default="-", help="tsc output file, or - for stdin (default)")
    parser.add_argument("--before", metavar="FILE", help="earlier tsc output to compare with")
    parser.add_argument("--top", type=int, default=15, help="groups to print in text output (default: 15)")
    parser.add_argument("--json", action="store_true", help="print JSON")
    args = parser.parse_args(argv)
    try:
        diagnostics, unknown = read(args.input)
        change = compare(read(args.before)[0], diagnostics) if args.before else None
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    report = {
        "total": len(diagnostics),
        "groups": group(diagnostics),
        "files": dict(Counter(i["file"] or "<global>" for i in diagnostics).most_common()),
        "unrecognised_lines": unknown,
    }
    if change:
        report["change"] = change
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        if diagnostics:
            print_text(report, args.top)
        else:
            print("no diagnostics in input; confirm that tsc exited 0")
        if change:
            print(f"\nResolved: {sum(r['count'] for r in change['resolved'])}; new: {sum(r['count'] for r in change['new'])}"
                  f"; new codes: {', '.join(change['new_codes']) or 'none'}")
            for row in change["new"][: args.top]:
                print(f"  NEW {row['file'] or '<global>'} {row['code']} {show(row['message'])}")
    return 1 if diagnostics else 0


if __name__ == "__main__":
    sys.exit(main())
