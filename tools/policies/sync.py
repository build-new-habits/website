#!/usr/bin/env python3
# tools/policies/sync.py
# 07 Dec 2026 v1
#
# v1 - Copies the public policies from a BNH-Files checkout into
#   tools/policies/src/, as listed in sources.json, taking out the
#   "Draft, not yet published" box at the top of each. That box is a note
#   for Graeme (it names private files), so it never reaches this public
#   repository. The words are otherwise copied exactly: BNH-Files stays the
#   one place they are written.
#
# Run:  python3 tools/policies/sync.py /path/to/BNH-Files
# Then: python3 tools/build-policies.py, then python3 tools/build-pages.py.
import json, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent

def strip_draft_box(text):
    lines = text.split("\n")
    out, i = [], 0
    while i < len(lines):
        if lines[i].startswith("> **Draft"):
            while i < len(lines) and lines[i].startswith(">"):
                i += 1
            while i < len(lines) and lines[i].strip() == "":
                i += 1
            continue
        out.append(lines[i])
        i += 1
    return "\n".join(out)

def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: sync.py /path/to/BNH-Files")
    bnh = pathlib.Path(sys.argv[1])
    for p in json.loads((HERE / "sources.json").read_text()):
        src = bnh / p["from"]
        text = strip_draft_box(src.read_text())
        if re.search(r"^> \*\*Draft", text, re.M):
            sys.exit(f"Draft box still in {src}")
        (HERE / "src" / p["src"]).write_text(text)
        print("copied", p["from"], "->", p["src"])

if __name__ == "__main__":
    main()
