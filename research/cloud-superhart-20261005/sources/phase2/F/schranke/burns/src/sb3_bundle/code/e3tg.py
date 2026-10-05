"""e3-burns-rim: tied g10 leaf with ANGLE pieces inside the leaf (producer side).

tg10.produce closes every survivor (untied node, one class per kept square) by one g10 chain or, failing that, by a
bisection tree of pieces.  d1's piece_tree bisects only x/y of the widest box.  Here piece_tree2 also bisects the
angle chain of an untied class (dim 't', integer cut k0 < cut < k1), choosing the dimension with the largest width
relative to (PW, AW) = (position scale, angle scale in degrees); a per-survivor piece budget caps the cost.
The checker side is code/check_tg10.py v1.1 (accepts 't' piece splits; every piece: g10_contain_exact + check_chain).
Floats only CHOOSE cuts; cuts are exact (rational positions on a 2^-12 grid, integer chain indices)."""
import os, json, math
from fractions import Fraction as F
import tg10

PW = float(os.environ.get('E3_PW', '0.1'))
AW = float(os.environ.get('E3_AW', '1.0'))
MAXP = int(os.environ.get('E3_MAXPIECES', '64'))
THI = F(20711, 50000); NFULL = 2486


def kdeg(k):
    t = THI if k >= NFULL else F(k, 6000)
    return math.degrees(2 * math.atan(float(t)))


def awidth(c):
    k0, k1 = int(c['k0']), int(c['k1'])
    if k0 == 0 and len(set(int(v) for v in c['signs'])) == 2:
        return 2 * kdeg(k1)
    return kdeg(k1) - kdeg(k0)


def choose(un):
    best = None
    for j, c in enumerate(un):
        x0, x1, y0, y1 = (F(v) for v in c['box'])
        cands = [((float(x1 - x0)) / PW, 'x'), ((float(y1 - y0)) / PW, 'y')]
        if int(c['k1']) - int(c['k0']) >= 2:
            cands.append((awidth(c) / AW, 't'))
        for sc, dim in cands:
            if best is None or sc > best[0]:
                best = (sc, j, dim)
    sc, j, dim = best
    c = un[j]
    if dim == 't':
        return j, 't', (int(c['k0']) + int(c['k1'])) // 2
    x0, x1, y0, y1 = (F(v) for v in c['box'])
    lo, hi = (x0, x1) if dim == 'x' else (y0, y1)
    cut = F(round(float((lo + hi) / 2) * 4096), 4096)
    if not lo < cut < hi:
        cut = (lo + hi) / 2
    return j, dim, cut


def split2(un, j, dim, cut):
    a = [dict(c, box=list(c['box'])) for c in un]; b = [dict(c, box=list(c['box'])) for c in un]
    if dim == 't':
        a[j]['k1'] = int(cut); b[j]['k0'] = int(cut)
    else:
        q = 0 if dim == 'x' else 2
        a[j]['box'][q + 1] = str(cut); b[j]['box'][q] = str(cut)
    return a, b


STATS = dict(chains=0, pieces_fail=0)


def piece_tree2(un, outdir, tag, depth, rounds, max_nodes, store, log=None, _budget=None):
    if _budget is None:
        _budget = [MAXP]
    r = None
    for ref in tg10.STRATEGIES:
        try:
            r = tg10.g10_node(un, outdir, tag, rounds, max_nodes, ref=ref)
        except RuntimeError as e:
            r = dict(ok=False, error=repr(e)[:120])
        STATS['chains'] += 1
        if r.get('ok'):
            return store(r)
    _budget[0] -= 1
    if depth <= 0 or _budget[0] <= 0:
        STATS['pieces_fail'] += 1
        if log:
            log(json.dumps(dict(piece_fail=tag, bound=r.get('last_bound'), depth=depth, budget=_budget[0])))
        return None
    j, dim, cut = choose(un)
    a, b = split2(un, j, dim, cut)
    ta = piece_tree2(a, outdir, tag + 'a', depth - 1, rounds, max_nodes, store, log, _budget)
    if ta is None:
        return None
    tb = piece_tree2(b, outdir, tag + 'b', depth - 1, rounds, max_nodes, store, log, _budget)
    if tb is None:
        return None
    return dict(split=[j, dim, (int(cut) if dim == 't' else str(cut))], kids=[ta, tb])


def install():
    tg10.piece_tree = piece_tree2


# ------------------------------------------------------------------------------------ member-guided pieces (trims)
MEMBER = None            # list of (x, y, theta_deg) at side T, actual frame (a near-packing inside the tied node)
GW_POS = float(os.environ.get('E3_GW_POS', '0.05'))
GW_DEG = float(os.environ.get('E3_GW_DEG', '0.5'))
FAR_DEPTH = int(os.environ.get('E3_FAR_DEPTH', '2'))


