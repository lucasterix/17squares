"""Class-refinement B&B with reduced-cost DOMAIN REDUCTION (numerical search phase).

Same node semantics and exact certification as bnb.py (tree replay + leaf certificates by
bnb_certify.py).  New: after a node LP that does not exclude, the true float class minima
Gamma_j of the LP weights w give the gap = c.w (1+safety) - sum_j n_j Gamma_j.  A square of
class k whose charge exceeds Gamma_k + gap cannot occur (the node with that square is excluded
by w).  The low-charge extent of every class (sweep_ext.extent) proposes cuts; each cut is a
normal binary split whose cut-away children (>= 1 square in the removed part) are evaluated
like any node (library check with w first, so they are normally excluded at once) and the
main child continues.  Chains of cuts are applied without new LPs.

Usage: KEEP=keep.pkl python3 bnb2.py RUNDIR [NPAR] [max_nodes]
"""
import os, sys, json, time, math, pickle
from fractions import Fraction as F
import numpy as np
import bnb
from bnb import (G, init_worker, fbox, fclass, ckey, contains, class_min_float, lib_path, lib_eval, choose_split,
                 split_children, tilt_index, k_to_deg, LF, T, NFULL)

SAFETY = bnb.SAFETY
POS_MARGIN = 0.004
MIN_CUT_POS = 0.02        # absolute
MIN_CUT_FRAC = 0.03       # of the extent
FAR = 0.25                # LP lower bound >= need + FAR: split without reduction


def reduction_cuts(classes, w, res_pos):
    """returns (gammas dict key->float, gap, list of cuts (class_name, dim, side, cut)) """
    from sweep_ext import extent
    W = {o: float(w[o]) for o in np.nonzero(w > 0)[0]}
    Mw = float(G['S'].cost @ w)
    gam = [class_min_float(fclass(c), W) for c in classes]
    tot = sum(c['n'] * g for c, g in zip(classes, gam))
    gap = Mw * (1 + SAFETY) - tot
    cuts = []
    if gap <= 0:
        return {ckey(c): g for c, g in zip(classes, gam)}, gap, cuts
    for c, g in zip(classes, gam):
        fc = fclass(c); thr = g + gap
        bb = [1e9, -1e9, 1e9, -1e9]; feas = {1: [], -1: []}
        for sg in c['signs']:
            sysx = G['Sm'] if sg < 0 else G['S']
            for k, iv in zip(range(c['k0'], c['k1']), fc['ivs']):
                r = extent(sysx, W, LF, iv, fc['boxes'][0], sg < 0, thr)
                if r is None or r[1] is None:
                    continue
                x0, x1, y0, y1 = r[1]
                bb = [min(bb[0], x0), max(bb[1], x1), min(bb[2], y0), max(bb[3], y1)]
                feas[sg].append(k)
        B = [F(v) for v in c['box']]
        fb = [float(v) for v in B]
        if not feas[1] and not feas[-1]:
            continue      # whole class infeasible: the node should be excluded by w (lib check of the child)
        # sign reduction
        for sg in list(c['signs']):
            if len(c['signs']) == 2 and not feas[sg]:
                cuts.append((c['name'], 's', 'drop%+d' % sg, None))
        # position cuts (outward margin, rational grid 1/1024)
        for dim, lo_i, hi_i, v_lo, v_hi in (('x', 0, 1, bb[0], bb[1]), ('y', 2, 3, bb[2], bb[3])):
            ext = fb[hi_i] - fb[lo_i]
            if ext <= res_pos:
                continue
            lo_new = F(math.floor((v_lo - POS_MARGIN) * 1024), 1024)
            hi_new = F(math.ceil((v_hi + POS_MARGIN) * 1024), 1024)
            if lo_new > B[lo_i] and float(lo_new - B[lo_i]) >= max(MIN_CUT_POS, MIN_CUT_FRAC * ext) and lo_new < B[hi_i]:
                cuts.append((c['name'], dim, 'lo', str(lo_new)))
            if hi_new < B[hi_i] and float(B[hi_i] - hi_new) >= max(MIN_CUT_POS, MIN_CUT_FRAC * ext) and hi_new > B[lo_i]:
                cuts.append((c['name'], dim, 'hi', str(hi_new)))
        # tilt cuts (union over signs, margin 2 intervals)
        ks = feas[1] + feas[-1]
        if ks:
            k_lo = max(c['k0'], min(ks) - 2); k_hi = min(c['k1'], max(ks) + 3)
            span = c['k1'] - c['k0']
            if k_lo - c['k0'] >= max(3, MIN_CUT_FRAC * span):
                cuts.append((c['name'], 't', 'lo', k_lo))
            if c['k1'] - k_hi >= max(3, MIN_CUT_FRAC * span):
                cuts.append((c['name'], 't', 'hi', k_hi))
    return {ckey(c): g for c, g in zip(classes, gam)}, gap, cuts


