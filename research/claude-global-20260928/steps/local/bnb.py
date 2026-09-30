"""Class-refinement branch and bound with untied charge LPs (numerical search phase).

Class (exact meaning, T-units after scaling a packing at L <= T to side T):
  box [x0,x1,y0,y1] (rational strings, closed), tilt chain FULL[k0:k1] of half-angle tangent
  intervals (FULL = make_intervals(0, THI, 1/6000), 2486 intervals, endpoints k/6000 and THI),
  signs subset of {+1,-1}: orientation theta (mod 90, in (-45,45]) with tan(|theta|/2) in
  [a_k0, b_(k1-1)] and sign(theta) in signs (theta = 0 belongs to both signs).
Node claim: some packing has, for every class k, n_k squares in class k, all distinct.
A split of class C into C1, C2 (closed halves) yields children with (k, n-k) squares, k=0..n;
they cover the node (a square on the common face is assigned to C1).
Exclusion: untied weights with sum_k n_k Gamma_k > M; float decision here, exact
verification by bnb_certify.py.

Usage: KEEP=keep.pkl python3 bnb.py RUNDIR [NPAR] [max_nodes]
RUNDIR/root.json: {"classes": [...], "warm_rows": optional pickle, "res_pos": .., "res_deg": ..}
"""
import os, sys, json, time, math, pickle
from fractions import Fraction as F
import numpy as np

T = F(4675530093604551, 10**15); LF = float(T); THI = F(20711, 50000); WIDTH = F(1, 6000)
NFULL = 2486
SAFETY = 5e-4          # relative float surplus required for a float exclusion
EPS_SPLIT = 0.004      # LP lower bound >= need - EPS_SPLIT  -> not excludable, split
G = {}


def tilt_index(th):
    t = math.tan(abs(th) / 2)
    return min(int(t * 6000), NFULL - 1)


def k_to_deg(k):
    if k >= NFULL:
        return 45.0
    return math.degrees(2 * math.atan(k / 6000))


def init_worker(keep_path, rundir):
    from interval_lp import make_intervals
    from untied_lp import untied_systems, UntiedClassLP
    keep = set(pickle.load(open(keep_path, 'rb'))) if keep_path else None
    S, Sm, par = untied_systems(LF, keep)
    full = make_intervals(0, THI, WIDTH)
    assert len(full) == NFULL
    for iv in full:
        # keep the exact upper half-angle tangent under 'tb'; 'b' becomes the core half-side
        iv['tb'] = iv['b']
        iv['theta'] = 2 * math.atan(float(iv['t'])); iv['b'] = float(iv['B']) / 2; iv['rf'] = float(iv['r'])

    class Sw:
        pass
    sw = Sw(); sw.S = S; sw.Sm = Sm; sw.L = LF
    G.update(S=S, Sm=Sm, full=full, UCLP=UntiedClassLP, sw=sw, rundir=rundir)


def fbox(c):
    return tuple(float(F(v)) for v in c['box'])


def fclass(c):
    return dict(n=c['n'], boxes=[fbox(c)], ivs=G['full'][c['k0']:c['k1']], mirrors=tuple(s < 0 for s in c['signs']))


def ckey(c):
    return json.dumps([c['box'], c['k0'], c['k1'], sorted(c['signs'])])


def contains(c, fb, p, eps=1e-12):
    x, y, th = p
    if not (fb[0] - eps <= x <= fb[1] + eps and fb[2] - eps <= y <= fb[3] + eps):
        return False
    if th > 0 and 1 not in c['signs']:
        return False
    if th < 0 and -1 not in c['signs']:
        return False
    k = tilt_index(th)
    return c['k0'] <= k < c['k1']


def class_min_float(fc, W):
    sw = G['sw']; m = math.inf
    for box in fc['boxes']:
        for mirror in fc['mirrors']:
            for iv in fc['ivs']:
                for v, p in G['UCLP'].sweep(sw, iv, box, mirror, W, 1e300, 1):
                    if v < m:
                        m = v
    return m


def lib_path(lid):
    return os.path.join(G['rundir'], 'lib', '%s.npy' % lid)


def class_min_float_stride(fc, W, stride):
    sw = G['sw']; m = math.inf
    for box in fc['boxes']:
        for mirror in fc['mirrors']:
            for iv in fc['ivs'][::stride]:
                for v, p in G['UCLP'].sweep(sw, iv, box, mirror, W, 1e300, 1):
                    if v < m:
                        m = v
    return m


def _dcache(lid, w):
    """on-disk cache of float class minima per library weight vector (numerical search phase
    only; the exact certification recomputes every minimum).  Keyed by a hash of the weights."""
    import hashlib
    hw = hashlib.sha1(np.ascontiguousarray(w).tobytes()).hexdigest()[:16]
    path = os.path.join(G['rundir'], 'mincache_%s_%s.jsonl' % (lid, hw))
    d = {}
    if os.path.exists(path):
        for line in open(path):
            try:
                k, s, v = json.loads(line)
                d[(k, s)] = float(v)
            except Exception:
                pass
    return path, d


