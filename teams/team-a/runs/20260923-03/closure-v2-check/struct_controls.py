#!/usr/bin/env python3
"""Negative controls for tex_struct.py plus a tabular column-count check on v2.
Mutations of v2 (in memory, written to a scratch file under out/) must each be detected."""
import os, re, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tex_struct import check
V2 = 'teams/team-a/runs/20260923-03/closure-v2/FIFTEEN_CORE_CLOSURE_v2.tex'
src = open(V2, encoding='utf-8').read()
os.makedirs(os.path.join(os.path.dirname(__file__), 'out'), exist_ok=True)
tmp = os.path.join(os.path.dirname(__file__), 'out', 'mut.tex')
muts = {
  'D1 reverted': (r"repair {$E\subset[0,L]$}]", r"repair $E\subset[0,L]$]"),
  'drop brace': (r"\label{rem:F1}", r"\label{rem:F1"),
  'drop end itemize': ("Master review is pending.\n\\end{itemize}", "Master review is pending.\n"),
  'undefined ref': (r"Remark~\ref{rem:F1}; it changes", r"Remark~\ref{rem:F2}; it changes"),
  'bare underscore': (r"run\_all.sh r1\_jb", r"run_all.sh r1\_jb"),
  'dup label': (r"\label{rem:F1}", r"\label{sec:audits}"),
  'unclosed dollar': (r"$p_1/K_1+p_2/K_2\le\gamma$; a non-positive", r"$p_1/K_1+p_2/K_2\le\gamma; a non-positive"),
}
ok = True
for name, (a, b) in muts.items():
    assert src.count(a) >= 1, name
    open(tmp, 'w').write(src.replace(a, b, 1))
    errs, _ = check(tmp)
    det = bool(errs)
    ok &= det
    print(f'{name:18s} detected={det}  first={errs[0][:70] if errs else None}')
os.remove(tmp)
# tabular column counts (v2)
body = src
nt = 0
for m in re.finditer(r'\\begin\{tabular\}\{((?:[^{}]|\{[^{}]*\})*)\}(.*?)\\end\{tabular\}', body, re.S):
    spec, content = m.group(1), m.group(2)
    spec2 = re.sub(r'@\{[^}]*\}', '', spec)
    spec2 = re.sub(r'p\{[^}]*\}', 'p', spec2)
    ncol = len(re.findall(r'[lcrp]', spec2))
    rows = [r for r in re.split(r'\\\\', content)]
    line0 = body[:m.start()].count('\n') + 1
    for r in rows:
        r2 = re.sub(r'\\(toprule|midrule|bottomrule|hline)', '', r).strip()
        r2 = re.sub(r'(?<!\\)%.*', '', r2).strip()
        if not r2: continue
        amp = len(re.findall(r'(?<!\\)&', r2))
        if amp != ncol - 1:
            ok = False; print(f'tabular at line {line0}: row with {amp} & for {ncol} cols: {r2[:60]!r}')
    nt += 1
print(f'tabulars checked: {nt}')
print('CONTROLS PASS' if ok else 'CONTROLS FAIL')
