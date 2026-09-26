"""measured per-node overhead of the variant closure tests at n = 17 (E1 profile, L = U - 0.002, rule
failfirst_viol).  Worst-case dummies: (b) 17 roles whose cells are the whole container (full matching) and
24 word inequalities, the last one unsatisfiable (all checked, never closes); (c) BallClosure r = 0.05 (real
E1 data); (d) 17 x (900 x 900) random table, M = inf (all lookups, never closes); (e) chain-first order.
Only ms/node and LP/node are reported (no tree-size quantity)."""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from engine import Profile, Engine
from variants import BallClosure, WordClosure, ChargeTable, chain_pairs

U = 4.675530093604550951634
prof = json.load(open(os.path.join(HERE, 'profiles.json')))
ang = prof['E1']['angles_deg']
L = U - 0.002
nd = int(sys.argv[1]) if len(sys.argv) > 1 else 200
out = []
def run(tag, setup, branch='failfirst_viol', chain=None):
    pr = Profile(ang, L, 'E1')
    E = Engine(pr, branch=branch, chain_order=chain(pr) if chain else None)
    setup(E, pr)
    rng = np.random.default_rng(777)
    E.dive(rng)
    E.stats['lp'] = 0
    t0 = time.process_time(); nodes = 0
    for t in range(nd):
        ds, pn, cpu, lp, o = E.dive(rng)
        nodes += pn
    cpu = time.process_time() - t0
    rec = dict(variant=tag, dives=nd, nodes=nodes, ms_per_node=1e3 * cpu / nodes, lp_per_node=E.stats['lp'] / nodes,
               ms_per_dive=1e3 * cpu / nd)
    print(json.dumps(rec), flush=True); out.append(rec)

run('a_base', lambda E, pr: None)
def setb(E, pr):
    n = pr.n
    spec = dict(role_box=[(0, L, 0, L)] * n, role_class=[int(c) for c in pr.class_of],
                ineqs=[(k % n, (k + 1) % n, 1.0, 0.0, -1e9) for k in range(23)] + [(0, 1, 1.0, 0.0, 1e9)])
    E.closers.append(WordClosure(spec, n))
run('b_word_dummy', setb)
run('c_ball_r0.05', lambda E, pr: E.closers.append(BallClosure(pr, 0.05)))
def setd(E, pr):
    rng = np.random.default_rng(1)
    k = len(pr.classes)
    E.closers.append(ChargeTable([rng.random((900, 900)) for _ in range(k)], [(0.0, 0.0)] * k, L / 900, float('inf'), pr.class_of))
run('d_table_dummy', setd)
run('e_chainfirst', lambda E, pr: None, branch='chainfirst', chain=lambda pr: chain_pairs(pr, -39.8049589798, 0.0))
base = out[0]['ms_per_node']
for r in out:
    r['overhead_factor'] = r['ms_per_node'] / base
json.dump(out, open(os.path.join(HERE, 'results', 'variant_overhead.json'), 'w'), indent=1)
print({r['variant']: round(r['overhead_factor'], 2) for r in out})