def _kidx(deg, mode):
    t = math.tan(math.radians(abs(deg)) / 2) * 6000
    return int(math.floor(t)) if mode == 'down' else int(math.ceil(t))


def member_map(un):
    """class index -> member square (x, y, th) whose centre lies in the class box (closest centre), or None"""
    out = {}
    used = set()
    for j, c in enumerate(un):
        x0, x1, y0, y1 = (float(F(v)) for v in c['box'])
        best = None
        for s, (x, y, th) in enumerate(MEMBER):
            if s in used or not (x0 - 1e-9 <= x <= x1 + 1e-9 and y0 - 1e-9 <= y <= y1 + 1e-9):
                continue
            d = (x - (x0 + x1) / 2) ** 2 + (y - (y0 + y1) / 2) ** 2
            if best is None or d < best[0]:
                best = (d, s)
        if best is not None:
            out[j] = MEMBER[best[1]]; used.add(best[1])
    return out


def trims(un):
    """list of (score, j, dim, cut, side_of_member) trims that bring every class to the member window"""
    mm = member_map(un)
    if len(mm) < len(un):
        return None
    res = []
    for j, c in enumerate(un):
        x, y, th = mm[j]
        x0, x1, y0, y1 = (F(v) for v in c['box'])
        for dim, v, lo, hi in (('x', x, x0, x1), ('y', y, y0, y1)):
            for side, tgt in (('lo', v + GW_POS), ('hi', v - GW_POS)):
                cut = F(round(tgt * 4096), 4096)
                if lo < cut < hi and ((side == 'lo' and float(hi) - tgt > 0.2 * GW_POS) or (side == 'hi' and tgt - float(lo) > 0.2 * GW_POS)):
                    res.append((float(hi - lo) / GW_POS, j, dim, cut, side))
        k0, k1 = int(c['k0']), int(c['k1'])
        a = abs(th)
        if k0 == 0 and len(set(int(s) for s in c['signs'])) == 2:
            continue              # axis-near squares: symmetric windows, never trimmed (sign handling)
        for side, tgt in (('lo', a + GW_DEG), ('hi', a - GW_DEG)):
            kc = _kidx(tgt, 'up' if side == 'lo' else 'down')
            if k0 < kc < k1:
                res.append(((kdeg(k1) - kdeg(k0)) / GW_DEG, j, 't', kc, side))
    res.sort(key=lambda r: -r[0])
    return res


def piece_tree_guided(un, outdir, tag, depth, rounds, max_nodes, store, log=None, _budget=None):
    if _budget is None:
        _budget = [MAXP]
    r = None
    for ref in tg10.STRATEGIES:
        try:
            r = tg10.g10_node(un, outdir, tag, rounds, max_nodes, ref=ref)
        except RuntimeError as e:
            r = dict(ok=False, error=repr(e)[:120])
        STATS['chains'] += 1
        if r.get('ok'):
            return store(r)
    _budget[0] -= 1
    if depth <= 0 or _budget[0] <= 0:
        STATS['pieces_fail'] += 1
        if log:
            log(json.dumps(dict(piece_fail=tag, bound=r.get('last_bound'), depth=depth, budget=_budget[0])))
        return None
    tr = trims(un) if MEMBER is not None else None
    if not tr:
        # no member inside (or already at the member window): plain bisection with the remaining depth
        return piece_tree2_inner(un, outdir, tag, min(depth, FAR_DEPTH), rounds, max_nodes, store, log, _budget)
    _, j, dim, cut, side = tr[0]
    a, b = split2(un, j, dim, cut)
    near, far = (a, b) if side == 'lo' else (b, a)
    tn = piece_tree_guided(near, outdir, tag + 'n', depth - 1, rounds, max_nodes, store, log, _budget)
    if tn is None:
        return None
    tf = piece_tree2_inner(far, outdir, tag + 'f', FAR_DEPTH, rounds, max_nodes, store, log, _budget)
    if tf is None:
        return None
    kids = [tn, tf] if side == 'lo' else [tf, tn]
    return dict(split=[j, dim, (int(cut) if dim == 't' else str(cut))], kids=kids)


def piece_tree2_inner(un, outdir, tag, depth, rounds, max_nodes, store, log, budget):
    return piece_tree2(un, outdir, tag, depth, rounds, max_nodes, store, log, budget)


def install_guided(member):
    global MEMBER
    MEMBER = member
    tg10.piece_tree = piece_tree_guided


