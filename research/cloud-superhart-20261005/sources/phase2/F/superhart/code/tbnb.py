"""TIED class-refinement branch and bound (numerical search phase).

Semantics (T-units, packing at L <= T scaled to side T, see verify_classprofile.py):
a tied class is a canonical piece (closed centre box, half-angle chain FULL[k0:k1] with
theta in [0, 45 deg]); a square belongs to the class if some D4 image of it lies in the piece.
The tied charge is D4-invariant, so the piece minimum bounds the charge of each such square.
Node claim: some packing has n_k distinct squares in class k for every k.

Root: RUNDIR/root.json {"classes": [...]} or {"cases": [[classes], ...], "case_rule": {...}}:
the cases are children of the root, justified by the recorded rule (checked exactly by
tbnb_certify.py).  Splits of a class: x / y (closed halves of the box) and t (chain), children
(k, n-k) for k = 0..n (bnb.split_children); every square of the parent class has an image in
one of the halves, so the children cover the node.

Node evaluation: empty piece -> leaf; library weights (ancestors) -> 'excluded_lib';
capped tied LP (tied_lp.TiedCappedLP, run_capped) -> 'excluded_lp' | split | residual.
Optional column generation with targeted point sites (tbnb_cg.py, CG_ROUNDS > 0; default 0 = off): nodes whose LP
ends not excluded with 0 <= M - need <= CG_GAP get up to CG_ROUNDS rounds of extra point orbits; an exclusion is
recorded as 'excluded_lp' with 'cg' = number of extra orbits, weights lib/<id>.npy (extended), orbits lib/<id>.cg.json.
Float decisions only; exact certificates per leaf by tbnb_certify.py.
Usage: python3 tbnb.py RUNDIR [NPAR] [max_nodes]
"""
from tbnb_names import fname
import os, sys, json, time, math, pickle
from fractions import Fraction as F
import numpy as np
from bnb import choose_split, split_children, tilt_index, T, LF, THI, WIDTH, NFULL

SAFETY = 5e-4
FAR = 0.25
G = {}


def init_worker(rundir):
    from kopt import scaled_system
    from interval_lp import make_intervals
    osys, orbs = scaled_system(LF)
    full = make_intervals(0, THI, WIDTH)
    assert len(full) == NFULL
    for iv in full:
        # 'b' is reused below as the core half-side (what the LP and the sweep expect); keep the exact
        # upper half-angle tangent of the chain interval under 'tb' (fclass and _b_of need the chain bound)
        iv['tb'] = iv['b']
        iv['theta'] = 2 * math.atan(float(iv['t'])); iv['b'] = float(iv['B']) / 2; iv['rf'] = float(iv['r'])

    class SW:
        pass
    sw = SW(); sw.S = osys; sw.L = LF
    G.update(S=osys, full=full, sw=sw, rundir=rundir)


def fbox(c):
    return tuple(float(F(v)) for v in c['box'])


def fclass(c, width=None):
    """float class for the LP; width None = the fine chain FULL[k0:k1], otherwise the chain
    make_intervals(a_k0, b_(k1-1), width) (the leaf certificate uses the same call)."""
    if width is None or F(width) == WIDTH:
        return dict(n=c['n'], box=fbox(c), intervals=[dict(iv) for iv in G['full'][c['k0']:c['k1']]])
    from interval_lp import make_intervals
    ivs = make_intervals(G['full'][c['k0']]['a'], G['full'][c['k1'] - 1]['tb'], F(width))
    for iv in ivs:
        iv['tb'] = iv['b']
        iv['theta'] = 2 * math.atan(float(iv['t'])); iv['b'] = float(iv['B']) / 2; iv['rf'] = float(iv['r'])
    return dict(n=c['n'], box=fbox(c), intervals=ivs)


def _b_of(fc, th):
    """core half-side of the class chain interval containing |theta| (for warm rows)"""
    t = math.tan(abs(th) / 2)
    for iv in fc['intervals']:
        if float(iv['a']) - 1e-12 <= t <= float(iv['tb']) + 1e-12:
            return iv['b'], iv['theta']
    return None, None


def ckey(c):
    return json.dumps([[str(F(v)) for v in c['box']], c['k0'], c['k1']])


def contains(c, fb, p, eps=1e-12):
    x, y, th = p
    if not (fb[0] - eps <= x <= fb[1] + eps and fb[2] - eps <= y <= fb[3] + eps):
        return False
    return c['k0'] <= tilt_index(th) < c['k1']


def class_min_tied(fc, W, stride=1, sw=None):
    from interval_class_lp import IntervalClassLP
    sw = G['sw'] if sw is None else sw          # sw: orbit system of the weights (extended for CG libraries)
    m = math.inf
    for iv in fc['intervals'][::stride]:
        for v, p in IntervalClassLP.sweep_iv(sw, iv, fc['box'], W, 1e300, 1):
            if v < m:
                m = v
    return m


