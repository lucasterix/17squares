"""Class-refinement branch and bound with untied charge LPs (numerical search phase).

A node is a list of classes {name, n, boxes:[(x0,x1,y0,y1)], tilt:[t0,t1] deg, signs:[+1,-1]}
(unit squares, side U).  The node is EXCLUDED (numerically) when the grid LP gives
max class-0 mass < n_0 - margin.  Otherwise it is split: the class with the largest spread of
fractional mass (over position or tilt) is bisected; counts are distributed over the halves.
Nodes are processed best-first by LP value.  Excluded nodes are later certified with fine
intervals; nodes whose classes are all below the resolution are reported as RESIDUAL.

State is kept in a JSON file (resumable).  Usage:
  KEEP=... python3 class_bnb.py root.json state.json [max_nodes] [res_pos] [res_deg]
"""
import sys, os, json, time, pickle, copy, math
import numpy as np
from untied_lp import untied_systems, UntiedClassLP

L = 4.675530093604551
MARGIN = 0.01


def lp_eval(S, Sm, classes, step=2.0, seed=0, warm=None):
    cls = []
    for c in classes:
        t0, t1 = c.get('tilt', [0, 45])
        n = max(2, int(round((t1 - t0) / step)) + 1)
        ths = np.radians(np.linspace(t0, t1, n))
        ivs = [dict(t=np.tan(t / 2), B=0.9998, r=(np.cos(t) + np.sin(t)) / 2) for t in ths]
        signs = c.get('signs', [1, -1])
        cls.append(dict(n=c['n'], boxes=[tuple(b) for b in c['boxes']], ivs=ivs, mirrors=tuple(s < 0 for s in signs)))
    lp = UntiedClassLP(S, Sm, L, cls, cls[0]['ivs'])
    rng = np.random.default_rng(seed)
    for ci, cl in enumerate(cls):
        for box in cl['boxes']:
            for _ in range(60):
                iv = cl['ivs'][rng.integers(len(cl['ivs']))]; th = 2 * np.arctan(iv['t'])
                mir = cl['mirrors'][rng.integers(len(cl['mirrors']))]
                r = (np.cos(th) + np.sin(th)) / 2
                x0, x1, y0, y1 = max(r, box[0]), min(L - r, box[1]), max(r, box[2]), min(L - r, box[3])
                if x0 <= x1 and y0 <= y1:
                    lp.add_row(ci, (rng.uniform(x0, x1), rng.uniform(y0, y1), (-1 if mir else 1) * th), 0.4999)
    if warm:
        for p in warm:
            x, y, t = p
            tl = abs(math.degrees(t))
            for ci, c in enumerate(classes):
                t0, t1 = c.get('tilt', [0, 45])
                sg = 1 if t >= 0 else -1
                if not (t0 - 1e-9 <= tl <= t1 + 1e-9) or sg not in c.get('signs', [1, -1]):
                    continue
                if any(b[0] <= x <= b[1] and b[2] <= y <= b[3] for b in c['boxes']):
                    lp.add_row(ci, p, 0.4999)
    M = lp.loop_fast(strides=(1,), verbose=False, cap=400)
    # fractional placements per class
    frac = [[] for _ in classes]
    mu = lp.mu
    active = []
    for i, (ci, p, b) in enumerate(lp.placements):
        if i < len(mu) and mu[i] > 1e-6:
            frac[ci].append((float(mu[i]), p))
        if i < len(lp.age) and lp.age[i] == 0:
            active.append([float(v) for v in p])
    return M, lp.G.tolist(), frac, active


def spread(c, pts):
    """largest normalized spread direction of class c's fractional placements."""
    if not pts:
        return 0.0, None
    w = np.array([m for m, p in pts]); P = np.array([p for m, p in pts])
    tot = w.sum()
    bx = c['boxes'][0]
    best = (0.0, None)
    for dim, lo, hi in ((0, bx[0], bx[1]), (1, bx[2], bx[3])):
        if hi - lo < 1e-9:
            continue
        mean = (w * P[:, dim]).sum() / tot
        sd = math.sqrt(max(0.0, (w * (P[:, dim] - mean) ** 2).sum() / tot))
        best = max(best, (sd / 1.0, ('pos', dim)))
    t0, t1 = c.get('tilt', [0, 45])
    tl = np.degrees(np.abs(P[:, 2]))
    mean = (w * tl).sum() / tot
    sd = math.sqrt(max(0.0, (w * (tl - mean) ** 2).sum() / tot))
    best = max(best, (sd / 30.0, ('tilt', None)))
    return best


