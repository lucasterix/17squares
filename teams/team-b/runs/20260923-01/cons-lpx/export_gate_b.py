"""Exact export of every distinct catalogue record (L < 4.70) of gate (b). python export_gate_b.py"""
import json, glob, os
from pathlib import Path
import export_exact as X

stratum = json.load(open('strata/e1v.json', encoding='utf-8'))
out = []
seen = set()
for f in sorted(glob.glob('runs/gate_b/*.jsonl')):
    for line in open(f, encoding='utf-8'):
        r = json.loads(line)
        if r['type'] != 'record' or r['key'] in seen:
            continue
        seen.add(r['key'])
        name = 'GB_%s_%s' % (Path(f).stem[-4:], r['key'].replace('.', 'p'))
        rec = X.export_record(r, stratum, name, meta={'source': Path(f).as_posix(), 'first': r['first'], 'sig': r['sig']})
        out.append({k: rec.get(k) for k in ('candidate_path', 'L', 'L_float', 'compare_U', 'own_check', 'master_verifier',
                                             'lp_info', 'fallback', 'L_float_walk', 'cell_optimal_exact', 'source', 'first', 'sig')})
json.dump(out, open('exact/gate_b_exports.json', 'w', encoding='utf-8', newline='\n'), indent=1)
for o in out:
    print(o['candidate_path'], o['L_float'], o['compare_U'], o['own_check']['admissible'], o['master_verifier'],
          o['lp_info']['pivots'], o.get('fallback'))
