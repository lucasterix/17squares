"""Node-count estimator for the Route-C simulation (FLOAT): instead of the full DFS of bb_tree.py, run the
complete subtree of a random sample of initial nodes (b-slab x orthant) and extrapolate
    total nodes ~ sum over slabs of (#orthants) x (mean subtree size in that slab).
Each subtree has a node cap; a capped subtree is reported as such (lower bound for its size).
Usage: bb_tree_sample.py <pocket|chain> <w_rel_deg> <w_frame_deg> <b_lo_deg> <b_hi_deg> <per_slab> [subtree_cap]
Writes runs/bb_sample_<mode>_wr<w>_b<lo>-<hi>.json."""
import sys, json, math, time, itertools
import numpy as np
sys.path.insert(0, '.')
import word
from word import D2R, U
from bb_tree import branch_test, group_branches, COORDS, GROUPS, FULL_LINKS


def subtree(mode, lo, hi, brs, cap):
    stack = [(lo, hi, list(range(len(brs))), 0)]
    n = tests = leaves = maxd = 0; min_pass = math.inf; below = False
    word.LINKS = [l for l in FULL_LINKS if l[0] in GROUPS[mode]]
    try:
        while stack and n < cap:
            lo_, hi_, pend, d = stack.pop()
            n += 1; maxd = max(maxd, d)
            p0 = 0.5*(lo_ + hi_); H = 0.5*(hi_ - lo_)
            still, votes = [], {}
            for bi in pend:
                s, info = branch_test(mode, p0, H, brs[bi]); tests += 1
                if s == 'infeasible':
                    continue
                if info['v0'] < U:
                    below = True
                if s == 'pass':
                    min_pass = min(min_pass, info['tot']); continue
                still.append(bi); votes[info['split']] = votes.get(info['split'], 0) + 1
            if not still:
                leaves += 1; continue
            if below:
                break
            k = max(votes.items(), key=lambda kv: kv[1])[0]
            mid = 0.5*(lo_[k] + hi_[k])
            hA = hi_.copy(); hA[k] = mid
            lB = lo_.copy(); lB[k] = mid
            stack.append((lo_, hA, still, d + 1)); stack.append((lB, hi_, still, d + 1))
    finally:
        word.LINKS = FULL_LINKS
    return dict(nodes=n, tests=tests, leaves=leaves, max_depth=maxd, complete=(not stack) and not below,
                centre_below_U=below, min_pass_minus_U=min_pass - U)


if __name__ == "__main__":
    mode = sys.argv[1]; w_rel = float(sys.argv[2]); w_fr = float(sys.argv[3])
    blo = float(sys.argv[4]); bhi = float(sys.argv[5]); per = int(sys.argv[6])
    cap = int(sys.argv[7]) if len(sys.argv) > 7 else 3000
    rng = np.random.default_rng(7)
    t0 = time.process_time()
    names = COORDS[mode]
    wv = [w_rel*D2R if nm[0] == 'r' else w_fr*D2R for nm in names[1:]]
    nb = max(1, int(math.ceil((bhi - blo)/0.25)))
    be = np.linspace(blo*D2R, bhi*D2R, nb + 1)
    brs = group_branches(mode)
    n_orth = 2**len(wv)
    slabs = []
    for j in range(nb):
        subs = []
        for ii in range(per):
            signs = rng.integers(0, 2, size=len(wv))
            if per >= 16 and ii < 2:          # always include the all-minus and all-plus orthants
                signs = np.full(len(wv), ii)
            lo = np.array([be[j]] + [(-w if s == 0 else 0.0) for w, s in zip(wv, signs)])
            hi = np.array([be[j + 1]] + [(0.0 if s == 0 else w) for w, s in zip(wv, signs)])
            r = subtree(mode, lo, hi, brs, cap); r['signs'] = signs.tolist()
            subs.append(r)
        mean_nodes = float(np.mean([s['nodes'] for s in subs])); mean_tests = float(np.mean([s['tests'] for s in subs]))
        slabs.append(dict(b_deg=[be[j]/D2R, be[j + 1]/D2R], mean_nodes=mean_nodes, mean_tests=mean_tests,
                          max_nodes=max(s['nodes'] for s in subs), all_complete=all(s['complete'] for s in subs),
                          any_below_U=any(s['centre_below_U'] for s in subs),
                          min_pass_minus_U=min(s['min_pass_minus_U'] for s in subs), subtrees=subs))
        print("slab [%.3f, %.3f]: mean nodes %.1f (max %d) tests %.1f complete %s below %s minpass U%+.2e cpu %.0f" % (
            be[j]/D2R, be[j + 1]/D2R, mean_nodes, slabs[-1]['max_nodes'], mean_tests, slabs[-1]['all_complete'],
            slabs[-1]['any_below_U'], slabs[-1]['min_pass_minus_U'], time.process_time() - t0), flush=True)
    cpu = time.process_time() - t0
    tot_tests = sum(s['mean_tests'] for s in slabs)*n_orth
    ms = 1000*cpu/max(1, sum(sum(x['tests'] for x in s['subtrees']) for s in slabs))
    out = dict(mode=mode, w_rel_deg=w_rel, w_frame_deg=w_fr, b_range_deg=[blo, bhi], per_slab=per,
               n_orthants=n_orth, est_total_nodes=sum(s['mean_nodes'] for s in slabs)*n_orth,
               est_total_tests=tot_tests, ms_per_test=ms, est_total_float_cpu_s=tot_tests*ms/1000,
               all_complete=all(s['all_complete'] for s in slabs), any_below_U=any(s['any_below_U'] for s in slabs),
               slabs=slabs, cpu_s=cpu)
    json.dump(out, open('../runs/bb_sample_%s_wr%.3f_b%.2f-%.2f_n%d.json' % (mode, w_rel, blo, bhi, per), 'w'), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != 'slabs'}, indent=1))