def class_mins_tied_grouped(fcs, W, stride, sw=None):
    """[class_min_tied(fc, W, stride) for fc in fcs], evaluated interval-major so that the boxes of one angle
    are built once for all classes (fa-perf C); the minima are identical (min over the same sweep outputs)."""
    from interval_class_lp import IntervalClassLP
    sw = G['sw'] if sw is None else sw
    ivss = [fc['intervals'][::stride] for fc in fcs]
    jobs = {}
    for si, ivs in enumerate(ivss):
        for j, iv in enumerate(ivs):
            jobs.setdefault((iv['theta'], iv['b']), []).append((si, j))
    ms = [math.inf] * len(fcs)
    for lst in jobs.values():
        for si, j in lst:
            for v, p in IntervalClassLP.sweep_iv(sw, ivss[si][j], fcs[si]['box'], W, 1e300, 1):
                if v < ms[si]:
                    ms[si] = v
    return ms


def lib_path(lid):
    return os.path.join(G['rundir'], 'lib', '%s.npy' % fname(lid))


def _dcache(lid, w, salt=b''):
    import hashlib
    # salt: binding hash of the extra orbits of a CG library (empty for the base system: unchanged cache names)
    hw = hashlib.sha1(np.ascontiguousarray(w).tobytes() + salt).hexdigest()[:16]
    path = os.path.join(G['rundir'], 'mincache_%s_%s.jsonl' % (fname(lid), hw))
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


def lib_eval(classes, lid, safety=None, info=None):
    """float check of library weights on the node's classes (stride-8 pre-check, then full minima
    with early abort; minima cached on disk per weight vector).
    A CG library (more weights than base orbits) is evaluated with its own extended orbit system (extra point
    orbits from lib/<id>.cg.json, exactly validated, tbnb_cg.lib_system); without a valid cg file it is skipped
    (returns (False, None)).  info (dict, optional) receives 'cg' = number of extra orbits."""
    w = np.load(lib_path(lid)); S = G['S']; sw = G['sw']; salt = b''
    if len(w) != len(S.orbits):
        import tbnb_cg
        ext = tbnb_cg.lib_system(G, lib_path(lid), w)
        if ext is None:
            return False, None
        S, sw, salt = ext
        if info is not None:
            info['cg'] = len(w) - len(G['S'].orbits)
    W = {o: float(w[o]) for o in np.nonzero(w > 0)[0]}
    Mw = float(S.cost @ w); thr = Mw * (1 + (SAFETY if safety is None else safety))
    dpath, dc = _dcache(lid, w, salt)
    keys = [ckey(c) for c in classes]
    ub = []
    pre = {}
    if os.environ.get('FAST_SEP', '1') == '1':
        miss = {}
        for c, key in zip(classes, keys):
            if dc.get((key, 1), dc.get((key, 8))) is None and key not in miss:
                miss[key] = c
        if miss:
            pre = dict(zip(miss, class_mins_tied_grouped([fclass(c) for c in miss.values()], W, 8, sw)))
    for c, key in zip(classes, keys):
        m = dc.get((key, 1), dc.get((key, 8)))
        if m is None:
            m = pre[key] if key in pre else class_min_tied(fclass(c), W, 8, sw)
            _dput(dpath, dc, key, 8, m)
        ub.append(m)
    tot = sum(c['n'] * m for c, m in zip(classes, ub))
    if tot <= thr:
        return False, (tot - Mw) / Mw
    for i in sorted(range(len(classes)), key=lambda i: -classes[i]['n']):
        m = dc.get((keys[i], 1))
        if m is None:
            m = class_min_tied(fclass(classes[i]), W, 1, sw)
            _dput(dpath, dc, keys[i], 1, m)
        tot += classes[i]['n'] * (m - ub[i]); ub[i] = m
        if tot <= thr:
            return False, (tot - Mw) / Mw
    return tot > thr, (tot - Mw) / Mw


RSPLIT = [F(3, 2), F(2)]      # annulus radii tried in this order


def is_sym_square(c):
    """box [a, T-a] x [a, T-a] (D4-invariant square piece)"""
    x0, x1, y0, y1 = (F(v) for v in c['box'])
    return x0 == y0 and x1 == y1 and x0 + x1 == T and x0 < x1


def annulus_split(classes):
    """(i, 'a', R) for the symmetric-square class with the largest count >= 2 that R splits."""
    best = None
    for i, c in enumerate(classes):
        if c['n'] >= 2 and is_sym_square(c):
            a0 = F(c['box'][0])
            for R in RSPLIT:
                if a0 < R < T / 2 - F(1, 10):
                    if best is None or c['n'] > classes[best[0]]['n']:
                        best = (i, 'a', str(R))
                    break
    return best


def quadrant_split(classes):
    """(i, 'q', None) for a D4-symmetric square piece [a, T-a]^2 that the annulus rule will not split
    any more (n = 1, or no radius of RSPLIT applies, or ANNULUS=0).  Every square with an image in the
    piece has a rotation image (same theta) in the closed quadrant [a, T/2]^2, so the piece is replaced
    by the quadrant (one child, same LP value; tbnb_certify checks the operation exactly).  Without this,
    x/y splits of the symmetric piece produce children that each contain all packings of the node
    (mirror-image subtrees computed twice)."""
    ann = os.environ.get('ANNULUS', '1') == '1'
    for i, c in enumerate(classes):
        if c['n'] >= 1 and is_sym_square(c):
            a0 = F(c['box'][0])
            if not ann or c['n'] < 2 or not any(a0 < R < T / 2 - F(1, 10) for R in RSPLIT):
                return (i, 'q', None)
    return None


