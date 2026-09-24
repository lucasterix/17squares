"""Compare checker replays (./replay) with the producer's recorded start records.

Run: python compare_replays.py  -> logs/replay_compare.json
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OBJ = (HERE / '..' / '..' / '20260923-01' / 'cons-class').resolve()
R = HERE / 'replay'
FIELDS = ['ok', 'L_mbh', 'L_bisect', 'L_repaired', 'res_repaired', 'L_slp', 'res_slp', 'config', 'config_slp',
          'class_info', 'class_info_slp', 'L_best', 'curve']


def rec(path, start):
    for line in Path(path).read_text(encoding='utf-8').splitlines():
        if line.strip():
            r = json.loads(line)
            if r.get('start') == start:
                return r
    return None


def cmp(a, b, extra=()):
    diff = []
    for f in FIELDS + list(extra):
        if f in a or f in b:
            if a.get(f) != b.get(f):
                diff.append(f)
    sa, sb = (a.get('stats') or {}).get('minimizations'), (b.get('stats') or {}).get('minimizations')
    if sa != sb:
        diff.append('stats.minimizations')
    return diff


jobs = [
    ('C04 gate n11W (C04 snapshot)', R / 'c04snap_n11W_s83_k5/starts.jsonl',
     OBJ / 'campaigns/C04-calib-replay/n11W_fp_uniform_s83_start5/starts.jsonl', 5),
    ('C04 gate n10W (C04 snapshot)', R / 'c04snap_n10W_s3001_k28/starts.jsonl',
     OBJ / 'campaigns/C04-calib-replay/n10W_fp_uniform_s3001_start28/starts.jsonl', 28),
    ('C04 gate n11W (runner v2)', R / 'v2_n11W_s83_k5/starts.jsonl',
     OBJ / 'campaigns/C04-calib-replay/n11W_fp_uniform_s83_start5/starts.jsonl', 5),
    ('C04 gate n10W (runner v2)', R / 'v2_n10W_s3001_k28/starts.jsonl',
     OBJ / 'campaigns/C04-calib-replay/n10W_fp_uniform_s3001_start28/starts.jsonl', 28),
    ('C03 original n10W start 28 vs C04 snapshot replay', R / 'c04snap_n10W_s3001_k28/starts.jsonl',
     OBJ / 'campaigns/C03-calib/n10W_fp_uniform/starts.jsonl', 28),
    ('M03 E1V_j1 start 6 (M03 snapshot = v2)', R / 'm03_E1V_j1_k6/starts.jsonl',
     OBJ / 'campaigns/M03-caphom/E1V_j1/starts.jsonl', 6),
]
out = []
for name, mine, orig, k in jobs:
    a, b = rec(mine, k), rec(orig, k)
    if a is None or b is None:
        out.append({'job': name, 'error': 'record missing', 'mine': a is not None, 'orig': b is not None})
        continue
    d = cmp(a, b, extra=('ret',) if 'M03' in name else ())
    out.append({'job': name, 'start': k, 'identical_fields': not d, 'differing': d,
                'L_best_replay': a.get('L_best'), 'L_best_record': b.get('L_best'),
                'L_mbh_replay': a.get('L_mbh'), 'L_mbh_record': b.get('L_mbh'),
                'retained_replay': a.get('retained'), 'retained_record': b.get('retained')})
# negative controls
nc_mine = json.loads((R / 'negcontrol_v2.json').read_text(encoding='utf-8'))
nc_orig = json.loads((OBJ / 'controls/negcontrol_v2.json').read_text(encoding='utf-8'))
strip = lambda cs: [{k: v for k, v in c.items()} for c in cs]
out.append({'job': 'negcontrol v2', 'verdict_replay': nc_mine['NEGATIVE_CONTROLS'], 'verdict_record': nc_orig['NEGATIVE_CONTROLS'],
            'cases_identical': strip(nc_mine['cases']) == strip(nc_orig['cases'])})
# retained files of the v2 gate replay vs the producer's V2REPLAY retained files (numeric originals)
ret = []
for p in sorted((R / 'retain_v2').rglob('*.json')):
    d = json.loads(p.read_text(encoding='utf-8'))
    stage = d['stage']
    cand = list((OBJ / 'NEAR_U').glob('V2REPLAY_C04_n10W_s3001_k28__s3001_k28_%s.json' % stage))
    same = None
    if cand:
        o = json.loads(cand[0].read_text(encoding='utf-8'))
        same = (o['L_float'] == d['L_float'] and o['raw_phi_vector'] == d['raw_phi_vector']
                and o['residuals'] == d['residuals'] and o['retention_kind'] == d['retention_kind'])
    ret.append({'file': p.relative_to(R).as_posix(), 'kind': d['retention_kind'], 'L_float': d['L_float'],
                'producer_counterpart': cand[0].name if cand else None, 'numeric_original_identical': same})
out.append({'job': 'v2 retention files of gate replay', 'files': ret})
m03 = []
for p in sorted((R / 'retain_m03').rglob('*.json')) if (R / 'retain_m03').exists() else []:
    d = json.loads(p.read_text(encoding='utf-8'))
    m03.append({'file': p.relative_to(R).as_posix(), 'kind': d['retention_kind'], 'L_float': d['L_float']})
out.append({'job': 'M03 k6 replay retained files', 'files': m03})
(HERE / 'logs').mkdir(exist_ok=True)
with open(HERE / 'logs' / 'replay_compare.json', 'w', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, indent=1)
print(json.dumps(out, indent=1))
