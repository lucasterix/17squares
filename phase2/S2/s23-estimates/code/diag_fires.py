"""Diagnostic (FLOAT): how often do the variant closers fire on evaluated nodes (all children evaluated by the Knuth
dives, not only dive ends)?  usage: diag_fires.py Ltag n_dives cfg1 cfg2 ...  where cfg = profile:variant[:r]"""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, est23
BASE = os.path.dirname(HERE)
profs = json.load(open(os.path.join(BASE, 'results', 'profiles23.json')))
from charge23 import T_TAGS
Ltag = sys.argv[1]; n = int(sys.argv[2])
Lval = {'Um1e-4': 4.675430093604551, 'Um2e-3': 4.673530093604551, '4.640020': 4.64002}.get(Ltag) or float(Ltag)
res = []
for spec in sys.argv[3:]:
    parts = spec.split(':'); c = dict(profile=parts[0], variant=parts[1], Ltag=Ltag, L=Lval, k=64)
    if len(parts) > 2: c['r'] = float(parts[2])
    eng, desc, cs = est23.build_engine(c, profs)
    cnt = {}
    for cl in eng.closers:
        nm = type(cl).__name__; cnt[nm] = [0, 0]; f0 = cl.close
        def wrap(e, lo, hi, f0=f0, nm=nm):
            cnt[nm][0] += 1; v = f0(e, lo, hi); cnt[nm][1] += int(bool(v)); return v
        cl.close = wrap
    rng = np.random.default_rng(12345); t0 = time.process_time(); nodes = 0
    for t in range(n):
        ds, faces, out, lp = eng.dive_path(rng); nodes += sum(ds) + 1
    r = dict(spec=spec, Ltag=Ltag, dives=n, evals_approx=nodes, calls_fires=cnt, cpu=time.process_time() - t0)
    print(json.dumps(r)); res.append(r)
with open(os.path.join(BASE, 'results', 'diag_fires_%s.jsonl' % Ltag), 'a') as f:
    for r in res: f.write(json.dumps(r) + '\n')
