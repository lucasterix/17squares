"""Begrenzen Kappe/Gewichtsschranke den LP-Wert? (F/schranke, 05.10.2026).  NUMERISCH, nur lesend gegenüber den Zuständen.
Baut das LP eines gespeicherten Zustands (alle Spalten des Zustands, alle gespeicherten Zeilen) und löst es einmal mit
CAP/WMAX wie in den Runden (120/2) und einmal gelockert (1200/20 bzw. 12000/200).  Gleiche Zeilen, keine Separation:
der Unterschied zeigt, ob die Schranken den Wert auf diesen Zeilen begrenzen.  usage: bound_test.py STATE.pkl"""
import os, sys, pickle, time, json
import numpy as np
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools'))
import tbnb, sysbuild
from tied_lp import TiedCappedLP
st = pickle.load(open(sys.argv[1], 'rb'))
tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + st['meta']['fam']))
classes, order, width = st['classes'], st['order'], st['width']
fcs = [tbnb.fclass(classes[i], width) for i in order]; need = fcs[0]['n']
pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
S, _, _ = sysbuild.build_system(tbnb.G['S'], pts, rules)
rows = list(st['placements'])
out = dict(state=os.path.basename(sys.argv[1]), need=need, M_state=float(st['vertex']['M']), columns=len(S.orbits), rows=len(rows))
for cap, wmax in [(120.0, 2.0), (1200.0, 20.0), (12000.0, 200.0)]:
    t0 = time.time()
    lp = TiedCappedLP(S, tbnb.LF, fcs, cap=cap, wmax=wmax)
    lp.add_rows(rows)
    M = lp.solve()
    w = np.asarray(lp.w)
    out['cap%g_wmax%g' % (cap, wmax)] = dict(M=float(M), status=lp.status, cost=float(S.cost @ w), n_at_wmax=int((w >= wmax * (1 - 1e-6)).sum()), secs=round(time.time() - t0, 1))
print(json.dumps(out))
