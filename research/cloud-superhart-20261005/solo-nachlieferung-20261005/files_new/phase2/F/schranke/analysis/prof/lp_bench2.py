"""Wie lp_bench.py, aber je Solve: Simplex-Iterationen, Zeit des HiGHS-Laufs und Zeit außerhalb (Separation, Zeilenaufbau).
usage: lp_bench2.py STATE.pkl TAG"""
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
pos = np.nonzero(w > 0)[0].tolist(); rest = [i for i in range(len(w)) if w[i] <= 0]
rest = np.random.default_rng(1).permutation(rest)[:max(0, ncol - len(pos))].tolist()
S, _, _ = sysbuild.build_system(tbnb.G['S'], pts, rules, keep=sorted(set(pos) | set(rest)))
lp = TiedCappedLP(S, tbnb.LF, fcs, cap=120.0, wmax=2.0)
lp.add_rows(list(st['placements']))
orig = TiedCappedLP.solve
log = []
def solve(self):
    it0 = self.h.getInfo().simplex_iteration_count; ipm0 = self.h.getInfo().ipm_iteration_count; t0 = time.time()
    v = orig(self)
    log.append((time.time() - t0, self.h.getInfo().simplex_iteration_count - it0, self.h.getInfo().ipm_iteration_count - ipm0, self.nrows))
    print('   solve %.2f s, simplex it %d, ipm it %d, rows %d, obj %.6f' % (log[-1] + (v,)), flush=True)
    return v
TiedCappedLP.solve = solve
t1 = time.time()
status, M, info = capped_lp.run_capped(lp, need, maxit=int(os.environ.get('BENCH_IT', '6')), eps_split=None, verbose=True, every=1,
                                       cap_rows=2000, stall_it=8, purge_min=3000)
tl = sum(x[0] for x in log)
print('RESULT ' + json.dumps(dict(tag=tag, it=info.get('it'), wall=round(time.time() - t1, 1), lp=round(tl, 1), simplex_it=sum(x[1] for x in log))), flush=True)
