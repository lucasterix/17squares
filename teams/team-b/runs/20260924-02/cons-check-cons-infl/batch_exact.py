"""Run own checker + master verifier on every exact candidate of the object (exact/, FROZEN/, NEAR_U/).
Output: results_exact.json (resumable: already-done files are skipped)."""
import json, hashlib, subprocess, sys, glob, os
from fractions import Fraction as F
from pathlib import Path
import own_exact_check as C
HERE = Path(__file__).resolve().parent
OBJ = HERE.parent / 'cons-infl'
OUT = HERE / 'results_exact.json'
res = json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else {}
Ua, Ub = C.U_bracket(200)
files = sorted(glob.glob(str(OBJ / 'exact' / '*_exact.json')))
for sub in ('FROZEN', 'NEAR_U'):
    for f in sorted(glob.glob(str(OBJ / sub / '**' / '*'), recursive=True)):
        if f.endswith('.json') and not f.endswith('.jsonl'):
            files.append(f)
n0 = len(res)
for k, f in enumerate(files):
    rel = os.path.relpath(f, OBJ).replace(os.sep, '/')
    if rel in res:
        continue
    raw = Path(f).read_bytes()
    d = json.loads(raw)
    o = C.check_candidate_obj(d)
    mp = subprocess.run([sys.executable, str(HERE / 'inputs' / 'verify_rational_packing.py'), f], capture_output=True, text=True)
    m = json.loads(mp.stdout)
    rec = {'sha256': hashlib.sha256(raw).hexdigest(), 'own_geometry': o['geometry'], 'own_L': str(o.get('L')),
           'own_cmpU': o.get('cmpU'), 'own_min_wall': str(o.get('min_wall')), 'own_min_pair_float': float(o['min_pair']) if o.get('min_pair') is not None else None,
           'own_min_wall_float': float(o['min_wall']) if o.get('min_wall') is not None else None,
           'master_exit': mp.returncode, 'master_geometry': m.get('geometry'), 'master_L': m.get('L'),
           'master_cmpU': m.get('comparison_to_reference_U'), 'master_min_wall': m.get('minimum_wall_margin'),
           'master_sha256': m.get('input_sha256')}
    L = F(o['L']) if o.get('L') is not None else None
    if L is not None:
        rec['L_minus_U_float_lowerbound'] = float(L - Ub)
        rec['L_float'] = float(L)
    # master min pair gap
    if m.get('pair_witnesses'):
        rec['master_min_pair_float'] = float(min(F(w['gap']) for w in m['pair_witnesses']))
    # producer's stored verify output
    vf = f.replace('_exact.json', '_verify.json')
    if os.path.exists(vf):
        v = json.loads(Path(vf).read_text(encoding='utf-8'))
        rec['producer_verify'] = {'geometry': v.get('geometry'), 'L': v.get('L'), 'cmp': v.get('comparison_to_reference_U'), 'sha': v.get('input_sha256')}
    rec['agree'] = (rec['own_geometry'] == rec['master_geometry'] and rec['own_L'] == rec['master_L']
                    and rec['own_cmpU'] == rec['master_cmpU'] and rec['master_sha256'] == rec['sha256'])
    res[rel] = rec
    if (k + 1) % 25 == 0:
        OUT.write_text(json.dumps(res, indent=1), encoding='utf-8', newline='\n') if False else open(OUT, 'w', encoding='utf-8', newline='\n').write(json.dumps(res, indent=1))
        print(k + 1, len(files), flush=True)
open(OUT, 'w', encoding='utf-8', newline='\n').write(json.dumps(res, indent=1))
print('done', len(res), 'new', len(res) - n0)
