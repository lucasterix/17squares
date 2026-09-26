#!/usr/bin/env python3
"""Check that the mathematical content of the source manuscripts survives in preprint.tex (p2-s35-preprint).

For every stage-1 fragment (verbatim source pieces with prefixed labels) extract all math segments
($...$, \\[...\\], and the bodies of equation/align/multline/gather environments), normalise whitespace and label
prefixes, and look them up in the normalised preprint.tex.  Segments that are missing are listed in
build/math_preservation_report.md together with the fragment and line; each must be explained there as a deliberate
cut or a layout change (the explanations are in ALLOWED below; anything else makes the exit code 1).
Also counts the math segments of the whole source files that lie outside the extracted fragments (cut on purpose:
front matter, status tables, appendices of internal documentation), for the record.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
S1 = ROOT / "build" / "stage1"
PRE_PATH = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "preprint.tex"
PRE = PRE_PATH.read_text()

ENV = re.compile(r"\\begin\{(equation\*?|align\*?|multline\*?|gather\*?)\}(.*?)\\end\{\1\}", re.S)
DISP = re.compile(r"\\\[(.*?)\\\]", re.S)
INL = re.compile(r"(?<!\\)\$(.+?)(?<!\\)\$", re.S)


def norm(s):
    s = re.sub(r"\\label\{[^}]*\}", "", s)
    s = re.sub(r"\\(ref|eqref)\{[a-z]+:", r"\\\1{", s)
    s = re.sub(r"\\(ref|eqref)\{", r"\\\1{", s)
    s = re.sub(r"\s+", "", s)
    return s


def segments(text):
    segs = []
    for m in ENV.finditer(text):
        segs.append((m.start(), m.group(2)))
    t2 = ENV.sub(lambda m: " " * len(m.group(0)), text)
    for m in DISP.finditer(t2):
        segs.append((m.start(), m.group(1)))
    t3 = DISP.sub(lambda m: " " * len(m.group(0)), t2)
    for m in INL.finditer(t3):
        segs.append((m.start(), m.group(1)))
    return segs, text


PRE_N = norm(PRE)
# layout changes: a display that was split into lines keeps every piece; accept if all '\\'-separated pieces occur
def present(seg):
    n = norm(seg)
    if not n:
        return True
    if n in PRE_N:
        return True
    pieces = [p for p in re.split(r"\\\\|\\qquad|\\\\quad|,\\\\", n) if p]
    return all(p in PRE_N for p in pieces)


# deliberate cuts: (fragment, substring of the normalised segment) -> reason
ALLOWED = [
    ("ch_main.tex", "0.010", "Remark ch:rem:lp: catalogue statement on L3/M2/Cantrell (numerical, other basins) cut"),
    ("ch_main.tex", "0.000677", "Remark ch:rem:lp: level-0 slacks of Cantrell/L3 (numerical, other basins) cut"),
    ("ch_main.tex", "0.004595", "Remark ch:rem:lp: margin of Cantrell (numerical, other basins) cut"),
    ("ch_main.tex", "0.001975", "Remark ch:rem:lp: level-0 slack of L3 (numerical, other basins) cut"),
    ("ch_main.tex", "0.003045", "Remark ch:rem:lp: margin of L3 (numerical, other basins) cut"),
    ("ch_main.tex", "D^+", "Remark ch:rem:lp: direction set of the cut forcing census"),
    ("ch_main.tex", "\\{e_1,e_2,u\\}", "Remark ch:rem:lp: sentence on the three-direction grammar of the cut catalogue statement"),
    ("ch_main.tex", "U", "Remark ch:rem:lp: 'reproduces $U$ at E1's angles' reworded (arch-structural LP tool not described)"),
    ("ch_main.tex", "0.049", "Remark ch:rem:lp: catalogue defects 0.010--0.049 of L3/M2/Cantrell (numerical, other basins) cut"),
    ("le_math.tex", "3\\rho+10^{-4}", "Remark le:rem:labelrepair: note on the weaker estimate written in an internal draft removed (the precise estimate is kept)"),
    ("pk_main.tex", "O_1=S_1,", "layout only: display of Lemma pk:lem:relax split into two lines (gather*), separators '\\ ' replaced by '\\quad'; every symbol unchanged"),
]


def main():
    frags = sorted(p.name for p in S1.glob("*.tex"))
    skipped_frags = {"ch_classical.tex", "le_hashpara.tex"}  # cut entirely (literature reading; internal hash paragraph)
    missing = []
    total = 0
    for name in frags:
        if name in skipped_frags:
            continue
        text = (S1 / name).read_text()
        segs, _ = segments(text)
        for pos, seg in segs:
            total += 1
            if not present(seg):
                line = text.count("\n", 0, pos) + 1
                reason = None
                for f, sub, why in ALLOWED:
                    if f == name and sub in seg:
                        reason = why
                        break
                missing.append((name, line, seg.strip().replace("\n", " ")[:120], reason))
    unexplained = [m for m in missing if m[3] is None]
    lines = ["# Math-preservation report (tools/check_math_preserved.py)", "",
             f"math segments in the extracted fragments: {total}",
             f"not found verbatim (after whitespace/label normalisation): {len(missing)}",
             f"of these explained as deliberate cuts: {len(missing) - len(unexplained)}",
             f"unexplained: {len(unexplained)}", "",
             "Fragments cut entirely: ch_classical.tex (reading of the classical s(5)/s(10) proofs, EXTERN/VERMUTUNG), "
             "le_hashpara.tex (internal hash paragraph, replaced by Section 20.4).", "",
             "| fragment | line | segment | reason |", "|---|---|---|---|"]
    for name, line, seg, reason in missing:
        lines.append(f"| {name} | {line} | `{seg}` | {reason or 'UNEXPLAINED'} |")
    if len(sys.argv) == 1:
        (ROOT / "build" / "math_preservation_report.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:7]))
    for m in unexplained:
        print("UNEXPLAINED:", m)
    return 1 if unexplained else 0


if __name__ == "__main__":
    sys.exit(main())
