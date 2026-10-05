"""LP-Löser-Vergleich an einem Rundenzustand (F/schranke, 05.10.2026).  NUMERISCH, nur lesend gegenüber den Zuständen.
Baut das LP wie eine Runde (Spalten: w > 0 des Zustands, aufgefüllt bis BENCH_COLS, alle gespeicherten Zeilen), löst kalt und
fährt dann BENCH_IT Schnittebenen-Iterationen (run_capped, echte Separation, ohne Bepreisung/Auffrischung).  Die Lösereinstellung
kommt aus der Umgebung (LP_SOLVER, LP_TUNE, optional HIGHS_SIMPLEX_STRATEGY).  Ausgabe: Zeiten je Iteration, M-Verlauf, Summe.
usage: lp_bench.py STATE.pkl TAG"""
import os, sys, time, pickle, json
import numpy as np
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools'))
import tbnb, sysbuild
from tied_lp import TiedCappedLP
import capped_lp
st = pickle.load(open(sys.argv[1], 'rb')); tag = sys.argv[2]
tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + st['meta']['fam']))
classes, order, width = st['classes'], st['order'], st['width']
fcs = [tbnb.fclass(classes[i], width) for i in order]; need = fcs[0]['n']
pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
w = np.asarray(st['vertex']['w'])
ncol = int(os.environ.get('BENCH_COLS', '3000'))
pos = np.nonzero(w > 0)[0].tolist()
rest = [i for i in range(len(w)) if w[i] <= 0]
rng = np.random.default_rng(1)
rest = rng.permutation(rest)[:max(0, ncol - len(pos))].tolist()
keep = sorted(set(pos) | set(rest))
S, _, _ = sysbuild.build_system(tbnb.G['S'], pts, rules, keep=keep)
lp = TiedCappedLP(S, tbnb.LF, fcs, cap=120.0, wmax=2.0)
ss = os.environ.get('HIGHS_SIMPLEX_STRATEGY')
if ss:
    lp.h.setOptionValue('simplex_strategy', int(ss))
lp.add_rows(list(st['placements']))
t0 = time.time(); M0 = lp.solve(); t_cold = time.time() - t0
print('%s: Spalten %d (w>0 %d), Zeilen %d, kalt M %.5f in %.1f s, Status %s' % (tag, S.K if hasattr(S, 'K') else len(S.orbits), len(pos),
      len(st['placements']), M0, t_cold, lp.status), flush=True)
t1 = time.time()
status, M, info = capped_lp.run_capped(lp, need, maxit=int(os.environ.get('BENCH_IT', '30')), eps_split=None, verbose=True, every=1,
                                       cap_rows=2000, stall_it=8, purge_min=3000)
print('RESULT ' + json.dumps(dict(tag=tag, status=status, M=float(M), it=info.get('it'), t_cold=round(t_cold, 1),
                                  t_iter=round(time.time() - t1, 1), rows=lp.nrows)), flush=True)
