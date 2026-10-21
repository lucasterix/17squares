#!/usr/bin/env python3
"""Structural LaTeX check (no TeX engine available) of the M4 replacement text.
Extracts the first ```latex block after '## M4' in verify-manuscript-repairs/APPROVED_EDITS.md verbatim,
writes it to M4_REPLACEMENT_auditor.tex, and checks braces, inline-math parity, environments,
that every \\ref label exists in archive/legacy_workspace/SOLUTION.tex, and that no superseded
citation or f1-only constant remains. Replay: /opt/homebrew/bin/python3 tex_check.py"""
import os, re, hashlib
here = os.path.dirname(os.path.abspath(__file__))
run = os.path.abspath(os.path.join(here, "..", ".."))
root = os.path.abspath(os.path.join(run, "..", "..", "..", ".."))
ae = open(os.path.join(run, "verify-manuscript-repairs", "APPROVED_EDITS.md")).read()
sec = ae[ae.index("## M4"):]
blk = sec[sec.index("```latex\n") + len("```latex\n"):]
blk = blk[:blk.index("```")]
open(os.path.join(here, "M4_REPLACEMENT_auditor.tex"), "w").write(blk)
sol = open(os.path.join(root, "archive", "legacy_workspace", "SOLUTION.tex")).read()
print("SOLUTION.tex sha256", hashlib.sha256(sol.encode()).hexdigest())
print("extracted block sha256", hashlib.sha256(blk.encode()).hexdigest(), "lines", blk.count("\n"))
labels = set(re.findall(r"\\label\{([^}]*)\}", sol))
ok = True
def chk(name, c):
    global ok
    ok = ok and c
    print(("PASS " if c else "FAIL ") + name)
s = re.sub(r"\\[{}$]", "", blk)
depth = 0; neg = False
for ch in s:
    depth += (ch == "{") - (ch == "}")
    neg = neg or depth < 0
chk("braces balanced", depth == 0 and not neg)
chk("inline $ count even", s.count("$") % 2 == 0)
chk("no display math delimiters left open", blk.count("\\[") == blk.count("\\]"))
envs = re.findall(r"\\(begin|end)\{([^}]*)\}", blk)
st = []; envok = True
for be, nm in envs:
    if be == "begin": st.append(nm)
    else: envok = envok and bool(st) and st.pop() == nm
chk("environments nested (%s)" % sorted(set(n for _, n in envs)), envok and not st)
refs = re.findall(r"\\ref\{([^}]*)\}", blk)
missing = [r for r in refs if r not in labels]
chk("all %d \\ref targets exist in SOLUTION.tex %s" % (len(refs), sorted(set(refs))), not missing)
chk("macros used are defined or standard (\\LB defined in SOLUTION.tex)", "\\newcommand{\\LB}" in sol)
chk("superseded cor:thirteen not cited", "cor:thirteen" not in blk)
chk("constants 8.031/8.141/8.289 present, f1-only 8.0317/8.1416/8.2892 absent",
    all(x in blk for x in ("8.031^", "8.141^", "8.289^")) and not any(x in blk for x in ("8.0317", "8.1416", "8.2892")))
chk("interval written as (\\pi/360,1/64]", "(\\pi/360,1/64]" in blk)
chk("cited corollary cor:threetilted states 8.031/8.141/8.289 (grep of SOLUTION.tex)",
    all(x in sol for x in ("8.031^\\circ", "8.141^\\circ", "8.289^\\circ")))
print("TEX STRUCTURE:", "ALL PASS" if ok else "SOME FAIL")
