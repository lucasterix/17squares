"""E1-pattern root LP with the FULL untied system (no KEEP) vs restricted: converged value."""
import sys, os, time, json, pickle, math
import numpy as np
from fractions import Fraction as F
from interval_lp import make_intervals
from untied_lp import untied_systems
from capped_lp import CappedLP, run_capped
T = F(4675530093604551, 10**15); L = float(T); THI = F(20711, 50000)
keep = None if sys.argv[1] == 'full' else set(pickle.load(open(sys.argv[1], 'rb')))
S, Sm, par = untied_systems(L, keep)
print('K', len(S.orbits), flush=True)
root = json.load(open('bnb_e1/root.json'))
full = make_intervals(0, THI, F(1, 6000))
fcl = [dict(n=c['n'], boxes=[tuple(float(F(v)) for v in c['box'])], ivs=full, mirrors=(False, True)) for c in root['classes']]
lp = CappedLP(S, Sm, L, fcl, full, cap=120.0, wmax=2.0)
rows = pickle.load(open('bnb_e1/warm.pkl', 'rb'))
def inbox(b, p): return b[0] - 1e-12 <= p[0] <= b[1] + 1e-12 and b[2] - 1e-12 <= p[1] <= b[3] + 1e-12
n = 0
for p, b in rows:
    for j, c in enumerate(fcl):
        if inbox(c['boxes'][0], p):
            lp.add_row(j, p, b); n += 1; break
print('warm', n, flush=True)
t0 = time.time()
st, M, info = run_capped(lp, 6, verbose=True, every=10, t_budget=float(sys.argv[2]) if len(sys.argv) > 2 else 7200)
print('RESULT', sys.argv[1], st, 'M %.6f' % M, info.get('it'), 'time %.0f' % (time.time() - t0), flush=True)
