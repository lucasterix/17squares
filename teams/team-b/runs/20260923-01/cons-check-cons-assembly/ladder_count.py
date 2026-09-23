"""Recount ladder stages with target side below U in the producer's energy-mode results (float discovery data).
Usage: python ladder_count.py -> out/ladder_count.json"""
import glob
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
U = 4.67553009360455
res = {}
tot, feas, minE = 0, 0, None
for f in sorted(glob.glob(str(HERE.parent / 'cons-assembly' / 'runs' / 'B[3-5]' / '*' / 'results.jsonl'))):
    n = nf = 0
    for l in Path(f).read_text(encoding='utf-8').splitlines():
        if not l.strip():
            continue
        r = json.loads(l)
        for k, st in enumerate(r.get('stages', [])):
            if k > 0 and st['Lt'] < U:
                n += 1
                e = st.get('bestE')
                if e is not None and e < 1e-22:
                    nf += 1
                if e is not None:
                    minE = e if minE is None else min(minE, e)
    if n:
        res[Path(f).relative_to(HERE.parent / 'cons-assembly').as_posix()] = {'stages_below_U': n, 'feasible': nf}
    tot += n
    feas += nf
out = {'per_run': res, 'total_stages_below_U': tot, 'feasible': feas, 'min_bestE': minE}
with open(HERE / 'out' / 'ladder_count.json', 'w', encoding='utf-8', newline='\n') as fh:
    json.dump(out, fh, indent=1)
    fh.write('\n')
print(json.dumps(out, indent=1))