def evaluate(task):
    t0 = time.time()
    node = task['node']; classes = node['classes']
    res = dict(id=node['id'], mins={})
    for c in classes:
        fb = fbox(c)
        r_min = G['full'][c['k0']]['rf']
        if max(r_min, fb[0]) > min(LF - r_min, fb[1]) or max(r_min, fb[2]) > min(LF - r_min, fb[3]):
            res.update(status='empty', cls=c['name'], secs=time.time() - t0)
            return res
    from pair_overlap import float_forced_overlap
    tt = [(float(G['full'][c['k0']]['a']), float(G['full'][c['k1'] - 1]['b'])) for c in classes]
    fbs = [fbox(c) for c in classes]
    for i in range(len(classes)):
        if classes[i]['n'] >= 2 and float_forced_overlap(fbs[i], tt[i], fbs[i], tt[i], classes[i]['signs'], classes[i]['signs']):
            res.update(status='overlap', pair=[i, i], secs=time.time() - t0)
            return res
        for j in range(i + 1, len(classes)):
            if float_forced_overlap(fbs[i], tt[i], fbs[j], tt[j], classes[i]['signs'], classes[j]['signs']):
                res.update(status='overlap', pair=[i, j], secs=time.time() - t0)
                return res
    if os.environ.get('C3_LEAVES') == '1':
        # c3-adapter (optional): SEMI-E1 handover, then the g10 node test, before library and LP (B2 order);
        # the result carries status excluded_semi / excluded_g10, cert, binding_sha256, cert_sha256 (leaf_ext.py)
        import leaf_ext
        rec = leaf_ext.evaluate_hook(G['rundir'], node)
        if rec:
            res.update(rec, secs=time.time() - t0)
            return res
    for lid in task.get('libs', []):
        if not os.path.exists(lib_path(lid)):
            continue
        ok, sp, mins = lib_eval(classes, lid, task.get('cache', {}).get(lid, {}))
        res['mins'][lid] = mins
        if ok:
            res.update(status='excluded_lib', lib=lid, surplus=sp, secs=time.time() - t0)
            return res
    if task.get('lib_only'):
        pass
    if task.get('pre_lib'):
        # root with precomputed converged weights: reduction only (no LP)
        lid = task['pre_lib']
        w = np.load(lib_path(lid))
        gam, gap, cuts = reduction_cuts(classes, w, task['res_pos'])
        res['mins'][lid] = gam
        res.update(lib=lid, gap=gap, rows=task.get('warm'))
        if gap <= 0:
            res.update(status='excluded_lib', surplus=-gap, secs=time.time() - t0)
            return res
        if cuts:
            res.update(status='reduce', cuts=cuts, secs=time.time() - t0)
            return res
    order = sorted(range(len(classes)), key=lambda i: -classes[i]['n'])
    warm = []
    wf = task.get('warm')
    if wf and os.path.exists(wf):
        warm = pickle.load(open(wf, 'rb'))
    from capped_lp import CappedLP, run_capped
    fcs = [fclass(classes[i]) for i in order]
    lp = CappedLP(G['S'], G['Sm'], LF, fcs, fcs[0]['ivs'], cap=120.0, wmax=2.0)
    need = fcs[0]['n']
    fbo = [fbox(classes[i]) for i in order]
    nwarm = 0
    for (p, b) in warm:
        for j, i in enumerate(order):
            if contains(classes[i], fbo[j], p):
                lp.add_row(j, p, b); nwarm += 1
                break
    rng = np.random.default_rng(len(warm))
    for j, fc in enumerate(fcs):
        box = fc['boxes'][0]
        for _ in range(100):
            iv = fc['ivs'][rng.integers(len(fc['ivs']))]; r = iv['rf']
            mir = fc['mirrors'][rng.integers(len(fc['mirrors']))]
            x0, x1, y0, y1 = max(r, box[0]), min(LF - r, box[1]), max(r, box[2]), min(LF - r, box[3])
            if x0 <= x1 and y0 <= y1:
                lp.add_row(j, (rng.uniform(x0, x1), rng.uniform(y0, y1), (-1 if mir else 1) * iv['theta']), iv['b'])
    import io, contextlib
    logf = open(os.path.join(G['rundir'], 'rows', '%s.log' % node['id']), 'w')
    with contextlib.redirect_stdout(logf):
        status, M, info = run_capped(lp, need, maxit=600, eps_split=-FAR, t_budget=5400, verbose=True, every=5)
    logf.close()
    lid = node['id']
    np.save(lib_path(lid), lp.w)
    mu_all = lp.mu
    rr = np.random.default_rng(len(lp.placements))
    mthr = 1e-6 * max(1.0, float(mu_all.max()) if len(mu_all) else 1.0)
    rows = [(p, b) for r, (ci, p, b) in enumerate(lp.placements) if (r < len(mu_all) and mu_all[r] > mthr) or rr.random() < 0.25]
    rf = os.path.join(G['rundir'], 'rows', '%s.pkl' % node['id'])
    res.update(M=M, need=need, lp_iters=info.get('it'), nwarm=nwarm, lib=lid, lp_status=status)
    if status == 'excluded':
        res.update(status='excluded_lp', surplus=info.get('surplus'), secs=time.time() - t0)
        return res
    pickle.dump(rows, open(rf, 'wb'))
    res['rows'] = rf
    if status == 'not_excluded' or status == 'budget' or M < need + FAR:
        gam, gap, cuts = reduction_cuts(classes, lp.w, task['res_pos'])
        res['mins'][lid] = gam
        res['gap'] = gap
        if gap <= 0:
            res.update(status='excluded_lp', surplus=-gap, secs=time.time() - t0)
            return res
        if cuts:
            res.update(status='reduce', cuts=cuts, secs=time.time() - t0)
            return res
    frac = [[] for _ in classes]
    for r, (ci, p, b) in enumerate(lp.placements):
        if r < len(mu_all) and mu_all[r] > 1e-7:
            frac[order[ci]].append((float(mu_all[r]), p))
    spl = choose_split(classes, frac, task['res_pos'], task['res_deg'])
    if spl is None:
        # residual (all pieces below res_pos / res_deg): record the known atlas basins inside the node
        res.update(status='residual', basins=_basins_in(classes), secs=time.time() - t0)
        return res
    res.update(status='split', split=spl, secs=time.time() - t0)
    return res


