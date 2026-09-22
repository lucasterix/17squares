"""Exact aggregation of the eight replay logs (no substring-success detection): each process log must end with the line
'exit 0', contain exactly two 'verified N/N leaves, failures 0' lines with N equal to the leaf count of its file, and one
'ALL CHECKS PASSED' line; the union of files must be all 16 cells."""
import re, glob, json
logs=sorted(glob.glob('replay_[0-9]*_[0-9]*.log')); assert len(logs)==8, logs
cells=set(); ok=True
for lg in logs:
    lines=open(lg).read().splitlines()
    if lines[-1]!='exit 0': ok=False; print(lg,"bad exit line:",lines[-1])
    heads=[m for m in (re.match(r'(cert_k(\d)r(\d)\.jsonl): (\d+) leaves; tiling: tiling OK',l) for l in lines) if m]
    vers=[m for m in (re.match(r'\s*verified (\d+)/(\d+) leaves, failures (\d+),',l) for l in lines) if m]
    if len(heads)!=2 or len(vers)!=2: ok=False; print(lg,"unexpected structure")
    for h,v in zip(heads,vers):
        n=sum(1 for _ in open(h.group(1)))
        if not (int(h.group(4))==n and int(v.group(1))==n and int(v.group(2))==n and int(v.group(3))==0): ok=False; print(lg,"mismatch",h.group(1))
        cells.add((int(h.group(2)),int(h.group(3))))
    if lines.count('ALL CHECKS PASSED')!=1: ok=False; print(lg,"passed-line count",lines.count('ALL CHECKS PASSED'))
if cells!={(k,r) for k in range(4) for r in range(4)}: ok=False; print("cells covered:",sorted(cells))
print("cells verified:",len(cells),"/16 ; REPLAY AGGREGATE:", "PASSED" if ok else "FAILED")
