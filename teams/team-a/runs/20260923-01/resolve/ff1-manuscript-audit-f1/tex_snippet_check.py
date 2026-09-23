#!/usr/bin/env python3
"""Structural check of REPLACEMENT_sec_complement.tex (no TeX engine available).
Replay: /opt/homebrew/bin/python3 tex_snippet_check.py  -> last line 'TEX STRUCTURE OK'."""
import os, re, sys
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.abspath(os.path.join(here, *[".."] * 6))
snip = open(os.path.join(here, "REPLACEMENT_sec_complement.tex")).read()
body = "\n".join(l.split("%")[0] if not l.lstrip().startswith("%") else "" for l in snip.splitlines())
sol = open(os.path.join(root, "archive/legacy_workspace/SOLUTION.tex")).read()
ok = True
def chk(tag, c):
    global ok
    print(("[PASS] " if c else "[FAIL] ") + tag); ok = ok and c
depth = 0; neg = False
for ch in body:
    depth += (ch == "{") - (ch == "}"); neg = neg or depth < 0
chk("braces balanced", depth == 0 and not neg)
chk("inline math delimiters even", body.replace("\\$", "").count("$") % 2 == 0)
b = re.findall(r"\\begin\{(\w+)\}", body); e = re.findall(r"\\end\{(\w+)\}", body)
chk("environments matched %s" % b, b == e)
labels = set(re.findall(r"\\label\{([^}]+)\}", sol))
refs = sorted(set(re.findall(r"\\ref\{([^}]+)\}", body)))
missing = [r for r in refs if r not in labels]
chk("all %d refs exist as labels in SOLUTION.tex %s" % (len(refs), missing), not missing)
chk("macro \\LB defined in SOLUTION.tex", "\\newcommand{\\LB}" in sol)
print("TEX STRUCTURE OK" if ok else "TEX STRUCTURE FAIL"); sys.exit(0 if ok else 1)