def _dput(path, d, key, stride, v):
    d[(key, stride)] = v
    with open(path, 'a') as fh:
        fh.write(json.dumps([key, stride, v]) + '\n')


def lib_eval(classes, lid, cache):
    """float check of library weights on the node's classes; cheap rejection via minima over every
    8th interval (upper bounds of the true minima), then exact-chain minima with early abort."""
    w = np.load(lib_path(lid)); S = G['S']
    W = {o: float(w[o]) for o in np.nonzero(w > 0)[0]}
    Mw = float(S.cost @ w); thr = Mw * (1 + SAFETY)
    dpath, dc = _dcache(lid, w)
    keys = [ckey(c) for c in classes]
    ub = []
    for c, key in zip(classes, keys):
        m = cache.get(key)
        if m is None:
            m = dc.get((key, 1), dc.get((key, 8)))
        if m is None:
            m = class_min_float_stride(fclass(c), W, 8)
            _dput(dpath, dc, key, 8, m)
        ub.append(m)
    tot = sum(c['n'] * m for c, m in zip(classes, ub))
    mins = {}
    if tot <= thr:
        return False, (tot - Mw) / Mw, {k: cache[k] for k in keys if k in cache}
    order = sorted(range(len(classes)), key=lambda i: -classes[i]['n'])
    for i in order:
        c = classes[i]; key = keys[i]
        m = cache.get(key)
        if m is None:
            m = dc.get((key, 1))
        if m is None:
            m = class_min_float(fclass(c), W)
            _dput(dpath, dc, key, 1, m)
        mins[key] = m
        tot += c['n'] * (m - ub[i]); ub[i] = m
        if tot <= thr:
            return False, (tot - Mw) / Mw, mins
    return tot > thr, (tot - Mw) / Mw, mins


def full_check(lp, need):
    W = {o: float(lp.w[o]) for o in range(lp.K) if lp.w[o] > 0}
    Mw = float(lp.S.cost @ lp.w)
    tot = 0.0
    for cl in lp.classes:
        m = math.inf
        for box in cl['boxes']:
            for mirror in cl['mirrors']:
                for iv in cl['ivs']:
                    for v, p in lp.sweep(iv, box, mirror, W, 1e300, 1):
                        if v < m:
                            m = v
        tot += cl['n'] * m
    return tot > Mw * (1 + SAFETY), (tot - Mw) / Mw


def run_lp(classes, warm, need_idx_order, maxit=600, t_budget=5400):
    from capped_lp import CappedLP, run_capped
    fcs = [fclass(classes[i]) for i in need_idx_order]
    lp = CappedLP(G['S'], G['Sm'], LF, fcs, fcs[0]['ivs'], cap=120.0, wmax=2.0)
    need = fcs[0]['n']
    fbs = [fbox(classes[i]) for i in need_idx_order]
    nwarm = 0
    for (p, b) in warm:
        for j, i in enumerate(need_idx_order):
            if contains(classes[i], fbs[j], p):
                lp.add_row(j, p, b); nwarm += 1
                break
    rng = np.random.default_rng(len(warm))
    for j, fc in enumerate(fcs):
        box = fc['boxes'][0]
        for _ in range(120):
            iv = fc['ivs'][rng.integers(len(fc['ivs']))]; r = iv['rf']
            mir = fc['mirrors'][rng.integers(len(fc['mirrors']))]
            x0, x1, y0, y1 = max(r, box[0]), min(LF - r, box[1]), max(r, box[2]), min(LF - r, box[3])
            if x0 <= x1 and y0 <= y1:
                lp.add_row(j, (rng.uniform(x0, x1), rng.uniform(y0, y1), (-1 if mir else 1) * iv['theta']), iv['b'])
    status, M, info = run_capped(lp, need, maxit=maxit, eps_split=EPS_SPLIT, t_budget=t_budget, verbose=False)
    st = 'excluded' if status == 'excluded' else 'split'
    return lp, M, st, info.get('surplus'), info.get('it'), nwarm


