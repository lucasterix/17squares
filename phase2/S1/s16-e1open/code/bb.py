"""PRIMARY branch and bound for the E1 open-type theorem (p2-s16-e1open), writing certificate trees.

A root is a box of tree coordinates of a model ('full' or 'chain') given by exact rationals (degrees).
certify_root: depth-first bisection; at every node, every still-pending branch (of the model's branched
parallel pairs) gets a float LP at the node centre (HiGHS) -> vertex basis -> rigorous arb node test
(rig.node_test, target T).  A branch certified at a node is certified for its whole subtree.  If some branch
fails, the node is bisected in the parameter with the largest score (loss + penalty share).
Tree format (pre-order): entry = [split param index or -1, [[branch index, [basis row names], tot_lo], ...]];
the children of a split entry follow (lower half first)."""
import sys, json, math, time
from fractions import Fraction as F
import numpy as np
import word, flp, rig

D2R = math.pi/180
U_HI = F(4675530093604551, 10**15)      # > U = 4.67553009360455095163...
MINW = F(1, 256)                        # th/p7 boxes are split first down to this width (deg)
MAINFRAC = 0.2


def support_squares(res, M, tol=1e-10):
    """squares appearing in a row with positive float dual (FLOAT heuristic; only selects a sub-model)."""
    inv = {}
    vi = word.var_index(M['squares'])
    for key, idx in vi.items():
        if key != 'L':
            inv[idx] = key[0]
    qs = set()
    for i, lam in enumerate(res['lam']):
        if lam > tol:
            for v in res['rows'][i][1]:
                if v in inv:
                    qs.add(inv[v])
    return qs


def branch_list(model):
    return word.branches(rig.model_pp(model))