# ------------------------------------------------------------- per-survivor member-guided pieces (signed optimiser)
_MEMO = {}
AUTO_SECS = float(os.environ.get('E3_AUTO_SECS', '8'))


def find_member(un):
    """FLOAT: a near-packing inside the untied node un (actual frame, signed classes): nearpack on the node with
    x-reflected boxes for sign -1 classes (image Fx) and identity otherwise; accepted only if the optimiser kept the
    intended images.  Returns [(x, y, theta_deg)] at side T (centres * T/L) or None."""
    import sys as _s, time as _t
    import numpy as np
    _s.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'vendor', 'np'))
    import nearpack as npk
    key = json.dumps(un, sort_keys=True)
    if key in _MEMO:
        return _MEMO[key]
    T = F(4675530093604551, 10 ** 15)
    tc = []; im0 = []
    for c in un:
        x0, x1, y0, y1 = (F(v) for v in c['box'])
        if sorted(int(s) for s in c['signs']) == [-1]:
            tc.append(dict(c, box=[str(T - x1), str(T - x0), str(y0), str(y1)])); im0.append(4)
        else:
            tc.append(dict(c)); im0.append(0)
    nd = npk.Node(tc, 'member') if sum(int(c['n']) for c in tc) == 17 else None
    if nd is None:
        _MEMO[key] = None; return None
    rng = np.random.default_rng(len(key))
    best = None; t0 = _t.time()
    while _t.time() - t0 < AUTO_SECS:
        z, _ = npk.random_start(nd, rng); imgs = np.array(im0, dtype=np.int64)
        Lr, zr, ir, ns = npk.descend3(z, imgs, nd, rng, L0=4.9, mbh=3, step_min=1e-4, deadline=_t.time() + AUTO_SECS / 2)
        if Lr is not None and list(ir) == im0 and (best is None or Lr < best[0]):
            best = (Lr, zr, ir)
    if best is None:
        _MEMO[key] = None; return None
    L, z, im = best
    conf = npk.actual_config(nd, z, im, L)
    sc = npk.T / L
    mem = [(c['x'] * sc, c['y'] * sc, c['theta_deg']) for c in conf]
    STATS['members'] = STATS.get('members', 0) + 1
    _MEMO[key] = mem
    return mem


def piece_tree_auto(un, outdir, tag, depth, rounds, max_nodes, store, log=None, _budget=None, _member=None):
    global MEMBER
    if _budget is None:
        _budget = [MAXP]
    r = None
    for ref in tg10.STRATEGIES:
        try:
            r = tg10.g10_node(un, outdir, tag, rounds, max_nodes, ref=ref)
        except RuntimeError as e:
            r = dict(ok=False, error=repr(e)[:120])
        STATS['chains'] += 1
        if r.get('ok'):
            return store(r)
    _budget[0] -= 1
    if depth <= 0 or _budget[0] <= 0:
        STATS['pieces_fail'] += 1
        if log:
            log(json.dumps(dict(piece_fail=tag, bound=r.get('last_bound'), depth=depth, budget=_budget[0])))
        return None
    mem = _member
    if mem is not None:
        MEMBER = mem
        if len(member_map(un)) < len(un):
            mem = None
    if mem is None and 'inadmissible' not in str(r.get('error')) and 'angle range' not in str(r.get('error')):
        mem = find_member(un)
    tr = None
    if mem is not None:
        MEMBER = mem
        tr = trims(un)
    if not tr:
        j, dim, cut = choose(un)
        a, b = split2(un, j, dim, cut)
        ta = piece_tree_auto(a, outdir, tag + 'a', depth - 1, rounds, max_nodes, store, log, _budget, mem)
        if ta is None:
            return None
        tb = piece_tree_auto(b, outdir, tag + 'b', depth - 1, rounds, max_nodes, store, log, _budget, mem)
        if tb is None:
            return None
        return dict(split=[j, dim, (int(cut) if dim == 't' else str(cut))], kids=[ta, tb])
    _, j, dim, cut, side = tr[0]
    a, b = split2(un, j, dim, cut)
    near, far = (a, b) if side == 'lo' else (b, a)
    tn = piece_tree_auto(near, outdir, tag + 'n', depth - 1, rounds, max_nodes, store, log, _budget, mem)
    if tn is None:
        return None
    tf = piece_tree_auto(far, outdir, tag + 'f', depth - 1, rounds, max_nodes, store, log, _budget, None)
    if tf is None:
        return None
    kids = [tn, tf] if side == 'lo' else [tf, tn]
    return dict(split=[j, dim, (int(cut) if dim == 't' else str(cut))], kids=kids)


def install_auto():
    tg10.piece_tree = piece_tree_auto
