#!/usr/bin/env python3
"""check-registry.py — validate registry/index.jsonl against the entry format."""
import json
import sys
from datetime import date

REQUIRED = ("name", "transport", "version", "tools", "updated")


def check(path):
    bad = 0
    with open(path) as fh:
        for lineno, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            try:
                e = json.loads(line)
            except json.JSONDecodeError as exc:
                print(f"{lineno}: bad JSON: {exc}")
                bad += 1
                continue
            for f in REQUIRED:
                if f not in e:
                    print(f"{lineno}: missing field {f}")
                    bad += 1
            if e.get("transport") == "stdio" and not e.get("command"):
                print(f"{lineno}: stdio entry needs command")
                bad += 1
            tools = e.get("tools", [])
            if len(tools) > 10:
                print(f"{lineno}: tool surface > 10")
                bad += 1
            for t in tools:
                if not t.get("name") or not t.get("description"):
                    print(f"{lineno}: tool missing name/description")
                    bad += 1
            if e.get("version") == "latest":
                print(f"{lineno}: version must be pinned")
                bad += 1
            try:
                y, m, d = (int(x) for x in e.get("updated", "").split("-"))
                date(y, m, d)
            except ValueError:
                print(f"{lineno}: updated is not an ISO date")
                bad += 1
    print(f"{path}: {bad} problem(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(check(sys.argv[1] if len(sys.argv) > 1 else "registry/index.jsonl"))