def _basins_in(classes):
    """labels of atlas basins (env ATLAS, L <= 4.75) with some D4 image inside the node's classes"""
    path = os.environ.get('ATLAS')
    if not path or not os.path.exists(path):
        return None
    import basin_match as bm
    if 'atlas' not in G:
        G['atlas'] = bm.load_atlas(path)
        G['chain_ab'] = [(float(iv['a']), float(iv['b'])) for iv in G['full']]
    return bm.basins_in_node(classes, G['atlas'], G['chain_ab'], tol=1e-9)


def cut_to_split(classes, name, dim, side, val):
    """(split tuple, index of the main child) for a reduction cut on the class called name."""
    i = [c['name'] for c in classes].index(name)
    c = classes[i]
    if dim == 's':
        drop = int(side[4:])
        # split into A = [+1], B = [-1]; keep the other sign
        return (i, 's', None), (c['n'] if drop == -1 else 0), (c['name'] + '.s' + ('0' if drop == -1 else '1'))
    if dim == 't':
        k = int(val)
        if side == 'lo':
            return (i, 't', k), 0, c['name'] + '.t1'
        return (i, 't', k), c['n'], c['name'] + '.t0'
    if side == 'lo':
        return (i, dim, val), 0, c['name'] + '.' + dim + '1'
    return (i, dim, val), c['n'], c['name'] + '.' + dim + '0'