def rot_points(p):
    """the 4 rotation images (same theta) of a placement p = (x, y, theta) about the centre"""
    x, y, th = p
    return [(x, y, th), (LF - y, x, th), (LF - x, LF - y, th), (y, LF - x, th)]


def feas_on():
    return os.environ.get('FEAS_BOX', '1') == '1'


def legal_range(c, dim):
    """legal centre range of class c along x or y: the nominal box cut with [r0, T - r0], r0 = centre
    envelope radius of the lowest chain interval (the bound of the 'empty' test).  Frame and corner
    pieces have nominal extent [0, 4/5], but centres lie at >= r0 >= 1/2.  Only used to CHOOSE a cut;
    the children are built from the nominal box, so they always cover the node."""
    x0, x1, y0, y1 = (float(F(v)) for v in c['box'])
    lo, hi = (x0, x1) if dim == 'x' else (y0, y1)
    if not feas_on():
        return lo, hi
    r0 = G['full'][c['k0']]['rf']
    return max(lo, r0), min(hi, LF - r0)


def rational_cut(c, dim, target, grid):
    """rational cut on the grid 1/grid strictly inside the NOMINAL box (any such cut splits the piece
    into two closed halves covering it)"""
    x0, x1, y0, y1 = (F(v) for v in c['box'])
    lo, hi = (x0, x1) if dim == 'x' else (y0, y1)
    cut = F(round(target * grid), grid)
    if not lo < cut < hi:
        cut = (lo + hi) / 2
    return cut


