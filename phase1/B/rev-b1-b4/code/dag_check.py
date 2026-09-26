"""Check whether b4's DP back-pointer structure is acyclic (so that 'certificate tree', size and level read-outs are
meaningful) and re-evaluate acyclic certificates independently (tree_verify.py). D+ directions as in b4
(run_tb_exactdirs.py: group means + exact normals). FLOAT."""
import sys, os, json, math
sys.dont_write_bytecode = True
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tree_verify as TV
from dinkelbach_level0 import load, exact_normals, U
from cclib import normalize
res = []
ids = ['B%03d' % q for q in range(0, 16)]
for idq in ids:
    P, L, w, h = normalize(np.array(load(idq)['sq'], float))
    EX = exact_normals(P)
    for Bud in (0, 1, 2):
        try:
            r = TV.solve_and_verify(P, L, Bud, extra_deg=tuple(EX))
            rec = dict(id=idq, L=L, k=Bud, cycle=False, slack_dp=L - r['bound_dp'], slack_indep=L - r['bound_indep'],
                       nsq=len(r['squares']), n_exact=r['stats']['exact'], min_gap=r['stats']['min_gap'])
        except RuntimeError as e:
            rec = dict(id=idq, L=L, k=Bud, cycle=True, err=str(e))
        except AssertionError as e:
            rec = dict(id=idq, L=L, k=Bud, cycle=None, err='assert ' + str(e))
        res.append(rec)
        print(rec, flush=True)
json.dump(res, open(os.path.join(HERE, '..', 'runs', 'dag_check.json'), 'w'), indent=1)
