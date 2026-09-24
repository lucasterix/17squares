"""Compare BM1 baseline records with the committed B1 records (git show 1908b1a:..., saved to the scratchpad)."""
import json, sys
from pathlib import Path
OBJ = Path(__file__).resolve().parent.parent / 'cons-infl'
S = Path(sys.argv[1])
out = {}
for fam in ('uniform', 'grid', 'insert'):
    b1 = {}
    for l in (S / ('B1_' + fam + '.jsonl')).read_text(encoding='utf-8').splitlines():
        r = json.loads(l); b1[r['start']] = r
    bm = [json.loads(l) for l in (OBJ / 'campaigns' / 'BM1' / ('base_' + fam) / 'starts.jsonl').read_text(encoding='utf-8').splitlines()]
    same_full = 0; same_L_cfg = 0; diff_keys = set(); starts = []
    for r in bm:
        starts.append(r['start'])
        q = b1.get(r['start'])
        if q is None:
            continue
        if q.get('L_repaired') == r.get('L_repaired') and q.get('config') == r.get('config'):
            same_L_cfg += 1
        a = {k: v for k, v in r.items() if k not in ('ms',)}; b = {k: v for k, v in q.items() if k not in ('ms',)}
        if a == b:
            same_full += 1
        else:
            diff_keys |= {k for k in set(a) | set(b) if a.get(k) != b.get(k)}
    out[fam] = {'bm1': len(bm), 'starts_range': [min(starts), max(starts)], 'b1_records': len(b1), 'identical_L_and_config': same_L_cfg,
                'identical_all_fields_but_ms': same_full, 'differing_fields': sorted(diff_keys)}
print(json.dumps(out, indent=1))
Path(Path(__file__).resolve().parent / 'cmp_B1.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