def choose_split(classes, frac, res_pos, res_deg):
    """frac[i]: list of (mu, p) for class i.  Returns (i, dim, cut) or None."""
    best = None
    for i, c in enumerate(classes):
        fb = fbox(c); wx = fb[1] - fb[0]; wy = fb[3] - fb[2]
        tdeg = k_to_deg(c['k1']) - k_to_deg(c['k0'])
        pts = frac[i]; tot = sum(m for m, p in pts)
        cand = []
        for dim, ext, scale, ok in (('x', wx, 1.0, wx > res_pos), ('y', wy, 1.0, wy > res_pos),
                                    ('t', tdeg, 30.0, tdeg > res_deg and c['k1'] - c['k0'] >= 2)):
            if not ok:
                continue
            if tot > 1e-9:
                if dim == 't':
                    vals = [math.degrees(abs(p[2])) for m, p in pts]
                else:
                    vals = [p[0] if dim == 'x' else p[1] for m, p in pts]
                mean = sum(m * v for (m, p), v in zip(pts, vals)) / tot
                sd = math.sqrt(max(0.0, sum(m * (v - mean) ** 2 for (m, p), v in zip(pts, vals)) / tot))
                sc = max(sd, 0.15 * ext) / scale
            else:
                sc = 0.25 * ext / scale
            cand.append((sc * (1 + 0.1 * c['n']), dim))
        if len(c['signs']) == 2:
            if tot > 1e-9:
                pos = sum(m for m, p in pts if p[2] > 0) / tot
                sc = 0.6 * min(pos, 1 - pos) + 0.05
            else:
                sc = 0.05
            cand.append((sc * (1 + 0.1 * c['n']), 's'))
        for sc, dim in cand:
            if best is None or sc > best[0]:
                best = (sc, i, dim)
    if best is None:
        return None
    sc, i, dim = best
    c = classes[i]; pts = frac[i]
    if dim == 's':
        return (i, 's', None)
    if dim == 't':
        k0, k1 = c['k0'], c['k1']
        lo = k0 + max(1, int(0.25 * (k1 - k0))); hi = k1 - max(1, int(0.25 * (k1 - k0)))
        cut = (k0 + k1) // 2
        tot = sum(m for m, p in pts)
        if tot > 1e-9:
            ks = sorted((tilt_index(p[2]), m) for m, p in pts); acc = 0
            for k, m in ks:
                acc += m
                if acc >= tot / 2:
                    cut = k; break
        cut = min(max(cut, lo), hi)
        return (i, 't', cut)
    B = [F(v) for v in c['box']]
    lo, hi = (B[0], B[1]) if dim == 'x' else (B[2], B[3])
    mid = (lo + hi) / 2
    tot = sum(m for m, p in pts)
    target = mid
    if tot > 1e-9:
        vals = sorted(((p[0] if dim == 'x' else p[1]), m) for m, p in pts); acc = 0
        for v, m in vals:
            acc += m
            if acc >= tot / 2:
                target = F(v); break
    a = lo + (hi - lo) * F(1, 4); b = hi - (hi - lo) * F(1, 4)
    target = min(max(target, a), b)
    cut = F(round(target * 512), 512)
    if not (lo < cut < hi):
        cut = mid
    return (i, dim, str(cut))


def split_children(classes, spl):
    i, dim, cut = spl
    c = classes[i]
    A = dict(c); B = dict(c)
    if dim == 's':
        A['signs'] = [1]; B['signs'] = [-1]
    elif dim == 't':
        A['k1'] = cut; B['k0'] = cut
    else:
        bx = list(c['box'])
        if dim == 'x':
            A['box'] = [bx[0], cut, bx[2], bx[3]]; B['box'] = [cut, bx[1], bx[2], bx[3]]
        else:
            A['box'] = [bx[0], bx[1], bx[2], cut]; B['box'] = [bx[0], bx[1], cut, bx[3]]
    A['name'] = c['name'] + '.' + dim + '0'; B['name'] = c['name'] + '.' + dim + '1'
    out = []
    for k in range(c['n'] + 1):
        ch = [dict(x) for j, x in enumerate(classes) if j != i]
        if k:
            a = dict(A); a['n'] = k; ch.append(a)
        if c['n'] - k:
            b = dict(B); b['n'] = c['n'] - k; ch.append(b)
        out.append(ch)
    return out


