"""Own retroactive near-U scan over every JSONL log of the object (campaigns/, smoke/, control_run/replay/).
Floats only (discovery-level triage; no decision is based on it).  Writes scan_retro.json."""
import json, glob, os, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
OBJ = HERE.parent / 'cons-infl'
BS = chr(92)
UF = 4.675530093604551
BAND = 1e-6
SIDE_KEYS = ('L_final_raw', 'L_repaired', 'L_billiard', 'L_slp', 'L_raw', 'L_start_wp')
near = {}
for f in glob.glob(str(OBJ / 'NEAR_U' / '*.jsonl')):
    for l in Path(f).read_text(encoding='utf-8').splitlines():
        r = json.loads(l)
        for k in ('L_raw', 'L_slp', 'L_repaired'):
            if k in r:
                near[repr(r[k])] = near.get(repr(r[k]), 0) + 1
out = {'files': 0, 'records': 0, 'n17_records': 0, 'flag_side': [], 'flag_res_repaired': [], 'raw_res_below_-1e-14': 0,
       'raw_res_min': None, 'max_abs_theta_by_dir': {}, 'unmatched': [], 'min_side_n17': None}
files = []
for sub in ('campaigns', 'smoke', 'control_run'):
    files += glob.glob(str(OBJ / sub / '**' / '*.jsonl'), recursive=True)
for f in sorted(files):
    rel = os.path.relpath(f, OBJ).replace(os.sep, '/')
    if 'negctl' in rel:
        continue
    out['files'] += 1
    retained_file = '/NEAR_U/' in rel or '/FROZEN/' in rel
    with open(f, encoding='utf-8') as fh:
        for ln, l in enumerate(fh, 1):
            if not l.strip():
                continue
            r = json.loads(l)
            out['records'] += 1
            n = r.get('n', 17)
            rc = r.get('raw_container1')
            if rc:
                n = len(rc['squares'])
                m = max(abs(float(q['theta'])) for q in rc['squares'])
                d = rel.rsplit('/', 1)[0]
                out['max_abs_theta_by_dir'][d] = max(out['max_abs_theta_by_dir'].get(d, 0.0), m)
            elif 'config' in r and isinstance(r['config'], dict):
                n = len(r['config']['squares'])
            if n != 17:
                continue
            out['n17_records'] += 1
            sides = [(k, r[k]) for k in SIDE_KEYS if isinstance(r.get(k), (int, float))]
            if sides:
                smin = min(v for _, v in sides)
                if out['min_side_n17'] is None or smin < out['min_side_n17'][0]:
                    out['min_side_n17'] = [smin, rel, ln]
                hit = [(k, v) for k, v in sides if v <= UF + BAND and k != 'L_start_wp']
                if hit:
                    rec = {'file': rel, 'line': ln, 'hits': hit, 'retention_file': retained_file}
                    out['flag_side'].append(rec)
                    if not retained_file:
                        matched = any(repr(v) in near for _, v in hit)
                        if not matched:
                            out['unmatched'].append(rec)
            for key in ('res_repaired', 'res_slp'):
                rr = r.get(key)
                if isinstance(rr, dict):
                    for kk in ('wall', 'pair'):
                        v = rr.get(kk)
                        if isinstance(v, (int, float)) and -1e-9 < v < 0:
                            out['flag_res_repaired'].append({'file': rel, 'line': ln, key: rr, 'retention_file': retained_file})
            rr = r.get('res_raw_unit')
            if isinstance(rr, dict):
                for kk in ('wall', 'pair'):
                    v = rr.get(kk)
                    if isinstance(v, (int, float)):
                        if out['raw_res_min'] is None or v < out['raw_res_min'][0]:
                            out['raw_res_min'] = [v, rel, ln]
                        if v < -1e-14:
                            out['raw_res_below_-1e-14'] += 1
out['n_flag_side'] = len(out['flag_side'])
out['n_flag_side_in_logs'] = sum(1 for x in out['flag_side'] if not x['retention_file'])
out['n_flag_res_repaired'] = len(out['flag_res_repaired'])
Path(HERE / 'scan_retro.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
print(json.dumps({k: v for k, v in out.items() if k not in ('flag_side', 'flag_res_repaired')}, indent=1)[:4000])
