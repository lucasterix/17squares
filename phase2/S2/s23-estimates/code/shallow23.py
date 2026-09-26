"""Frozen-weight 'conditional counting' sample at shallow nodes (FLOAT; a cheap proxy only).

True conditional counting re-optimises the counting weights for the node region (an LP of 5-13 min per node, PLAN
v2.1 section 1); that is NOT done here.  Instead, for ~20 shallow nodes (depth 3..6, reached by uniform-child dives of
the base rule (a)) we report the frozen-weight charge-table bound S(node)/M = sum_i m_i / M (Kleddamag v1.1.0
frozen weights, MIT; S8 engine; k=64 tables), i.e. how far the frozen weights are from closing that node
(closure needs S/M > 1).  runq task: {"kind": "py", "module": "shallow23", "profile": ..., "L": ..., "Ltag": ...}.
"""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from engine import Profile, OUT_BRANCH
from engine23 import Engine23
from charge23 import ChargeClosure
import est23

BASE = os.path.dirname(HERE)


def main_task(t, profs, log):
    name = 'SHALLOW_%s_L%s' % (t['profile'], t['Ltag'])
    prof = Profile(profs[t['profile']]['angles_deg'], t['L'], t['profile'])
    eng = Engine23(prof, branch='failfirst_viol')
    cl = ChargeClosure(prof, t['Ltag'], int(t.get('k', 64)))
    rng = np.random.default_rng(est23.seed_of(name))
    recs = []
    root = cl.node_sum(eng.lo0.copy(), eng.hi0.copy()) / cl.M
    tries = 0
    while len(recs) < int(t.get('n', 20)) and tries < 400:
        tries += 1
        d = int(rng.integers(3, 7))
        ds, faces, out, lp = eng.dive_path(rng, max_depth=d)
        if len(faces) < d or out != OUT_BRANCH:
            continue
        lo, hi = eng.last_box
        s = cl.node_sum(lo, hi) / cl.M
        w = float(np.mean(np.concatenate([hi[:17] - lo[:17], hi[17:] - lo[17:]])))
        recs.append(dict(depth=d, sum_over_M=s, mean_box_width=w))
    v = np.array([r['sum_over_M'] for r in recs])
    summ = dict(name=name, config=t, root_sum_over_M=root, n=len(recs), nodes=recs,
                median=float(np.median(v)), max=float(v.max()), min=float(v.min()),
                frac_closed=float(np.mean(v > 1.0)),
                note='frozen-weight proxy, not LP-reoptimised conditional counting')
    os.makedirs(os.path.join(BASE, 'results', 'shallow'), exist_ok=True)
    json.dump(summ, open(os.path.join(BASE, 'results', 'shallow', name + '.json'), 'w'), indent=1)
    log('DONE %s root S/M=%.4f shallow median %.4f max %.4f closed %.2f' % (name, root, summ['median'], summ['max'],
                                                                         summ['frac_closed']))
    return dict(name=name, median=summ['median'])
