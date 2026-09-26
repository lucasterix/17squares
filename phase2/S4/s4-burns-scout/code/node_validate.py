"""Empirical soundness check of the simulated node test (FLOAT): for accepted (leaf, branch) pairs of sampled
subtrees, draw random points p in the leaf box (plus its 2^k worst-sign vertex) and evaluate, with the SAME basis,
the pointwise weak-duality bound  g(p) - sum_{lam_i(p)<0} |lam_i(p)| S_i  and the true LP value LP(p, branch).
Sound model <=> pointwise bound >= U + mu at every sampled point (and LP >= pointwise bound).
Usage: node_validate.py <pocket|chain> <w> <b_lo> <b_hi> <n_orthants> <pts_per_leaf>"""
import sys, json, math, time
import numpy as np
sys.path.insert(0, '.')
import word
from word import build, word_lp, NV, IL, D2R, U
from bb_tree import branch_test, group_branches, COORDS, GROUPS, FULL_LINKS, ang_of, slack_bound, MU

CE = np.zeros(NV); CE[IL] = 1.0
mode = sys.argv[1]; w = float(sys.argv[2]); blo = float(sys.argv[3]); bhi = float(sys.argv[4])
nor = int(sys.argv[5]); npts = int(sys.argv[6])
rng = np.random.default_rng(3)
t0 = time.process_time()
names = COORDS[mode]; dim = len(names)
wv = [w*D2R]*(dim - 1)
brs = group_branches(mode)
word.LINKS = [l for l in FULL_LINKS if l[0] in GROUPS[mode]]
worst = dict(min_point_bound_minus_U=math.inf, min_LP_minus_bound=math.inf, n_checked=0, n_leaf_tests=0,
             n_point_violations=0, max_model_gap=0.0)
try:
    for o in range(nor):
        signs = rng.integers(0, 2, size=dim - 1) if o >= 2 else np.full(dim - 1, o)
        lo = np.array([blo*D2R] + [(-x if s == 0 else 0.0) for x, s in zip(wv, signs)])
        hi = np.array([bhi*D2R] + [(0.0 if s == 0 else x) for x, s in zip(wv, signs)])
        stack = [(lo, hi, list(range(len(brs))))]
        nodes = 0
        while stack and nodes < 1500:
            lo_, hi_, pend = stack.pop(); nodes += 1
            p0 = 0.5*(lo_ + hi_); H = 0.5*(hi_ - lo_)
            still, votes = [], {}
            for bi in pend:
                st, info = branch_test(mode, p0, H, brs[bi])
                if st == 'infeasible':
                    continue
                if st != 'pass':
                    still.append(bi); votes[info['split']] = votes.get(info['split'], 0) + 1; continue
                worst['n_leaf_tests'] += 1
                rows = info['rows']
                pts = [lo_ + rng.random(dim)*(hi_ - lo_) for _ in range(npts)]
                pts += [np.where(rng.random(dim) < 0.5, lo_, hi_) for _ in range(4)]      # random vertices
                for p in pts:
                    A, r, tags = build(ang_of(mode, p), brs[bi])
                    B = A[rows]
                    g = np.linalg.solve(B, r[rows])[IL]
                    lam = -np.linalg.solve(B.T, CE)
                    S = np.array([slack_bound(tags[k]) for k in rows])
                    pen = float(np.sum(np.where(lam < 0, -lam*S, 0.0)))
                    bound = g - pen
                    lp = word_lp(ang_of(mode, p), brs[bi])
                    worst['n_checked'] += 1
                    worst['min_point_bound_minus_U'] = min(worst['min_point_bound_minus_U'], bound - U)
                    worst['min_LP_minus_bound'] = min(worst['min_LP_minus_bound'], lp - bound)
                    worst['max_model_gap'] = max(worst['max_model_gap'], bound - info['tot'])
                    if bound < U + MU - 1e-12:
                        worst['n_point_violations'] += 1
            if still:
                k = max(votes.items(), key=lambda kv: kv[1])[0]
                mid = 0.5*(lo_[k] + hi_[k])
                hA = hi_.copy(); hA[k] = mid; lB = lo_.copy(); lB[k] = mid
                stack.append((lo_, hA, still)); stack.append((lB, hi_, still))
        print("orthant %d signs %s nodes %d | %s cpu %.0f" % (o, signs.tolist(), nodes, worst, time.process_time() - t0), flush=True)
finally:
    word.LINKS = FULL_LINKS
worst['cpu_s'] = time.process_time() - t0
worst.update(mode=mode, w_deg=w, b_range_deg=[blo, bhi], n_orthants=nor, pts_per_leaf=npts)
json.dump(worst, open('../runs/node_validate_%s_w%.2f_b%.2f-%.2f.json' % (mode, w, blo, bhi), 'w'), indent=1)
print(json.dumps(worst, indent=1))
