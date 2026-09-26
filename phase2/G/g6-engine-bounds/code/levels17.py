"""
Exact node counts per depth of the top of the n = 17 cell tree (depth-limited complete DFS), per variant.
This is exact (FLOAT engine) and needs no estimator: level sizes N_d for d <= D, and the level growth
ratios N_{d+1}/N_d.  usage: python levels17.py <variant> <profile> <D> [time_limit_s]
writes results/levels17_<variant>_<profile>_D<D>.json
"""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from engine6 import *            # noqa
from realrun import build

G = os.path.dirname(HERE)
LUM = 4.675430093604551


def levels(eng, D, time_limit):
    eng.reset()
    t0 = time.process_time()
    cnt = [0] * (D + 1)
    ends = [dict() for _ in range(D + 1)]
    lo = eng.lo0.copy(); hi = eng.hi0.copy()
    out, kids, lo, hi = eng.eval_node(lo, hi, first=True)
    cnt[0] = 1
    ends[0][OUT_NAMES[out]] = 1
    stack = []
    if out == OUT_BRANCH and D > 0:
        stack.append([kids, 0, eng.nrows, eng.status.copy(), lo, hi, eng.branch_pair, eng.xstate.copy(), 0])
    complete = True
    while stack:
        fr = stack[-1]
        if fr[1] >= len(fr[0]):
            stack.pop()
            continue
        f = fr[0][fr[1]]
        fr[1] += 1
        eng.truncate_rows(fr[2])
        eng.status[:] = fr[3]
        eng.xstate[:] = fr[7]
        eng.add_face_row(f)
        eng.status[fr[6]] = DECIDED
        l2 = fr[4].copy(); h2 = fr[5].copy()
        out, kids, l2, h2 = eng.eval_node(l2, h2)
        d = fr[8] + 1
        cnt[d] += 1
        ends[d][OUT_NAMES[out]] = ends[d].get(OUT_NAMES[out], 0) + 1
        if out == OUT_PACKING:
            with open(os.path.join(G, 'logs', 'levels17_PACKING.log'), 'a') as fh:
                fh.write('packing leaf %s\n' % eng.last_packing.tolist())
        if out == OUT_BRANCH and d < D:
            stack.append([kids, 0, eng.nrows, eng.status.copy(), l2, h2, eng.branch_pair, eng.xstate.copy(), d])
        if time.process_time() - t0 > time_limit:
            complete = False
            break
    eng.reset()
    return cnt, ends, complete, time.process_time() - t0


if __name__ == '__main__':
    var, pname, D = sys.argv[1], sys.argv[2], int(sys.argv[3])
    tl = float(sys.argv[4]) if len(sys.argv) > 4 else 1800
    pa = json.load(open(os.path.join(G, 'base', 'profiles.json')))
    prof = Profile(pa[pname]['angles_deg'], LUM, pname)
    eng = build(var, prof, dict(branch='failfirst_viol'))
    cnt, ends, complete, cpu = levels(eng, D, tl)
    nb = [ends[d].get('branch', 0) for d in range(D + 1)]
    res = dict(var=var, profile=pname, L=LUM, D=D, level_nodes=cnt, level_branch=nb, ends=ends, complete=complete,
               cpu_s=cpu, ms_per_node=1e3 * cpu / max(1, sum(cnt)),
               growth=[cnt[d + 1] / cnt[d] if cnt[d] else None for d in range(D)])
    json.dump(res, open(os.path.join(G, 'results', 'levels17_%s_%s_D%d.json' % (var, pname, D)), 'w'), indent=1)
    print(var, pname, 'D', D, 'complete', complete, 'cpu %.0fs' % cpu, 'levels', cnt, flush=True)
