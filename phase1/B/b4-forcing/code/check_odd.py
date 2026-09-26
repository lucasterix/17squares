"""Examine census endpoints below 4.69 that are not level-2 tight: vertex-vertex contacts, translational / full KKT
stress feasibility (B2's cclib, FLOAT).  Writes runs/check_odd.json."""
import sys, json
import numpy as np
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/src')
from cclib import contact_rows, build_A, e_vec, lp_feasible, normalize
out = []
for f in ('../runs/chainbreak_w0.jsonl', '../runs/local_w0.jsonl'):
    for l in open(f):
        r = json.loads(l)
        if r.get('maxover', 1) < 1e-11 and r['L'] < 4.69 and 'c3' in r and not (r.get('c3p2') is not None and r['c3p2'] <= 1e-6):
            P, L, w, h = normalize(np.array(r['P'], float))
            n = len(P)
            rows = contact_rows(P, L, 1e-7)
            nvv = sum(1 for q in rows if q['vv'])
            res = {}
            for mode in ('trans', 'full'):
                for usevv in (False, True):
                    cols = [k for k, q in enumerate(rows) if usevv or not q['vv']]
                    A = build_A(rows, n, mode)
                    ok, x = lp_feasible(A, e_vec(n, mode), np.array(cols))
                    res['%s_%s' % (mode, 'withvv' if usevv else 'novv')] = bool(ok)
            rec = dict(src=f, seed=r['seed'], L=L, nrows=len(rows), n_vv_rows=nvv, straight=r['straight'], c3p2=r['c3p2'], c4=r['c4'], **res)
            out.append(rec)
            print(json.dumps(rec))
json.dump(out, open('../runs/check_odd.json', 'w'), indent=1)