def main():
    from concurrent.futures import ProcessPoolExecutor, wait, FIRST_COMPLETED
    rundir = sys.argv[1]; npar = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    max_nodes = int(sys.argv[3]) if len(sys.argv) > 3 else 10**9
    root = json.load(open(os.path.join(rundir, 'root.json')))
    os.makedirs(os.path.join(rundir, 'lib'), exist_ok=True); os.makedirs(os.path.join(rundir, 'rows'), exist_ok=True)
    evf = os.path.join(rundir, 'events.jsonl')
    nodes = {}; results = {}
    nodes['r'] = dict(id='r', parent=None, depth=0, classes=root['classes'], libs=root.get('libs', []),
                      warm=root.get('warm_rows'), cache={})
    if os.path.exists(evf):
        for line in open(evf):
            e = json.loads(line)
            if e['kind'] == 'node':
                nodes[e['node']['id']] = e['node']
            elif e['kind'] == 'result':
                results[e['res']['id']] = e['res']
    out = open(evf, 'a')

    def log(kind, **kw):
        kw['kind'] = kind; out.write(json.dumps(kw) + '\n'); out.flush()

    stack = [nid for nid in nodes if nid not in results]
    stack.sort(key=lambda s: (nodes[s]['depth'], s))
    res_pos = root.get('res_pos', 0.06); res_deg = root.get('res_deg', 3.0)
    done = len(results); pend = {}
    t_start = time.time()

    def make_children(nid, spl, libs, mins, warm, main_idx=None):
        nd = nodes[nid]
        kids = split_children(nd['classes'], tuple(spl))
        cids = []
        for j, ch in enumerate(kids):
            cid = '%s.%d' % (nid, j)
            keys = set(ckey(c) for c in ch)
            cache = {l: {k: v for k, v in mins.get(l, {}).items() if k in keys} for l in libs if l in mins}
            nodes[cid] = dict(id=cid, parent=nid, depth=nd['depth'] + 1, classes=ch, libs=libs, warm=warm, cache=cache)
            log('node', node=nodes[cid])
            cids.append(cid)
        return cids

    with ProcessPoolExecutor(max_workers=npar, initializer=init_worker, initargs=(os.environ.get('KEEP'), rundir)) as ex:
        while stack or pend:
            while stack and len(pend) < npar and done + len(pend) < max_nodes:
                nid = stack.pop()
                nd = nodes[nid]
                task = dict(node=dict(id=nid, classes=nd['classes']), libs=nd.get('libs', []), cache=nd.get('cache', {}),
                            warm=nd.get('warm'), res_pos=res_pos, res_deg=res_deg,
                            pre_lib=root.get('pre_lib') if nid == 'r' else None)
                pend[ex.submit(evaluate, task)] = nid
            if not pend:
                break
            fin, _ = wait(list(pend), return_when=FIRST_COMPLETED)
            for fu in fin:
                nid = pend.pop(fu)
                try:
                    r = fu.result()
                except Exception as e:
                    import traceback
                    r = dict(id=nid, status='error', err=repr(e)[:300])
                mins = r.pop('mins', {})
                nd = nodes[nid]
                print('%s d=%d %s %s M=%s need=%s gap=%s secs=%.0f open=%d done=%d t=%.0f %s' % (
                    nid, nd['depth'], r['status'], r.get('lib', ''), ('%.4f' % r['M']) if 'M' in r else '-',
                    r.get('need', ''), ('%.4f' % r['gap']) if 'gap' in r else '-', r.get('secs', 0), len(stack), done + 1,
                    time.time() - t_start, (r.get('cuts') if r['status'] == 'reduce' else r.get('split', ''))), flush=True)
                if r['status'] == 'reduce':
                    # apply the chain of cuts: nid gets the first split, main children get synthetic splits
                    libs = [r['lib']] + [l for l in nd.get('libs', []) if l != r['lib']][:2]
                    cur = nid; cuts = list(r['cuts']); first = True
                    applied = 0
                    while cuts:
                        name, dim, side, val = cuts.pop(0)
                        cls_now = nodes[cur]['classes']
                        if name not in [c['name'] for c in cls_now]:
                            continue
                        spl, main_j, new_name = cut_to_split(cls_now, name, dim, side, val)
                        rr = dict(id=cur, status='split', split=list(spl), lib=r['lib'], reduce=True)
                        if first:
                            rr.update({k: v for k, v in r.items() if k in ('M', 'need', 'gap', 'lp_iters', 'secs', 'rows')})
                        results[cur] = rr; log('result', res=rr)
                        if not first:
                            done += 1
                        first = False
                        cids = make_children(cur, spl, libs, mins, r.get('rows'))
                        main = cids[main_j]
                        for j, cid in enumerate(cids):
                            if j != main_j:
                                stack.append(cid)
                        # rename bookkeeping: the kept piece carries new_name; later cuts on the same class
                        cuts = [(new_name if nm == name else nm, d2, s2, v2) for (nm, d2, s2, v2) in cuts]
                        cur = main; applied += 1
                    stack.append(cur)
                    done += 1
                    continue
                results[nid] = r; done += 1
                log('result', res=r)
                if r['status'] == 'split':
                    libs = [r['lib']] + [l for l in nd.get('libs', []) if l != r['lib']][:2]
                    for cid in make_children(nid, r['split'], libs, mins, r.get('rows')):
                        stack.append(cid)
    st = {}
    for r in results.values():
        st[r['status']] = st.get(r['status'], 0) + 1
    print('STOP', st, 'open', len([n for n in nodes if n not in results]), flush=True)


if __name__ == '__main__':
    main()
