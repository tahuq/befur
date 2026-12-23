#!/usr/bin/env python3
"""befur: Reads a robots.txt file and reports rules that sit outside a group, unknown fields and bad paths.

Usage: python3 main.py [--json] [--quiet] [--max N] FILE [FILE ...]
Exit status: 0 nothing found, 1 findings, 2 a file could not be read.
MIT License. See LICENSE.
"""
import argparse
import json
import os
import sys

FIELDS = {"user-agent", "allow", "disallow", "sitemap", "crawl-delay", "host"}


def check(text, base="."):
    """Return (line, message) for robots.txt rules crawlers will skip."""
    out, in_group = [], False
    for n, raw in enumerate(text.splitlines(), 1):
        s = raw.split("#", 1)[0].strip()
        if not s:
            continue
        if ":" not in s:
            out.append((n, "line has no 'field: value' form"))
            continue
        field, value = (x.strip() for x in s.split(":", 1))
        f = field.lower()
        if f not in FIELDS:
            out.append((n, f"unknown field '{field}'"))
        elif f == "user-agent":
            in_group = True
        elif f in ("allow", "disallow"):
            if not in_group:
                out.append((n, f"{field} before any User-agent line is ignored"))
            if value and not value.startswith(("/", "*")):
                out.append((n, f"path '{value}' should start with /"))
        elif f == "crawl-delay" and not value.replace(".", "", 1).isdigit():
            out.append((n, f"crawl-delay '{value}' is not a number"))
    return out



def main(argv=None):
    ap = argparse.ArgumentParser(prog="befur", description="Reads a robots.txt file and reports rules that sit outside a group, unknown fields and bad paths.")
    ap.add_argument("files", nargs="+", help="files to check ('-' reads standard input)")
    ap.add_argument("--json", action="store_true", help="print one JSON object per finding")
    ap.add_argument("--quiet", action="store_true", help="print nothing; only set the exit status")
    ap.add_argument("--max", type=int, default=0, metavar="N", help="stop after N findings (0 = no limit)")
    args = ap.parse_args(argv)
    total = 0
    for path in args.files:
        try:
            text = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
        except (OSError, UnicodeDecodeError) as e:
            print(f"befur: {path}: {e}", file=sys.stderr)
            return 2
        base = "." if path == "-" else os.path.dirname(path) or "."
        for line, message in sorted(check(text, base)):
            total += 1
            if not args.quiet:
                if args.json:
                    print(json.dumps({"file": path, "line": line, "message": message}))
                else:
                    print(f"{path}:{line}: {message}")
            if args.max and total >= args.max:
                return 1
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