def certify_root(model, lo, hi, target, max_nodes=4000, max_depth=40, first_splits=(), use_sub=True):
    M = rig.spec(model)
    params = M['params']
    K = len(params)
    brs = branch_list(model)
    nb = len(brs)
    tf = float(target)
    tree = []
    st = dict(nodes=0, leaves=0, tests=0, lps=0, reuse_ok=0, max_depth=0, min_tot=math.inf, min_lp=math.inf)
    stack = [(lo, hi, list(range(nb)), {}, 0)]
    while stack:
        lo_, hi_, pend, pbases, depth = stack.pop()
        st['nodes'] += 1
        st['max_depth'] = max(st['max_depth'], depth)
        if st['nodes'] > max_nodes:
            return 'cap', tree, st
        if depth > max_depth:
            return 'depth', tree, st
        entry = [-1, []]
        tree.append(entry)
        p0 = {k: 0.0 for k in word.PARAMS}
        for nm in params:
            p0[nm] = float((lo_[nm] + hi_[nm])/2)*D2R
        failing = []
        scores = np.zeros(K)
        done = set()
        for bi in pend:
            if bi in done:
                continue
            br = brs[bi]
            ok = False
            tried = []
            info = None
            basis = None
            used = None
            if bi in pbases:
                used, basis = pbases[bi]
                ok, info = rig.node_test(used, br, basis, lo_, hi_, target)
                st['tests'] += 1
                tried.append((tuple(used['squares']), tuple(basis)))
                if ok:
                    st['reuse_ok'] += 1
            if not ok:
                res = flp.lp_at(br, p0, links=M['links'], squares=M['squares'], merge=M['merge'])
                st['lps'] += 1
                if res['value'] is None:
                    st['error'] = 'LP not optimal at %s branch %d: %s' % (p0, bi, res['status'])
                    return 'lperror', tree, st
                st['min_lp'] = min(st['min_lp'], res['value'])
                if res['value'] < tf:
                    st['below'] = dict(p0_deg={k: p0[k]/D2R for k in params}, branch=bi, value=res['value'])
                    return 'below', tree, st
                cands = []
                if use_sub:
                    qs = support_squares(res, M)
                    if len(qs) < len(M['squares']):
                        sub = rig.submodel(M, qs)
                        rs = flp.lp_at(br, p0, links=sub['links'], squares=sub['squares'], merge=sub['merge'])
                        st['lps'] += 1
                        if rs['value'] is not None and rs['value'] > res['value'] - 1e-9:
                            rows = flp.pick_basis(rs['A'], rs['r'], rs)
                            if rows is not None:
                                cands.append((sub, [rs['names'][i] for i in rows]))
                rows = flp.pick_basis(res['A'], res['r'], res)
                if rows is not None:
                    cands.append((M, [res['names'][i] for i in rows]))
                for used2, basis2 in cands:
                    key = (tuple(used2['squares']), tuple(basis2))
                    if key in tried:
                        continue
                    tried.append(key)
                    ok, info2 = rig.node_test(used2, br, basis2, lo_, hi_, target)
                    st['tests'] += 1
                    if info is None or ok or info2.get('tot_lo', -1e9) > info.get('tot_lo', -1e9):
                        info, used, basis = info2, used2, basis2
                    if ok:
                        break
                if basis is None:
                    st['error'] = 'no basis'
                    return 'nobasis', tree, st
            if ok:
                sq = None if len(used['squares']) == len(M['squares']) else list(used['squares'])
                entry[1].append([bi, list(basis), round(info['tot_lo'], 12), sq])
                st['min_tot'] = min(st['min_tot'], info['tot_lo'])
                if sq is not None:
                    st['sub_ok'] = st.get('sub_ok', 0) + 1
                    # siblings: branches agreeing with bi on every branched pair present in the sub-model give the
                    # same rows -> same certificate (listed explicitly; the checker re-verifies each)
                    kept = [j for j in rig.model_pp(used)]
                    for bj in pend:
                        if bj != bi and bj not in done and all(brs[bj][j] == br[j] for j in kept):
                            done.add(bj)
                            entry[1].append([bj, list(basis), round(info['tot_lo'], 12), sq])
            else:
                failing.append((bi, (used, list(basis))))
                if info is not None and 'score' in info:
                    scores += np.array(info['score'])
        failing = [(b, x) for b, x in failing if b not in done]
        if failing:
            forced = [k for k in first_splits if lo_[k] < 0 < hi_[k]]
            main = [params.index(nm) for nm in ('th', 'p7') if nm in params and hi_[nm] - lo_[nm] > MINW]
            if forced:
                k = params.index(forced[0])
            elif main and max(scores[i] for i in main) >= MAINFRAC*scores.max():
                k = max(main, key=lambda i: scores[i])
            elif scores.max() <= 0:
                k = int(np.argmax([float(hi_[nm] - lo_[nm]) for nm in params]))
            else:
                k = int(np.argmax(scores))
            entry[0] = k
            nm = params[k]
            mid = (lo_[nm] + hi_[nm])/2
            lo2 = dict(lo_); lo2[nm] = mid
            hi1 = dict(hi_); hi1[nm] = mid
            fb = [b for b, _ in failing]
            pb = {b: bs for b, bs in failing}
            stack.append((lo2, hi_, fb, pb, depth + 1))
            stack.append((lo_, hi1, fb, pb, depth + 1))
        else:
            st['leaves'] += 1
    return 'ok', tree, st


def box(model, th, p7, w, orth=None):
    """root box: th, p7 = (lo, hi) degrees (Fractions); deviations [-w, w] or orthant halves (orth: name -> +1/-1)."""
    lo, hi = {}, {}
    for k in rig.MODELS[model]['params']:
        if k == 'th':
            lo[k], hi[k] = th
        elif k == 'p7':
            lo[k], hi[k] = p7
        else:
            s = (orth or {}).get(k, 0)
            lo[k], hi[k] = (-w, w) if s == 0 else ((F(0), w) if s > 0 else (-w, F(0)))
    return lo, hi