def split_class(c, how, pts):
    """bisect class c (single box) along how=('pos',dim) or ('tilt',None) at the weighted median."""
    w = np.array([m for m, p in pts]) if pts else None
    if how[0] == 'pos':
        dim = how[1]; bx = list(c['boxes'][0]); lo, hi = (bx[0], bx[1]) if dim == 0 else (bx[2], bx[3])
        cut = 0.5 * (lo + hi)
        a = copy.deepcopy(c); b = copy.deepcopy(c)
        if dim == 0:
            a['boxes'] = [(bx[0], cut, bx[2], bx[3])]; b['boxes'] = [(cut, bx[1], bx[2], bx[3])]
        else:
            a['boxes'] = [(bx[0], bx[1], bx[2], cut)]; b['boxes'] = [(bx[0], bx[1], cut, bx[3])]
        a['name'] += '_lo%d' % dim; b['name'] += '_hi%d' % dim
    else:
        t0, t1 = c.get('tilt', [0, 45]); cut = 0.5 * (t0 + t1)
        a = copy.deepcopy(c); b = copy.deepcopy(c)
        a['tilt'] = [t0, cut]; b['tilt'] = [cut, t1]
        a['name'] += '_tlo'; b['name'] += '_thi'
    return a, b


def children(node, ci, how, pts):
    c = node[ci]
    a, b = split_class(c, how, pts)
    out = []
    for k in range(c['n'] + 1):
        ch = [copy.deepcopy(x) for j, x in enumerate(node) if j != ci]
        if k > 0:
            aa = copy.deepcopy(a); aa['n'] = k; ch.append(aa)
        if c['n'] - k > 0:
            bb = copy.deepcopy(b); bb['n'] = c['n'] - k; ch.append(bb)
        ch.sort(key=lambda x: -x['n'])       # class 0 = largest count
        out.append(ch)
    return out


def small(c, res_pos, res_deg):
    bx = c['boxes'][0]; t0, t1 = c.get('tilt', [0, 45])
    return (bx[1] - bx[0]) <= res_pos and (bx[3] - bx[2]) <= res_pos and (t1 - t0) <= res_deg


def main():
    root = json.load(open(sys.argv[1]))['classes']
    stf = sys.argv[2]
    max_nodes = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    res_pos = float(sys.argv[4]) if len(sys.argv) > 4 else 0.06
    res_deg = float(sys.argv[5]) if len(sys.argv) > 5 else 4.0
    keep = set(pickle.load(open(os.environ['KEEP'], 'rb'))) if os.environ.get('KEEP') else None
    S, Sm, parent = untied_systems(L, keep)
    st = json.load(open(stf)) if os.path.exists(stf) else dict(open=[dict(classes=root, depth=0, prio=0.0)], excluded=[], residual=[], evaluated=0)
    while st['open'] and st['evaluated'] < max_nodes:
        st['open'].sort(key=lambda nd: -nd['prio'])
        nd = st['open'].pop(0)
        node = nd['classes']
        t0 = time.time()
        M, G, frac, active = lp_eval(S, Sm, node, warm=nd.get('warm'))
        st['evaluated'] += 1
        need = node[0]['n']
        rec = dict(classes=node, M=M, need=need, depth=nd['depth'], secs=round(time.time() - t0))
        if M < need - MARGIN:
            st['excluded'].append(rec)
            print('EXCL d=%d M=%.4f need %d  (%ds)' % (nd['depth'], M, need, rec['secs']), flush=True)
        else:
            cand = [(spread(c, frac[i]), i) for i, c in enumerate(node) if not small(c, res_pos, res_deg)]
            cand = [x for x in cand if x[0][1] is not None]
            if not cand:
                st['residual'].append(rec)
                print('RESID d=%d M=%.4f need %d' % (nd['depth'], M, need), flush=True)
            else:
                (sp, how), ci = max(cand)
                for ch in children(node, ci, how, frac[ci]):
                    st['open'].append(dict(classes=ch, depth=nd['depth'] + 1, prio=M - need, warm=active[:3000]))
                print('SPLIT d=%d M=%.4f need %d class %s %s -> %d children (%ds)' % (nd['depth'], M, need, node[ci]['name'], how, node[ci]['n'] + 1, rec['secs']), flush=True)
        json.dump(st, open(stf, 'w'))
    print('STOP open %d excluded %d residual %d evaluated %d' % (len(st['open']), len(st['excluded']), len(st['residual']), st['evaluated']), flush=True)


if __name__ == '__main__':
    main()