def geometric_split(classes, res_pos, res_deg):
    """(i, dim, cut) splitting the piece with the largest extent (x, y in T-units, t in degrees/30,
    weighted by 1 + 0.1 n) at its midpoint (rational grid 1/1024 for x, y; chain index for t)."""
    from bnb import k_to_deg
    best = None
    for i, c in enumerate(classes):
        (fx0, fx1), (fy0, fy1) = legal_range(c, 'x'), legal_range(c, 'y')
        ex, ey = fx1 - fx0, fy1 - fy0
        tdeg = k_to_deg(c['k1']) - k_to_deg(c['k0'])
        for dim, ext, ok in (('x', ex, ex > res_pos),
                             ('y', ey, ey > res_pos),
                             ('t', tdeg / 30.0, tdeg > res_deg and c['k1'] - c['k0'] >= 2)):
            if ok:
                sc = ext * (1 + 0.1 * c['n'])
                if best is None or sc > best[0]:
                    best = (sc, i, dim)
    if best is None:
        return None
    sc, i, dim = best
    c = classes[i]
    if dim == 't':
        return (i, 't', (c['k0'] + c['k1']) // 2)
    if feas_on():
        flo, fhi = legal_range(c, dim)
        return (i, dim, str(rational_cut(c, dim, (flo + fhi) / 2, 1024)))
    x0, x1, y0, y1 = (F(v) for v in c['box'])
    lo, hi = (x0, x1) if dim == 'x' else (y0, y1)
    mid = F(round(float((lo + hi) / 2) * 1024), 1024)
    if not lo < mid < hi:
        mid = (lo + hi) / 2
    return (i, dim, str(mid))


def choose_split_tied(classes, frac, res_pos, res_deg):
    """bnb.choose_split (weighted median of the fractional dual mass, spread as the score) with the
    x / y extents, the 'ok' test and the clamping interval of the median taken from the LEGAL centre
    range (legal_range) instead of the nominal box (FEAS_BOX=1, default).  With FEAS_BOX=0 this is
    exactly bnb.choose_split (tied classes carry one sign).  Only the choice of the split changes."""
    if not feas_on():
        return choose_split(classes, frac, res_pos, res_deg)
    from bnb import k_to_deg
    best = None
    for i, c in enumerate(classes):
        (fx0, fx1), (fy0, fy1) = legal_range(c, 'x'), legal_range(c, 'y')
        wx = fx1 - fx0; wy = fy1 - fy0
        tdeg = k_to_deg(c['k1']) - k_to_deg(c['k0'])
        pts = frac[i]; tot = sum(m for m, p in pts)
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
            sc *= (1 + 0.1 * c['n'])
            if best is None or sc > best[0]:
                best = (sc, i, dim)
    if best is None:
        return None
    sc, i, dim = best
    c = classes[i]; pts = frac[i]
    tot = sum(m for m, p in pts)
    if dim == 't':
        k0, k1 = c['k0'], c['k1']
        lo = k0 + max(1, int(0.25 * (k1 - k0))); hi = k1 - max(1, int(0.25 * (k1 - k0)))
        cut = (k0 + k1) // 2
        if tot > 1e-9:
            ks = sorted((tilt_index(p[2]), m) for m, p in pts); acc = 0
            for k, m in ks:
                acc += m
                if acc >= tot / 2:
                    cut = k; break
        cut = min(max(cut, lo), hi)
        return (i, 't', cut)
    flo, fhi = legal_range(c, dim)
    target = (flo + fhi) / 2
    if tot > 1e-9:
        vals = sorted(((p[0] if dim == 'x' else p[1]), m) for m, p in pts); acc = 0
        for v, m in vals:
            acc += m
            if acc >= tot / 2:
                target = v; break
    a = flo + (fhi - flo) / 4; b = fhi - (fhi - flo) / 4
    target = min(max(target, a), b)
    return (i, dim, str(rational_cut(c, dim, target, 512)))


def split_children_tied(classes, spl):
    """bnb.split_children for x / y / t; annulus split 'a' at R of a symmetric square piece
    [a, T-a]^2: every square with an image in the piece has an image in the ring
    [a, T-a] x [a, R] (its nearest wall at distance < R turned to the bottom) or in the core
    [R, T-R]^2 (all walls at distance >= R)."""
    i, dim, cut = spl
    if dim == 'q':
        from tbnb_certify import split_children_tied as exact_children
        return exact_children(classes, tuple(spl))
    if dim != 'a':
        return split_children(classes, tuple(spl))
    c = classes[i]; R = F(cut)
    assert is_sym_square(c)
    a0, a1 = c['box'][0], c['box'][1]
    ring = dict(c); ring['box'] = [a0, a1, a0, str(R)]; ring['name'] = c['name'] + '.ring'
    core = dict(c); core['box'] = [str(R), str(T - R), str(R), str(T - R)]; core['name'] = c['name'] + '.core'
    out = []
    for k in range(c['n'] + 1):
        ch = [dict(x) for j, x in enumerate(classes) if j != i]
        if k:
            a = dict(ring); a['n'] = k; ch.append(a)
        if c['n'] - k:
            b = dict(core); b['n'] = c['n'] - k; ch.append(b)
        out.append(ch)
    return out


def evaluate(task):
    """CG_TOP_DEPTH (fork, default 0 = off): on the top levels (node depth <= CG_TOP_DEPTH) converge the LP without the
    early split and run CG regardless of the gap (2 rounds at depth <= 1, else 1); deeper nodes unchanged.  Only the
    search changes; exclusions are decided as before (true check + exact certificate)."""
    td = int(os.environ.get('CG_TOP_DEPTH', '0'))
    depth = task['node']['id'].count('.')
    if td <= 0 or depth > td or os.environ.get('CG_ROUNDS', '0') == '0':
        return _evaluate(task)
    over = dict(EARLY_SPLIT='10', CG_GAP='10', CG_R2_MAXGAP='10', CG_ROUNDS=('2' if depth <= 1 else '1'))
    if os.environ.get('CG_TOP_ADAPT', '0') == '1':
        # fork (adaptive): rounds continue while a round still lowers M by >= CG_TOP_MIN_GAIN, at most CG_TOP_MAX_ROUNDS
        over.update(CG_ROUNDS=os.environ.get('CG_TOP_MAX_ROUNDS', '4'), CG_MIN_GAIN=os.environ.get('CG_TOP_MIN_GAIN', '0.04'))
    old = {k: os.environ.get(k) for k in over}
    os.environ.update(over)
    try:
        r = _evaluate(task)
        r['top_cg'] = True
        return r
    finally:
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def _evaluate(task):
    t0 = time.time()
    node = task['node']; classes = node['classes']
    res = dict(id=node['id'])
    for c in classes:
        fb = fbox(c); r = G['full'][c['k0']]['rf']
        if c['n'] >= 1 and (max(r, fb[0]) > min(LF - r, fb[1]) or max(r, fb[2]) > min(LF - r, fb[3])):
            res.update(status='empty', cls=c['name'], secs=time.time() - t0)
            return res
    if os.environ.get('THM_LEAVES', '1') == '1':
        from tbnb_thm import theorem_leaf
        thm = theorem_leaf(classes, lambda k1: min(k1 * WIDTH, THI))
        if thm:
            res.update(status=thm, secs=time.time() - t0)
            return res
    if os.environ.get('QUADRANT', '1') == '1':
        qs = quadrant_split(classes)
        if qs is not None:
            res.update(status='split', split=list(qs), op='reduce', secs=time.time() - t0)
            return res
    fixed = []
    if os.environ.get('THM_LIBS', '1') == '1':
        # fixed library entries: the integer weights of MT23 / TT14 (solo lead, variant B); tried only
        # near the logical theorem-leaf thresholds, where they can close parents of theorem leaves
        # default: tried on every node (solo lead B1: they close subtrees far above the k1 thresholds);
        # THM_LIB_GATE=1 restores the old restriction to the vicinity of the thresholds
        act = [c for c in classes if c['n'] >= 1]
        gate = os.environ.get('THM_LIB_GATE', '0') == '1'
        if not gate or max(c['k1'] for c in act) <= int(os.environ.get('THM_LIB_MT23_K1', '1400')):
            fixed.append('MT23')
        if not gate or sum(c['n'] for c in act if c['k1'] > 736) <= int(os.environ.get('THM_LIB_TT14_N', '3')):
            fixed.append('TT14')
    for lid in fixed + list(task.get('libs', [])):
        if not os.path.exists(lib_path(lid)):
            continue
        # the theorem vectors have a relative margin of only ~3.5e-4 (TT14): smaller float safety for them,
        # the exact leaf certificate decides
        li = {}
        ok, sp = lib_eval(classes, lid, float(os.environ.get('THM_LIB_SAFETY', '5e-5')) if lid in fixed else None, li)
        if ok:
            res.update(status='excluded_lib', lib=lid, surplus=sp, secs=time.time() - t0)
            if li.get('cg'):
                res['cg'] = li['cg']        # the library entry carries extra CG point orbits (certificate: + .cg.json)
            return res
    from tied_lp import TiedCappedLP
    from capped_lp import run_capped
    import contextlib
    order = sorted(range(len(classes)), key=lambda i: -classes[i]['n'])
    # EXPERIMENT (degen-norm S1/C'): inherited CG point orbits (INHERIT_CG_FILE = a .cg.json) become columns of this node's LP
    inh = []; S_node = G['S']
    _ikey = task.get('inherit') or os.environ.get('INHERIT_CG_FILE')
    if _ikey and os.path.exists(_ikey):
        import tbnb_cg
        key = _ikey
        if G.get('inh_key') != key:
            doc = json.load(open(key))
            orbs = [[tuple(pt) for pt in orb] for orb in doc['orbits']]
            if os.environ.get('INHERIT_ACTIVE', '1') == '1':
                # inherit only the orbits with positive weight in the ancestor's optimum (keeps the LPs small;
                # the child's certificate lists exactly its own orbit set, so validity is unaffected)
                wf_ = key[:-len('.cg.json')] + '.npy'
                if os.path.exists(wf_):
                    w_ = np.load(wf_); nb_ = len(G['S'].orbits)
                    if len(w_) == nb_ + len(orbs):
                        orbs = [o for k_, o in enumerate(orbs) if w_[nb_ + k_] > 1e-9]
            G['inh_key'] = key; G['inh_orbs'] = orbs; G['inh_S'] = tbnb_cg.ext_system(G['S'], orbs)
        inh = G['inh_orbs']; S_node = G['inh_S']
        res['inh'] = dict(n=len(inh))
    wf = task.get('warm')
    warm = pickle.load(open(wf, 'rb')) if wf and os.path.exists(wf) else []
    widths = [w for w in os.environ.get('TB_WIDTHS', '1/1500,1/6000').split(',') if w]
    if task.get('parent_width') == widths[-1] and os.environ.get('INHERIT_WIDTH', '1') == '1':
        # the parent needed the finest chain: start there (a coarse pass is rarely decisive then)
        widths = widths[-1:]
    logf = open(os.path.join(G['rundir'], 'rows', '%s.log' % fname(node['id'])), 'w')
    for wi, width in enumerate(widths):
        fcs = [fclass(classes[i], width) for i in order]
        lp = TiedCappedLP(S_node, LF, fcs, cap=float(os.environ.get('CAP', '120')), wmax=float(os.environ.get('WMAX', '2')))
        need = fcs[0]['n']
        nwarm = 0
        fbo = [fbox(classes[i]) for i in order]
        # rows are collected and added in one batch (fa-perf B; same rows in the same order)
        batch = []
        for (p0, b) in warm:
            hit = False
            for p in rot_points(p0):
                for j, i in enumerate(order):
                    if contains(classes[i], fbo[j], p):
                        bb, th = _b_of(fcs[j], p[2])
                        if bb is not None:
                            batch.append((j, (p[0], p[1], th), bb)); nwarm += 1
                        hit = True
                        break
                if hit:
                    break
        rng = np.random.default_rng(len(node['id']) + nwarm)
        for j, fc in enumerate(fcs):
            box = fc['box']
            for _ in range(120):
                iv = fc['intervals'][rng.integers(len(fc['intervals']))]; r = iv['rf']
                x0, x1, y0, y1 = max(r, box[0]), min(LF - r, box[1]), max(r, box[2]), min(LF - r, box[3])
                if x0 <= x1 and y0 <= y1:
                    batch.append((j, (rng.uniform(x0, x1), rng.uniform(y0, y1), iv['theta']), iv['b']))
        lp.add_rows(batch)
        from capped_lp import LPTimeout
        try:
          with contextlib.redirect_stdout(logf):
            print('width', width, 'warm rows', nwarm, 'total', lp.nrows, flush=True)
            status, M, info = run_capped(lp, need, maxit=int(os.environ.get('NODE_MAXIT', '400')), eps_split=-float(os.environ.get('EARLY_SPLIT', '0.05')),
                                         t_budget=float(os.environ.get('NODE_TBUDGET', '5400')), verbose=True, every=5,
                                         cap_rows=int(os.environ.get('CAP_ROWS', '2000')), stall_it=int(os.environ.get('STALL_IT', '8')),
                                         purge_min=int(os.environ.get('PURGE_MIN', '40000')))
            print('STATUS', status, M, {k: v for k, v in info.items() if k != 'mins'}, flush=True)
        except LPTimeout:
            # a single LP solve did not finish: no LP information, split the node geometrically
            # (the children cover the node, so this only costs work, never validity)
            logf.close()
            spl = geometric_split(classes, task['res_pos'], task['res_deg'])
            if spl is None:
                res.update(status='residual', lp_timeout=True, secs=time.time() - t0)
            else:
                res.update(status='split', split=list(spl), lp_timeout=True, secs=time.time() - t0)
            return res
        if status == 'excluded':
            break
        # a coarse chain that stays clearly above the need: split without the fine LP
        if wi < len(widths) - 1 and M >= need + float(os.environ.get('COARSE_FAR', '0.05')):
            break
        warm = [(p, b) for (ci, p, b) in lp.placements]
    cg = None
    if os.environ.get('CG_ROUNDS', '0') != '0':
        import tbnb_cg
        if tbnb_cg.trigger(status, M, need, wi == len(widths) - 1):
            # column generation with targeted point sites (tbnb_cg.py); same LP parameters as above
            from capped_lp import run_capped as _run_capped

            def _make_lp(S_, placements):
                lp_ = TiedCappedLP(S_, LF, [fclass(classes[i], width) for i in order], cap=float(os.environ.get('CAP', '120')),
                                   wmax=float(os.environ.get('WMAX', '2')))
                lp_.add_rows(list(placements))
                return lp_

            def _run_lp(lp_, eps_split):
                return _run_capped(lp_, need, maxit=int(os.environ.get('NODE_MAXIT', '400')), eps_split=eps_split,
                                   t_budget=tbnb_cg.tbudget(), verbose=True, every=5,
                                   cap_rows=int(os.environ.get('CAP_ROWS', '2000')), stall_it=int(os.environ.get('STALL_IT', '8')),
                                   purge_min=int(os.environ.get('PURGE_MIN', '40000')))
            with contextlib.redirect_stdout(logf):
                print('CG start: status %s M %.6f need %d width %s' % (status, M, need, width), flush=True)
                cg = tbnb_cg.run(lp, status, M, info, need, _make_lp, _run_lp, G['S'], float(os.environ.get('EARLY_SPLIT', '0.05')),
                                 orbits0=inh)
                print('CG end: status %s M %.6f extra orbits %d wall %.1f cpu %.1f' % (cg['status'], cg['M'], len(cg['orbits']),
                                                                                    cg['wall'], cg['cpu']), flush=True)
            lp, status, M, info = cg['lp'], cg['status'], cg['M'], cg['info']
    logf.close()
    lid = node['id']
    if inh:
        nb_ = len(G['S'].orbits)
        res['inh'].update(used=int((np.asarray(lp.w)[nb_:nb_ + len(inh)] > 1e-9).sum()), cols=len(lp.S.orbits), rows=lp.nrows)
    if cg is not None and cg['orbits']:
        tbnb_cg.save_lib(lib_path(lid), lp.w, cg['orbits'], dict(node=lid, width=str(width), M=M, need=need,
                                                                 lp_status=status, cg_M0=cg['M0']))
    elif inh:
        tbnb_cg.save_lib(lib_path(lid), lp.w, inh, dict(node=lid, width=str(width), M=M, need=need, lp_status=status, inherited=True))
        res['cg'] = len(inh)
    else:
        cgf = lib_path(lid)[:-4] + '.cg.json'
        if os.path.exists(cgf):
            os.remove(cgf)          # stale extra orbits of an earlier node with the same id (ids are reused after pruning)
        np.save(lib_path(lid), lp.w)
    res['width'] = str(width)
    mu = np.array(lp.mu) if getattr(lp, 'mu', None) is not None else np.zeros(0)
    mthr = 1e-6 * max(1.0, float(mu.max()) if len(mu) else 1.0)
    rr = np.random.default_rng(len(lp.placements))
    rows = [(p, b) for r_, (ci, p, b) in enumerate(lp.placements) if (r_ < len(mu) and mu[r_] > mthr) or rr.random() < 0.25]
    rf = os.path.join(G['rundir'], 'rows', '%s.pkl' % fname(node['id']))
    pickle.dump(rows, open(rf, 'wb'))
    res.update(M=M, need=need, lp_status=status, lib=lid, rows=rf, lp_iters=info.get('it'))
    if cg is not None:
        res.update(cg_M0=cg['M0'], cg_rounds=cg['rounds'], cg_hist=cg['hist'], cg_secs=cg['wall'], cg_cpu=cg['cpu'])
        if cg['orbits']:
            res['cg'] = len(cg['orbits'])    # extra point orbits in lib/<id>.npy / .cg.json (and in the certificate)
    if status == 'excluded':
        res.update(status='excluded_lp', surplus=info.get('surplus'), secs=time.time() - t0)
        return res
    frac = [[] for _ in classes]
    for r_, (ci, p, b) in enumerate(lp.placements):
        if r_ < len(mu) and mu[r_] > 1e-7:
            frac[order[ci]].append((float(mu[r_]), p))
    spl = annulus_split(classes) if os.environ.get('ANNULUS', '1') == '1' else None
    if spl is None and abs(M - need) < float(os.environ.get('DEGEN_TOL', '1e-3')):
        # degenerate node (LP value at the need): the dual is highly non-unique and tends to sit on
        # class boundaries, so split the largest piece geometrically at its midpoint
        spl = geometric_split(classes, task['res_pos'], task['res_deg'])
    pM = task.get('parent_M')
    if spl is None and pM is not None and abs(M - pM) < float(os.environ.get('STAGNANT_TOL', '1e-3')):
        # the parent's split did not move the LP value (e.g. long chains of angle halvings that keep
        # the same fractional solution): split the largest piece geometrically instead
        spl = geometric_split(classes, task['res_pos'], task['res_deg'])
    if spl is None:
        spl = choose_split_tied(classes, frac, task['res_pos'], task['res_deg'])
    if spl is None:
        res.update(status='residual', secs=time.time() - t0)
        return res
    res.update(status='split', split=list(spl), secs=time.time() - t0)
    return res


def _nkids(nd, r):
    """number of children of a split result: 1 for the quadrant reduction 'q', otherwise n + 1"""
    i, dim, cut = r['split']
    return 1 if dim == 'q' else nd['classes'][i]['n'] + 1


def main():
    from concurrent.futures import ProcessPoolExecutor, wait, FIRST_COMPLETED
    rundir = sys.argv[1]; npar = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    max_nodes = int(sys.argv[3]) if len(sys.argv) > 3 else 10**9
    root = json.load(open(os.path.join(rundir, 'root.json')))
    os.makedirs(os.path.join(rundir, 'lib'), exist_ok=True); os.makedirs(os.path.join(rundir, 'rows'), exist_ok=True)
    import shutil
    for name in ('MT23', 'TT14'):
        src = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'thm_certs', name + '.npy')
        dst = os.path.join(rundir, 'lib', name + '.npy')
        if os.path.exists(src) and not os.path.exists(dst):
            shutil.copy(src, dst)
    evf = os.path.join(rundir, 'events.jsonl')
    nodes = {}; results = {}
    res_pos = root.get('res_pos', 0.05); res_deg = root.get('res_deg', 2.0)
    if os.path.exists(evf):
        for line in open(evf):
            e = json.loads(line)
            if e['kind'] == 'node':
                nodes[e['node']['id']] = e['node']
            elif e['kind'] == 'result':
                results[e['res']['id']] = e['res']
    # 'error' results (worker crash, BrokenProcessPool) are not final: evaluate these nodes again
    # (the later result line supersedes the error line in every reader: last line wins)
    results = {k: v for k, v in results.items() if v['status'] != 'error'}
    out = open(evf, 'a')

    def log(kind, **kw):
        kw['kind'] = kind; out.write(json.dumps(kw) + '\n'); out.flush()

    if 'r' not in nodes:
        if 'cases' in root:
            nodes['r'] = dict(id='r', parent=None, depth=0, classes=None)
            log('node', node=nodes['r'])
            for j, cl in enumerate(root['cases']):
                cid = 'r.%d' % j
                nodes[cid] = dict(id=cid, parent='r', depth=1, classes=cl, libs=[], warm=root.get('warm_rows'))
                log('node', node=nodes[cid])
            results['r'] = dict(id='r', status='cases', n=len(root['cases']), rule=root.get('case_rule'))
            log('result', res=results['r'])
        else:
            nodes['r'] = dict(id='r', parent=None, depth=0, classes=root['classes'], libs=[], warm=root.get('warm_rows'))
            log('node', node=nodes['r'])
    # a crash between logging a split result and logging its children: recreate the children
    # (children are logged one line at a time: a kill after child .0 but before the last child must also be repaired)
    for nid, r in list(results.items()):
        if r['status'] == 'split' and '%s.%d' % (nid, _nkids(nodes[nid], r) - 1) not in nodes:
            nd = nodes[nid]
            libs = ([r['lib']] if 'lib' in r else []) + [l for l in nd.get('libs', []) if l != r.get('lib')][:3]
            for j, ch in enumerate(split_children_tied(nd['classes'], tuple(r['split']))):
                cid = '%s.%d' % (nid, j)
                if cid in nodes:
                    continue
                nodes[cid] = dict(id=cid, parent=nid, depth=nd['depth'] + 1, classes=ch, libs=libs, warm=r.get('rows', nd.get('warm')))
                log('node', node=nodes[cid])
    stack = [nid for nid in nodes if nid not in results]
    # M11: geparkte Knoten (RUNDIR/park.txt, eine Id je Zeile) samt Nachfahren nicht auswerten; sie bleiben offen,
    # die Familie endet dann mit offenen Knoten (kein END), nichts wird geprunt
    _pk = os.path.join(rundir, 'park.txt')
    if os.path.exists(_pk):
        _park = [l.strip() for l in open(_pk) if l.strip() and not l.startswith('#')]
        _n0 = len(stack)
        stack = [nid for nid in stack if not any(nid == q or nid.startswith(q + '.') for q in _park)]
        print('PARK', len(_park), 'Knoten geparkt,', _n0 - len(stack), 'offene übersprungen', flush=True)
    stack.sort(key=lambda s: (-nodes[s]['depth'], s), reverse=True)
    done = len(results); pend = {}; t_start = time.time()
    with ProcessPoolExecutor(max_workers=npar, initializer=init_worker, initargs=(rundir,)) as ex:
        while stack or pend:
            while stack and len(pend) < npar and done + len(pend) < max_nodes:
                # bug-core F2: never start a node while a sibling is still running (DFS put all children on top
                # of the stack, so npar siblings ran concurrently and none could use the others' LP weights as
                # library vector); take the topmost entry without a running sibling, else the top
                q = len(stack) - 1
                if os.environ.get('SIB_SERIAL', '1') == '1':
                    busy = {nodes[x].get('parent') for x in pend.values()}
                    for q2 in range(len(stack) - 1, max(-1, len(stack) - 1 - int(os.environ.get('SIB_LOOKAHEAD', '64'))), -1):
                        if nodes[stack[q2]].get('parent') not in busy:
                            q = q2; break
                _td = int(os.environ.get('CG_TOP_DEPTH', '0'))
                if _td > 0 and os.environ.get('TOP_FIRST', '1') == '1':
                    # fork: top-level nodes (depth <= CG_TOP_DEPTH) first, so that fresh root cases are not starved by DFS
                    _tops = [k for k, s_ in enumerate(stack) if nodes[s_]['depth'] <= _td]
                    if _tops:
                        q = _tops[-1]
                nid = stack.pop(q)
                nd = nodes[nid]
                task = dict(node=dict(id=nid, classes=nd['classes']), libs=nd.get('libs', []), warm=nd.get('warm'),
                            res_pos=res_pos, res_deg=res_deg)
                pr = results.get(nd.get('parent')) or {}
                anc = nd.get('parent')
                while pr.get('op') == 'reduce' and nodes.get(anc, {}).get('parent'):
                    # a quadrant reduction ('q') carries no LP: use the LP data of the node above it
                    anc = nodes[anc]['parent']; pr = results.get(anc) or {}
                task['parent_M'] = pr.get('M'); task['parent_width'] = pr.get('width')
                # try the weights of already excluded siblings before the LP (cheap; exact check later)
                sibk = [k for k in nodes if k != nid and nodes[k].get('parent') == nd.get('parent')
                        and k in results and results[k]['status'] == 'excluded_lp' and 'lib' in results[k]]
                # bug-core F3: the NEAREST siblings (child index distance), not the last four in node order (under
                # DFS these are the highest indices = the most distant class profiles)
                js = int(nid.rsplit('.', 1)[1]) if '.' in nid else 0
                sibk.sort(key=lambda k: abs(int(k.rsplit('.', 1)[1]) - js))
                sib = [results[k]['lib'] for k in sibk]
                task['libs'] = list(task['libs']) + [l for l in sib[:4] if l not in task['libs']]
                if os.environ.get('INHERIT', '0') == '1':
                    # lead A/B (INHERIT=1): the CG point orbits of the nearest ancestor with a .cg.json become LP columns
                    a = nd.get('parent')
                    while a:
                        ra = results.get(a) or {}
                        if ra.get('lib'):
                            cgf = os.path.join(rundir, 'lib', '%s.cg.json' % fname(ra['lib']))
                            if os.path.exists(cgf):
                                task['inherit'] = cgf; break
                        a = nodes.get(a, {}).get('parent')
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
                nd = nodes[nid]
                results[nid] = r; done += 1
                log('result', res=r)
                print('%s d=%d %s %s M=%s need=%s secs=%.0f open=%d done=%d t=%.0f %s' % (
                    nid, nd['depth'], r['status'], r.get('lib', ''), ('%.4f' % r['M']) if 'M' in r else '-',
                    r.get('need', ''), r.get('secs', 0), len(stack), done, time.time() - t_start, r.get('split', '')), flush=True)
                if r['status'] == 'split':
                    libs = ([r['lib']] if 'lib' in r else []) + [l for l in nd.get('libs', []) if l != r.get('lib')][:3]
                    for j, ch in enumerate(split_children_tied(nd['classes'], tuple(r['split']))):
                        cid = '%s.%d' % (nid, j)
                        nodes[cid] = dict(id=cid, parent=nid, depth=nd['depth'] + 1, classes=ch, libs=libs, warm=r.get('rows', nd.get('warm')))
                        log('node', node=nodes[cid])
                        stack.append(cid)
    st = {}
    for r in results.values():
        st[r['status']] = st.get(r['status'], 0) + 1
    print('STOP', st, 'open', len([n for n in nodes if n not in results]), flush=True)


if __name__ == '__main__':
    main()
