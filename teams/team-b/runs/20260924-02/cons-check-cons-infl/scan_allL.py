"""Scan every top-level numeric field whose name starts with 'L' in every n=17 log record (floats; triage)."""
import json, glob, os
from pathlib import Path
OBJ = Path(__file__).resolve().parent.parent / 'cons-infl'
UF = 4.675530093604551
best = {}
cnt_below = 0; band = []
for f in sorted(glob.glob(str(OBJ / '**' / '*.jsonl'), recursive=True)):
    rel = os.path.relpath(f, OBJ).replace(os.sep, '/')
    if 'negctl' in rel or 'CAL1' in rel:
        continue
    for ln, l in enumerate(open(f, encoding='utf-8'), 1):
        if not l.strip():
            continue
        r = json.loads(l)
        for k, v in r.items():
            if k.startswith('L') and isinstance(v, (int, float)) and not isinstance(v, bool):
                if k not in best or v < best[k][0]:
                    best[k] = (v, rel, ln)
                if v < UF:
                    cnt_below += 1
print('fields', {k: (v[0], v[0] - UF, v[1], v[2]) for k, v in best.items()})
print('values below U_float:', cnt_below)
