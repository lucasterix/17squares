"""Driver: own reconstruction (own_recon.py) of every NEAR_U numeric original and every pool-representative
numeric copy of the object. Resumable; writes recon_results.json."""
import json, glob, os, sys, time
from pathlib import Path
import own_exact_check as C
import own_recon as R
HERE = Path(__file__).resolve().parent
OBJ = HERE.parent / 'cons-infl'
OUT = HERE / 'recon_results.json'
res = json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else {}
Ua, Ub = C.U_bracket(200)
jobs = []
for f in sorted(glob.glob(str(OBJ / 'NEAR_U' / '*.jsonl'))):
    rel = 'NEAR_U/' + os.path.basename(f)
    for i, l in enumerate(Path(f).read_text(encoding='utf-8').splitlines(), 1):
        rec = json.loads(l)
        if 'raw_container1' in rec:
            jobs.append((rel + ':' + str(i) + ':raw', 'raw', rec['raw_container1'], rec.get('L_raw')))
            jobs.append((rel + ':' + str(i) + ':config_unit_repaired', 'L', rec['config_unit_repaired'], rec.get('L_repaired')))
        else:
            jobs.append((rel + ':' + str(i) + ':config', 'L', rec['config'], rec.get('L_slp')))
for f in sorted(glob.glob(str(OBJ / 'exact' / '*pool*_numeric*.json'))):
    num = json.loads(Path(f).read_text(encoding='utf-8'))
    rel = 'exact/' + os.path.basename(f)
    if 'raw_container1' in num:
        jobs.append((rel + ':raw', 'raw', num['raw_container1'], None))
    else:
        jobs.append((rel + ':L', 'L', {'L': num['L'], 'squares': num['squares']}, None))
t0 = time.time()
for n, (key, kind, cfg, Lrec) in enumerate(jobs):
    if key in res:
        continue
    L0, sq, maxabs = R.from_raw_container(cfg) if kind == 'raw' else R.from_L_config(cfg)
    d = R.decide(L0, sq)
    Ls = d.pop('Lstar')
    d['Lstar_minus_U_lowerbound'] = float(Ls - Ub)
    d['Lstar_minus_U_upperbound'] = float(Ls - Ua)
    d['L_recorded_float'] = Lrec
    d['max_abs_theta_input'] = maxabs
    d['Lstar_digits'] = str(Ls.numerator * 10 ** 25 // Ls.denominator)
    res[key] = d
    if (n + 1) % 20 == 0:
        open(OUT, 'w', encoding='utf-8', newline='\n').write(json.dumps(res, indent=1))
        print(n + 1, len(jobs), round(time.time() - t0, 1), flush=True)
open(OUT, 'w', encoding='utf-8', newline='\n').write(json.dumps(res, indent=1))
print('done', len(res), 'jobs', len(jobs))
