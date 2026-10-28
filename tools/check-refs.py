#!/usr/bin/env python3
"""Check that every "[Chapter N](#label)" / "[session X.Y](#label)" reference in the
.qmd sources points at the section that actually carries number N / X.Y.

Restructure or reorder chapters and these hardcoded numbers can silently drift.
Run this after any change that adds, removes, or moves a section:

    python3 tools/check-refs.py

Requires gh-pages/*.html (run `make html` first). Exits non-zero on any mismatch.
"""
import glob
import re
import sys

# label -> rendered number, from Quarto's section anchors
nums = {}
for html in glob.glob("gh-pages/*.html"):
    text = open(html, errors="ignore").read()
    for m in re.finditer(
        r'<h([1-4])[^>]*data-anchor-id="([\w.-]+)"[^>]*>(.*?)</h\1>', text, re.S
    ):
        label, heading = m.group(2), re.sub(r"<[^>]+>", "", m.group(3))
        num = re.match(r"\s*([0-9]+(?:\.[0-9]+)*)", heading)
        if num:
            nums.setdefault(label, num.group(1))

problems = []

# chapter numbers: resolve label -> defining file -> position in _quarto.yml
order = re.findall(r"-\s+([\w-]+\.qmd)", open("_quarto.yml").read())
chapter = {}
n = 0
for f in order:
    if f.startswith(("index", "00_", "A-", "B-")):
        continue
    n += 1
    chapter[f] = n

defining = {}
for f in glob.glob("*.qmd"):
    for m in re.finditer(r"\{#([\w.-]+)[ ,}]", open(f).read()):
        defining.setdefault(m.group(1), f)

for f in sorted(glob.glob("*.qmd")):
    src = open(f).read()
    for m in re.finditer(r"\[Chapter (\d+)\]\(#([\w.-]+)\)", src):
        claimed, label = int(m.group(1)), m.group(2)
        owner = defining.get(label)
        if owner and chapter.get(owner) and chapter[owner] != claimed:
            problems.append(
                f"{f}:{src[:m.start()].count(chr(10)) + 1}: says Chapter {claimed}, "
                f"but #{label} is in Chapter {chapter[owner]} ({owner})"
            )
    for m in re.finditer(r"\[session ([0-9.]+)\]\(#([\w.-]+)\)", src):
        claimed, label = m.group(1), m.group(2)
        actual = nums.get(label)
        if actual and actual != claimed:
            problems.append(
                f"{f}:{src[:m.start()].count(chr(10)) + 1}: says session {claimed}, "
                f"but #{label} is section {actual}"
            )

if problems:
    print(f"{len(problems)} stale reference(s):\n")
    for p in problems:
        print("  " + p)
    sys.exit(1)

print("All Chapter and session references match the rendered numbering.")