def evaluate(task):
    t0 = time.time()
    node = task['node']; classes = node['classes']
    res = dict(id=node['id'], mins={})
    # geometric emptiness: a class with n >= 1 and no legal placement at all
    for c in classes:
        fb = fbox(c)
        r_min = G['full'][c['k0']]['rf']
        if max(r_min, fb[0]) > min(LF - r_min, fb[1]) or max(r_min, fb[2]) > min(LF - r_min, fb[3]):
            res.update(status='empty', cls=c['name'], secs=time.time() - t0)
            return res
    from pair_overlap import float_forced_overlap
    tt = [(float(G['full'][c['k0']]['a']), float(G['full'][c['k1'] - 1]['tb'])) for c in classes]
    fbs = [fbox(c) for c in classes]
    for i in range(len(classes)):
        if classes[i]['n'] >= 2 and float_forced_overlap(fbs[i], tt[i], fbs[i], tt[i], classes[i]['signs'], classes[i]['signs']):
            res.update(status='overlap', pair=[i, i], secs=time.time() - t0)
            return res
        for j in range(i + 1, len(classes)):
            if float_forced_overlap(fbs[i], tt[i], fbs[j], tt[j], classes[i]['signs'], classes[j]['signs']):
                res.update(status='overlap', pair=[i, j], secs=time.time() - t0)
                return res
    for lid in task.get('libs', []):
        if not os.path.exists(lib_path(lid)):
            continue
        ok, sp, mins = lib_eval(classes, lid, task.get('cache', {}).get(lid, {}))
        res['mins'][lid] = mins
        if ok:
            res.update(status='excluded_lib', lib=lid, surplus=sp, secs=time.time() - t0)
            return res
    order = sorted(range(len(classes)), key=lambda i: -classes[i]['n'])
    warm = []
    wf = task.get('warm')
    if wf and os.path.exists(wf):
        warm = pickle.load(open(wf, 'rb'))
    lp, M, st, sp, it, nwarm = run_lp(classes, warm, order)
    need = classes[order[0]]['n']
    lid = node['id']
    np.save(lib_path(lid), lp.w)
    mu_all = lp.mu if hasattr(lp, 'mu') else np.zeros(len(lp.placements))
    rr = np.random.default_rng(len(lp.placements))
    rows = [(p, b) for r, (ci, p, b) in enumerate(lp.placements) if (r < len(mu_all) and mu_all[r] > 1e-9) or rr.random() < 0.25]
    rf = os.path.join(G['rundir'], 'rows', '%s.pkl' % node['id'])
    res.update(M=M, need=need, lp_iters=it, nwarm=nwarm, lib=lid)
    if st == 'excluded':
        res.update(status='excluded_lp', surplus=sp, secs=time.time() - t0)
        return res
    frac = [[] for _ in classes]
    mu = lp.mu if hasattr(lp, 'mu') else np.zeros(len(lp.placements))
    for r, (ci, p, b) in enumerate(lp.placements):
        if r < len(mu) and mu[r] > 1e-7:
            frac[order[ci]].append((float(mu[r]), p))
    spl = choose_split(classes, frac, task['res_pos'], task['res_deg'])
    if spl is None:
        res.update(status='residual', secs=time.time() - t0)
        return res
    pickle.dump(rows, open(rf, 'wb'))
    res.update(status='split', split=spl, rows=rf, secs=time.time() - t0)
    return res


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
    with ProcessPoolExecutor(max_workers=npar, initializer=init_worker, initargs=(os.environ.get('KEEP'), rundir)) as ex:
        while stack or pend:
            while stack and len(pend) < npar and done + len(pend) < max_nodes:
                nid = stack.pop()
                nd = nodes[nid]
                task = dict(node=dict(id=nid, classes=nd['classes']), libs=nd.get('libs', []), cache=nd.get('cache', {}),
                            warm=nd.get('warm'), res_pos=res_pos, res_deg=res_deg)
                pend[ex.submit(evaluate, task)] = nid
            if not pend:
                break
            fin, _ = wait(list(pend), return_when=FIRST_COMPLETED)
            for fu in fin:
                nid = pend.pop(fu)
                try:
                    r = fu.result()
                except Exception as e:
                    r = dict(id=nid, status='error', err=repr(e)[:300])
                mins = r.pop('mins', {})
                results[nid] = r; done += 1
                log('result', res=r)
                nd = nodes[nid]
                print('%s d=%d %s %s M=%s need=%s secs=%.0f open=%d done=%d t=%.0f' % (
                    nid, nd['depth'], r['status'], r.get('lib', ''), ('%.4f' % r['M']) if 'M' in r else '-',
                    r.get('need', ''), r.get('secs', 0), len(stack), done, time.time() - t_start), flush=True)
                if r['status'] == 'split':
                    kids = split_children(nd['classes'], tuple(r['split']))
                    anc = [r['lib']] + [l for l in nd.get('libs', []) if l != r['lib']][:2]
                    for j, ch in enumerate(kids):
                        cid = '%s.%d' % (nid, j)
                        keys = set(ckey(c) for c in ch)
                        cache = {l: {k: v for k, v in mins.get(l, {}).items() if k in keys} for l in anc if l in mins}
                        nodes[cid] = dict(id=cid, parent=nid, depth=nd['depth'] + 1, classes=ch, libs=anc,
                                          warm=r['rows'], cache=cache)
                        log('node', node=nodes[cid])
                        stack.append(cid)
    st = {}
    for r in results.values():
        st[r['status']] = st.get(r['status'], 0) + 1
    print('STOP', st, 'open', len([n for n in nodes if n not in results]), flush=True)


if __name__ == '__main__':
    main()
