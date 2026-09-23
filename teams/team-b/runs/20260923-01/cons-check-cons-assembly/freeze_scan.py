"""FREEZE-rule scan: any float side below U anywhere in the producer's run results or polished pools?
Scans every results.jsonl row (L_best, L_penalty_polish, stage data) and every number stored under a key
starting with 'L' in pool/*.json. Float discovery data only.  Usage: python freeze_scan.py -> out/freeze_scan.json"""
import glob
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
PROD = HERE.parent / 'cons-assembly'
U = 4.67553009360455
hits, n_rows, n_vals, minL = [], 0, 0, None


def walk(o, src):
    global n_vals, minL
    if isinstance(o, dict):
        for k, v in o.items():
            if k.startswith('L') and k not in ('Lt',) and isinstance(v, (int, float)) and not isinstance(v, bool) and 3.5 < v < 6:
                n_vals += 1
                minL = v if minL is None else min(minL, v)
                if v < U - 1e-12:
                    hits.append({'src': src, 'key': k, 'value': v})
            else:
                walk(v, src)
    elif isinstance(o, list):
        for v in o:
            walk(v, src)


for f in glob.glob(str(PROD / 'runs' / '**' / 'results.jsonl'), recursive=True):
    for l in Path(f).read_text(encoding='utf-8').splitlines():
        if l.strip():
            n_rows += 1
            walk(json.loads(l), Path(f).relative_to(PROD).as_posix())
for f in glob.glob(str(PROD / 'pool' / '*.json')) + glob.glob(str(PROD / 'runs' / '**' / 'summary.json'), recursive=True):
    walk(json.loads(Path(f).read_text(encoding='utf-8')), Path(f).relative_to(PROD).as_posix())
out = {'rows_scanned': n_rows, 'L_values_scanned': n_vals, 'min_L_seen': minL, 'below_U_hits': hits[:50],
       'n_below_U': len(hits), 'frozen_dir_entries': [p.name for p in (PROD / 'FROZEN').iterdir()]}
with open(HERE / 'out' / 'freeze_scan.json', 'w', encoding='utf-8', newline='\n') as fh:
    json.dump(out, fh, indent=1)
    fh.write('\n')
print(json.dumps({k: v for k, v in out.items() if k != 'below_U_hits'}), hits[:10])
