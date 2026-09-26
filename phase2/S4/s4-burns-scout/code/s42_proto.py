"""S4.2 cost prototype (FLOAT).  Samples the candidate window T_B(W) (block angle b in I_b, all 11 deviations
in a uniform box of half-width w) and records
  - G = min over branches (full enumeration of the 128 branches) and the minimising branch,
  - the optimal basis (set of active constraints with positive dual) of the minimising branch,
  - for every branch, whether its LP value is within `slack` of U (branches that need real certificates).
Output: runs/s42_proto_<w>.json: min sampled G, number of distinct optimal bases, branch statistics,
timing per LP (for the cost estimate of an interval parametric-LP branch and bound)."""
import sys, json, math, time
import numpy as np
sys.path.insert(0, '.')
from word import *
import word
CHAIN = ['L1', 'L2', 'L3', 'L4', 'L5']
POCKET = ['L1', 'L6', 'L7', 'L8', 'L9', 'L10', 'L11']


def sub_G(ang, keep):
    saved = word.LINKS
    word.LINKS = [l for l in saved if l[0] in keep]
    try:
        act = [l[0] for l in word.LINKS if l[3] == 'pp']
        best = math.inf
        for br in word.branches(act):
            best = min(best, word.word_lp(ang, br))
    finally:
        word.LINKS = saved
    return best

w_deg = float(sys.argv[1]) if len(sys.argv) > 1 else 0.2
nsamp = int(sys.argv[2]) if len(sys.argv) > 2 else 300
blo, bhi = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else (48.0, 54.0)
rng = np.random.default_rng(11)
DIRS = BLOCK + FRAME
t0 = time.process_time(); nlp = 0
bases = {}
branch_need = {}
Gmin = (math.inf, None)
near = 0
split_gap = []; Gsplit_min = math.inf
for k in range(nsamp):
    b = rng.uniform(blo, bhi)*D2R
    dev = {q: rng.uniform(-w_deg, w_deg)*D2R for q in DIRS}
    ang = burns_angles(b, dev)
    vals = []
    for br in branches():
        v, res = word_lp(ang, br, want_x=True); nlp += 1
        vals.append((v, br, res))
        if v < U + 0.002:
            key = tuple(sorted(br.items()))
            branch_need[key] = branch_need.get(key, 0) + 1
    vals.sort(key=lambda t: t[0])
    v, br, res = vals[0]
    gsplit = max(sub_G(ang, CHAIN), sub_G(ang, POCKET))
    split_gap.append(v - gsplit)
    if gsplit < Gsplit_min: Gsplit_min = gsplit
    if v < Gmin[0]:
        Gmin = (v, dict(b_deg=b/D2R, dev_deg={q: dev[q]/D2R for q in DIRS}, branch=br))
    if v < U + 0.0005: near += 1
    A, bb, tags = build(ang, br)
    duals = -res.ineqlin.marginals
    key = tuple(sorted(str(tags[i]) for i in range(len(tags)) if duals[i] > 1e-9))
    bases[key] = bases.get(key, 0) + 1
cpu = time.process_time() - t0
out = dict(w_deg=w_deg, nsamp=nsamp, b_range_deg=[blo, bhi], G_min_sampled=Gmin[0], argmin=Gmin[1],
           G_min_minus_U=Gmin[0] - U, n_distinct_bases=len(bases),
           basis_counts=sorted(bases.values(), reverse=True)[:20], n_branches_within_0p002_of_U=len(branch_need),
           samples_within_5em4_of_U=near, Gsplit_min=Gsplit_min, Gsplit_min_minus_U=Gsplit_min - U,
           max_gap_full_minus_split=max(split_gap), mean_gap_full_minus_split=float(np.mean(split_gap)), n_lp=nlp, cpu_s=cpu, ms_per_lp=1000*cpu/nlp)
json.dump(out, open('../runs/s42_proto_w%.3f.json' % w_deg, 'w'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k not in ('argmin',)}, indent=1))
