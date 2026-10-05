#!/usr/bin/env python3
"""Exact handover checker  Step 2c residual node  ->  SEMI-E1 (Theorem C(i), r = 3/100, or Theorem x(i), r = 17/500).

Task A3a (solo programme).  Interface: phase2/SCHNITTSTELLE_2c_E1.md.  README.md in this directory states
the format, the call, and exactly what PASS means.

INPUT (JSON, format 'a3a-semi-handover/1'):
  node   : {"id", "classes": [{"name", "n", "box": [x0,x1,y0,y1] (rational strings, centre box at side T),
            "k0", "k1" (slice FULL[k0:k1] of the half-angle chain), "signs" (subset of {1,-1})}, ...],
            optional "side_T" (must equal T), optional "chain" (must equal the FULL chain)}
  labels : {core label (0,1,3,5,6,7,8,10,11,12,14,15,16) -> class name, or "#<index>"}; labels 2,4,9,13 are ignored
  g      : D4 element acting on [0,T]^2: id r90 r180 r270 mx my md ma  (see D4 below)
  r      : "3/100" or "17/500"
  L_min  : rational <= 466001/100000 (default 466001/100000)

CHECK (both paths, all exact / rigorous-enclosure decisions):
  structural: all 13 core labels present, targets exist, n == 1, injective;
  position  : for every core i, both coordinates, both corners of the g-image of the box, L in {L_min, U}:
              |X*L/T + (U-L)/2 - a_i| <= r            (a_i: E1 centre, U: E1 side, algebraic)
  angle     : the g-image of the class angle set lies in theta_i^E1 +- r (distance mod pi/2), via half-angle tangents.
PATH A: python-flint (fmpq, arb at 400 bits; t0 from flint root isolation; E1 angles via arb atan2; tan via arb).
PATH B: fractions.Fraction only (own D4 code, rational interval Horner on the t0 isolating interval,
        closed forms tan(|psi_B|/2) = (1-t0)/(1+t0), tan(psi_7/2) = w0, rational lower bound of tan(r/2)).
Verdict PASS iff both paths PASS; exit code 0 PASS, 1 FAIL, 2 input error, 3 paths disagree.

Usage:
  check_semi_handover.py REQUEST.json [--out RESULT.json]
  check_semi_handover.py --search NODE.json --r 3/100 [--out RESULT.json]   (find (g, labels), then verify)
  check_semi_handover.py --batch BNB2_RUNDIR --r 17/500 [--out RESULT.json] (all residual leaves of a bnb2 run)
"""
import argparse
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

T_STR = '4675530093604551/1000000000000000'
T = Fr(4675530093604551, 10 ** 15)
THI = Fr(20711, 50000)
WIDTH = Fr(1, 6000)
NFULL = 2486
CORE = (0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16)
NONCORE = (2, 4, 9, 13)
L_KLEDDAMAG = Fr(466001, 100000)
R_THEOREM = {Fr(3, 100): 'SEMI-E1 Theorem C(i)', Fr(17, 500): 'SEMI-E1 Theorem x(i)'}
D4_NAMES = ('id', 'r90', 'r180', 'r270', 'mx', 'my', 'md', 'ma')


class InputError(Exception):
    pass


# ============================================================================ front end (shared, structural only)
FULL_CHAIN = (WIDTH, THI, NFULL)


def chain_a(k, chain=FULL_CHAIN):
    """lower endpoint a_k = k*width of interval k of make_intervals(0, t_hi, width)."""
    return Fr(k) * chain[0]


def chain_b(k, chain=FULL_CHAIN):
    """upper endpoint b_k = min((k+1)*width, t_hi) (FULL: width 1/6000, t_hi = 20711/50000)."""
    return min(Fr(k + 1) * chain[0], chain[1])


def normalize(req):
    """structural validation; returns a normalized dict or raises InputError."""
    try:
        return _normalize(req)
    except InputError:
        raise
    except (ValueError, TypeError, ZeroDivisionError, KeyError, AttributeError) as e:
        raise InputError('malformed request: %r' % (e,))


def _normalize(req):
    if not isinstance(req, dict) or 'node' not in req:
        raise InputError('request must be an object with "node"')
    node = req['node']
    if 'side_T' in node and Fr(str(node['side_T'])) != T:
        raise InputError('node side_T != T')
    ch = node.get('chain')
    chain = FULL_CHAIN
    if ch is not None:
        w, thi = Fr(str(ch.get('width'))), Fr(str(ch.get('t_hi')))
        if Fr(str(ch.get('t_lo', '0'))) != 0 or not (w > 0 and thi > 0):
            raise InputError('chain must be make_intervals(0, t_hi, width) with t_hi, width > 0')
        nint = -((-thi) // w)                      # number of intervals produced by make_intervals
        if 'n' in ch and int(ch['n']) != nint:
            raise InputError('chain n=%s inconsistent with t_hi/width (%d)' % (ch['n'], nint))
        if thi > Fr(1, 2):
            raise InputError('chain t_hi > 1/2 not supported')
        chain = (w, thi, int(nint))
    classes = node.get('classes')
    if not isinstance(classes, list) or not classes:
        raise InputError('node has no classes')
    names = {}
    for idx, c in enumerate(classes):
        for key in ('name', 'n', 'box', 'k0', 'k1', 'signs'):
            if key not in c:
                raise InputError('class #%d lacks %s' % (idx, key))
        if not (isinstance(c['n'], int) and c['n'] >= 0):
            raise InputError('class #%d: n must be a non-negative integer' % idx)
        if len(c['box']) != 4:
            raise InputError('class #%d: box needs 4 entries' % idx)
        b = [Fr(str(v)) for v in c['box']]
        if not (b[0] <= b[1] and b[2] <= b[3]):
            raise InputError('class #%d: box not ordered' % idx)
        if not (isinstance(c['k0'], int) and isinstance(c['k1'], int) and 0 <= c['k0'] < c['k1'] <= chain[2]):
            raise InputError('class #%d: need integers 0 <= k0 < k1 <= %d' % (idx, chain[2]))
        sg = sorted(set(int(s) for s in c['signs']))
        if not sg or any(s not in (1, -1) for s in sg):
            raise InputError('class #%d: signs must be a non-empty subset of {1,-1}' % idx)
        names.setdefault(c['name'], []).append(idx)
    labels = req.get('labels')
    if not isinstance(labels, dict):
        raise InputError('labels must be an object')
    lab = {}
    ignored = []
    for k, v in labels.items():
        try:
            i = int(k)
        except ValueError:
            raise InputError('label %r is not an integer' % (k,))
        if i in NONCORE:
            ignored.append(i)
            continue
        if i not in CORE:
            raise InputError('label %d is not an E1 square label' % i)
        if isinstance(v, str) and v.startswith('#'):
            j = int(v[1:])
            if not 0 <= j < len(classes):
                raise InputError('label %d -> class index %d out of range' % (i, j))
        else:
            if v not in names:
                raise InputError('label %d -> unknown class %r' % (i, v))
            if len(names[v]) != 1:
                raise InputError('label %d -> ambiguous class name %r (use "#index")' % (i, v))
            j = names[v][0]
        lab[i] = j
    g = req.get('g')
    if g not in D4_NAMES:
        raise InputError('g must be one of %s' % (D4_NAMES,))
    r = Fr(str(req.get('r')))
    if r not in R_THEOREM:
        raise InputError('r must be 3/100 (Theorem C) or 17/500 (Theorem x); got %s' % r)
    L_min = Fr(str(req.get('L_min', '466001/100000')))
    if not (0 < L_min <= L_KLEDDAMAG):
        raise InputError('L_min must satisfy 0 < L_min <= 466001/100000 (Kleddamag); got %s' % L_min)
    # structural verdicts (not input errors: a FAIL)
    fails = []
    missing = [i for i in CORE if i not in lab]
    if missing:
        fails.append('missing core labels %s' % missing)
    tgt = {}
    for i, j in lab.items():
        tgt.setdefault(j, []).append(i)
        if classes[j]['n'] != 1:
            fails.append('label %d -> class %r has n=%d (need n=1)' % (i, classes[j]['name'], classes[j]['n']))
    for j, ii in tgt.items():
        if len(ii) > 1:
            fails.append('labelling not injective: labels %s -> class %r' % (sorted(ii), classes[j]['name']))
    return dict(node=node, classes=classes, chain=chain, lab=lab, ignored=sorted(ignored), g=g, r=r, L_min=L_min,
                theorem=R_THEOREM[r], structural_fails=fails)


# ============================================================================ PATH A (flint / arb)
_A = {}


def get_A():
    if 'A' not in _A:
        from e1a import E1A
        _A['A'] = E1A()
    return _A['A']


D4_MATRIX = {  # g(p) = M p + tau, tau_j = T if row j of M contains -1
    'id': ((1, 0), (0, 1)), 'r90': ((0, -1), (1, 0)), 'r180': ((-1, 0), (0, -1)), 'r270': ((0, 1), (-1, 0)),
    'mx': ((-1, 0), (0, 1)), 'my': ((1, 0), (0, -1)), 'md': ((0, 1), (1, 0)), 'ma': ((0, -1), (-1, 0))}


def path_a(nz, detail=True):
    from flint import arb, fmpq
    from e1a import q
    A = get_A()
    M = D4_MATRIX[nz['g']]
    det = M[0][0] * M[1][1] - M[0][1] * M[1][0]
    Tq = q(T_STR)
    tau = [Tq if -1 in row else fmpq(0) for row in M]
    r = q(str(nz['r']))
    rA = arb(r)
    Lmin = q(str(nz['L_min']))
    U = A.U
    Ls = (arb(Lmin), U)
    half_pi = arb.pi() / 2
    out = dict(path='A', squares={}, pass_=not nz['structural_fails'])
    for i in CORE:
        if i not in nz['lab']:
            continue
        c = nz['classes'][nz['lab'][i]]
        bx = [q(str(v)) for v in c['box']]
        corners = [(bx[0], bx[2]), (bx[0], bx[3]), (bx[1], bx[2]), (bx[1], bx[3])]
        img = [(M[0][0] * px + M[0][1] * py + tau[0], M[1][0] * px + M[1][1] * py + tau[1]) for px, py in corners]
        X0, X1 = min(p[0] for p in img), max(p[0] for p in img)
        Y0, Y1 = min(p[1] for p in img), max(p[1] for p in img)
        ax, ay, th = A.pose(i)
        pos_ok = True
        emax = 0.0
        for (V0, V1, a) in ((X0, X1, ax), (Y0, Y1, ay)):
            for V in (V0, V1):
                for L in Ls:
                    e = arb(V) * L / arb(Tq) + (U - L) / 2 - a
                    if not (e <= rA and e >= -rA):
                        pos_ok = False
                    emax = max(emax, float(abs(e).upper()))
        # angle
        kk = round(float((th / half_pi).mid()))          # integer choice; certified by the assert below
        psi = th - kk * half_pi
        assert abs(psi) < arb.pi() / 4 - arb('0.01'), 'E1 angle too close to +-45 deg'
        a_t = arb(q(str(chain_a(c['k0'], nz['chain']))))
        b_t = arb(q(str(chain_b(c['k1'] - 1, nz['chain']))))
        signs = set(int(s) for s in c['signs'])
        signs_img = set(det * s for s in signs)
        psi_zero = A.red(A.sq[i]['s']) == 0              # exact: sin is the zero K-element (then cos = 1, pose())
        if psi_zero:
            hi = (rA / 2).tan()
            ang_ok = bool(b_t <= hi)
        else:
            sigma = 1 if psi > 0 else (-1 if psi < 0 else 0)
            assert sigma != 0
            apsi = abs(psi)
            assert apsi + rA < arb.pi() / 4 and apsi - rA > 0
            lo_t = ((apsi - rA) / 2).tan()
            hi_t = ((apsi + rA) / 2).tan()
            ang_ok = signs_img == {sigma} and bool(a_t >= lo_t) and bool(b_t <= hi_t)
        ok = pos_ok and ang_ok
        if not ok:
            out['pass_'] = False
        if detail:
            out['squares'][i] = dict(cls=c['name'], pos_ok=pos_ok, ang_ok=ang_ok,
                                     max_abs_e_upper=emax,
                                     box_img=[str(X0), str(X1), str(Y0), str(Y1)])
    return out


# ============================================================================ PATH B (Fraction only)
_B = {}


def get_B():
    if 'B' not in _B:
        import e1b
        B = e1b.E1B()
        Kc, Ks, Kc7, Ks7, Kw = B.K['c'], B.K['s'], B.K['c7'], B.K['s7'], B.K['w']
        one = e1b.kconst(1)
        tpoly = [Fr(0), Fr(1)]
        # exact half-angle identities in K: c(1+t^2) = 1-t^2, s(1+t^2) = 2t; same for (c7, s7, w)
        onept2 = e1b.kadd(one, B.kmul(tpoly, tpoly))
        assert e1b.kiszero(e1b.kadd(B.kmul(Kc, onept2), e1b.kadd(one, B.kmul(tpoly, tpoly), Fr(1), Fr(-1)), Fr(1), Fr(-1)))
        assert e1b.kiszero(e1b.kadd(B.kmul(Ks, onept2), e1b.kscale(tpoly, Fr(2)), Fr(1), Fr(-1)))
        onepw2 = e1b.kadd(one, B.kmul(Kw, Kw))
        assert e1b.kiszero(e1b.kadd(B.kmul(Kc7, onepw2), e1b.kadd(one, B.kmul(Kw, Kw), Fr(1), Fr(-1)), Fr(1), Fr(-1)))
        assert e1b.kiszero(e1b.kadd(B.kmul(Ks7, onepw2), e1b.kscale(Kw, Fr(2)), Fr(1), Fr(-1)))
        ta, tb = B.t
        # sqrt(2)-1 < t0 < 1  =>  theta_B = 2 atan t0 in (pi/4, pi/2): psi_B = theta_B - pi/2 in (-pi/4, 0)
        assert (ta + 1) ** 2 > 2 and tb < 1
        w = B.enc(Kw)
        # 0 < w0 < sqrt(2)-1  =>  theta_7 in (0, pi/4): psi_7 = theta_7
        assert w[0] > 0 and (w[1] + 1) ** 2 < 2
        tauB = ((1 - tb) / (1 + tb), (1 - ta) / (1 + ta))       # tan(|psi_B|/2) = (1-t0)/(1+t0), decreasing in t0
        kind = {}
        for i in range(17):
            s = B.sq[i]
            if (e1b.kiszero(s['s']) and s['c'] == [Fr(1)]):
                kind[i] = ('axis', None, 0)
            elif s['c'] == Kc and s['s'] == Ks:
                kind[i] = ('B', tauB, -1)
            elif s['c'] == Kc7 and s['s'] == Ks7:
                kind[i] = ('7', w, 1)
            else:
                raise AssertionError('unclassified E1 angle for square %d' % i)
        B.kind = kind
        B.cen = {i: (B.enc(B.sq[i]['x']), B.enc(B.sq[i]['y'])) for i in range(17)}
        _B['B'] = B
    return _B['B']


D4_FLAGS = {  # (swap, flip_x, flip_y): (x,y) -> swap -> x := T-x if flip_x, y := T-y if flip_y
    'id': (0, 0, 0), 'r90': (1, 1, 0), 'r180': (0, 1, 1), 'r270': (1, 0, 1),
    'mx': (0, 1, 0), 'my': (0, 0, 1), 'md': (1, 0, 0), 'ma': (1, 1, 1)}


def path_b(nz, detail=True):
    import e1b
    from e1b import iadd, isub, iscal, imul, tan_lower
    B = get_B()
    sw, fx, fy = D4_FLAGS[nz['g']]
    eps = (-1) ** (sw + fx + fy)
    r = Fr(nz['r'])
    Lmin = Fr(nz['L_min'])
    U = B.U
    rho = tan_lower(r / 2)
    out = dict(path='B', squares={}, pass_=not nz['structural_fails'])
    for i in CORE:
        if i not in nz['lab']:
            continue
        c = nz['classes'][nz['lab'][i]]
        x0, x1, y0, y1 = (Fr(str(v)) for v in c['box'])
        Xi, Yi = ((y0, y1), (x0, x1)) if sw else ((x0, x1), (y0, y1))
        if fx:
            Xi = (T - Xi[1], T - Xi[0])
        if fy:
            Yi = (T - Yi[1], T - Yi[0])
        ax, ay = B.cen[i]
        pos_ok = True
        worst = Fr(0)
        for (V0, V1), a in ((Xi, ax), (Yi, ay)):
            for V in (V0, V1):
                # L = L_min:  V*Lmin/T + (U - Lmin)/2 - a
                e1 = isub(iadd((V * Lmin / T - Lmin / 2, V * Lmin / T - Lmin / 2), iscal(U, Fr(1, 2))), a)
                # L = U:  V*U/T - a   (the centring shift vanishes)
                e2 = isub(iscal(U, V / T), a)
                for e in (e1, e2):
                    if not (e[0] >= -r and e[1] <= r):
                        pos_ok = False
                    worst = max(worst, -e[0], e[1])
        kd, tau, sgn = B.kind[i]
        a_t, b_t = chain_a(c['k0'], nz['chain']), chain_b(c['k1'] - 1, nz['chain'])
        signs_img = set(eps * int(s) for s in c['signs'])
        if kd == 'axis':
            ang_ok = b_t <= rho
        else:
            lo_hi = (tau[1] - rho) / (1 + tau[1] * rho)       # >= tan((|psi|-r)/2)
            hi_lo = (tau[0] + rho) / (1 - tau[0] * rho)       # <= tan((|psi|+r)/2)
            assert tau[0] - rho > 0 and hi_lo < Fr(41421, 100000)
            ang_ok = signs_img == {sgn} and a_t >= lo_hi and b_t <= hi_lo
        ok = pos_ok and ang_ok
        if not ok:
            out['pass_'] = False
        if detail:
            out['squares'][i] = dict(cls=c['name'], pos_ok=pos_ok, ang_ok=ang_ok, max_abs_e_upper=float(worst))
    return out


# ============================================================================ driver
def provenance():
    """sha256 of the checker sources and of the E1 data (recorded in every result)."""
    import hashlib
    out = {}
    for fn in ('check_semi_handover.py', 'e1a.py', 'e1b.py'):
        out[fn] = hashlib.sha256(open(os.path.join(HERE, fn), 'rb').read()).hexdigest()
    out['e1_exact.json'] = hashlib.sha256(open(
        os.environ.get('E1_EXACT_JSON') or os.path.join(HERE, '..', 'data', 'e1_exact.json'), 'rb').read()).hexdigest()  # c3-adapter: path only
    return out


def check(req, paths=('A', 'B')):
    nz = normalize(req)
    res = {}
    if 'A' in paths:
        res['A'] = path_a(nz)
    if 'B' in paths:
        res['B'] = path_b(nz)
    verdicts = {p: res[p]['pass_'] for p in res}
    agree = len(set(verdicts.values())) == 1
    per_sq_agree = True
    if 'A' in res and 'B' in res:
        for i in res['A']['squares']:
            sa, sb = res['A']['squares'][i], res['B']['squares'][i]
            if (sa['pos_ok'], sa['ang_ok']) != (sb['pos_ok'], sb['ang_ok']):
                per_sq_agree = False
    verdict = 'PASS' if (agree and per_sq_agree and all(verdicts.values())) else ('DISAGREE' if not (agree and per_sq_agree) else 'FAIL')
    failing = sorted(set(i for p in res for i, s in res[p]['squares'].items() if not (s['pos_ok'] and s['ang_ok'])))
    return dict(verdict=verdict, theorem=nz['theorem'], provenance=provenance(), r=str(nz['r']), L_min=str(nz['L_min']), g=nz['g'],
                node_id=nz['node'].get('id'), structural_fails=nz['structural_fails'], ignored_labels=nz['ignored'],
                failing_core_squares=failing, paths_agree=agree and per_sq_agree,
                labels={str(i): nz['classes'][j]['name'] for i, j in sorted(nz['lab'].items())},
                detail={p: {str(i): s for i, s in res[p]['squares'].items()} for p in res})


def _match(cands):
    """bipartite matching core label -> class index; cands: {i: [j,...]}; returns dict or None."""
    mt = {}

    def aug(i, seen):
        for j in cands[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in mt or aug(mt[j], seen):
                mt[j] = i
                return True
        return False
    for i in CORE:
        if not aug(i, set()):
            return None
    return {i: j for j, i in mt.items()}


_F = {}


def _float_e1():
    if 'e' not in _F:
        import math
        B = get_B()
        e = {}
        for i in CORE:
            ax, ay = (float((v[0] + v[1]) / 2) for v in B.cen[i])
            kd, tau, sg = B.kind[i]
            psi = 0.0 if kd == 'axis' else sg * 2 * math.atan(float((tau[0] + tau[1]) / 2))
            e[i] = (ax, ay, psi)
        _F['e'] = e
    return _F['e']


def _float_prefilter(c, i, g, r, L_min, chain, tol=1e-7):
    """cheap float test used ONLY to skip hopeless (label, class) pairs in search mode (never to accept):
    returns False iff the float margin is below -tol."""
    import math
    ax, ay, psi = _float_e1()[i]
    sw, fx, fy = D4_FLAGS[g]
    eps = (-1) ** (sw + fx + fy)
    Tf, Uf, Lf, rf = float(T), 4.675530093604551, float(L_min), float(r)
    b = [float(Fr(str(v))) for v in c['box']]
    Xi, Yi = ((b[2], b[3]), (b[0], b[1])) if sw else ((b[0], b[1]), (b[2], b[3]))
    if fx:
        Xi = (Tf - Xi[1], Tf - Xi[0])
    if fy:
        Yi = (Tf - Yi[1], Tf - Yi[0])
    worst = 0.0
    for (V0, V1), a in ((Xi, ax), (Yi, ay)):
        for V in (V0, V1):
            for L in (Lf, Uf):
                worst = max(worst, abs(V * L / Tf + (Uf - L) / 2 - a))
    if worst > rf + tol:
        return False
    at, bt = float(chain_a(c['k0'], chain)), float(chain_b(c['k1'] - 1, chain))
    if psi == 0.0:
        return 2 * math.atan(bt) <= rf + tol
    sig = 1 if psi > 0 else -1
    if set(eps * int(x) for x in c['signs']) != {sig}:
        return False
    return 2 * math.atan(at) >= abs(psi) - rf - tol and 2 * math.atan(bt) <= abs(psi) + rf + tol


def search(node, r, L_min='466001/100000'):
    """for each g: per (core label, n=1 class) test (float prefilter, then path A on single-square requests),
    then a perfect matching; every found (g, labels) is verified by check() with both paths."""
    found = []
    classes = node['classes']
    chain = normalize(dict(node=node, labels={}, g='id', r=r, L_min=L_min))['chain']
    for g in D4_NAMES:
        cands = {}
        for i in CORE:
            cands[i] = []
            for j, c in enumerate(classes):
                if c['n'] != 1:
                    continue
                if not _float_prefilter(c, i, g, Fr(str(r)), Fr(str(L_min)), chain):
                    continue
                nz = normalize(dict(node=node, labels={str(i): '#%d' % j}, g=g, r=r, L_min=L_min))
                nz['structural_fails'] = []
                if path_a(nz)['pass_']:
                    cands[i].append(j)
        m = _match(cands) if all(cands[i] for i in CORE) else None
        if m is not None:
            req = dict(node=node, labels={str(i): '#%d' % j for i, j in m.items()}, g=g, r=r, L_min=L_min)
            res = check(req)
            found.append(dict(g=g, labels={str(i): classes[j]['name'] for i, j in m.items()}, verdict=res['verdict'],
                              request=req))
    return found


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('request', nargs='?')
    ap.add_argument('--search', metavar='NODE_JSON')
    ap.add_argument('--batch', metavar='BNB2_RUNDIR', help='search every residual leaf of a bnb2 run directory')
    ap.add_argument('--r', default='3/100')
    ap.add_argument('--L_min', default='466001/100000')
    ap.add_argument('--out')
    a = ap.parse_args(argv)
    try:
        if a.batch:
            import bnb2_adapter
            nodes = bnb2_adapter.residual_nodes(a.batch)
            rows = []
            for nd in nodes:
                found = search(nd, a.r, a.L_min)
                ok = [f for f in found if f['verdict'] == 'PASS']
                rows.append(dict(node_id=nd['id'], verdict='PASS' if ok else 'FAIL',
                                 g=ok[0]['g'] if ok else None, labels=ok[0]['labels'] if ok else None,
                                 certificate_request=ok[0]['request'] if ok else None,
                                 disagree=[f['g'] for f in found if f['verdict'] == 'DISAGREE']))
            npass = sum(1 for x in rows if x['verdict'] == 'PASS')
            res = dict(mode='batch', rundir=a.batch, r=a.r, L_min=a.L_min, residual_nodes=len(rows), passed=npass,
                       failed=len(rows) - npass, nodes=rows, verdict='PASS' if rows and npass == len(rows) else 'FAIL')
            if any(x['disagree'] for x in rows):
                res['verdict'] = 'DISAGREE'
            txt = json.dumps(res, indent=1)
            if a.out:
                open(a.out, 'w').write(txt)
            print(json.dumps(dict(residual_nodes=len(rows), passed=npass, failed=len(rows) - npass,
                                  failed_ids=[x['node_id'] for x in rows if x['verdict'] != 'PASS'][:50])))
            print('VERDICT', res['verdict'])
            return {'PASS': 0, 'FAIL': 1, 'DISAGREE': 3}[res['verdict']]
        if a.search:
            node = json.load(open(a.search))
            node = node.get('node', node)
            found = search(node, a.r, a.L_min)
            ok = [f for f in found if f['verdict'] == 'PASS']
            res = dict(mode='search', node_id=node.get('id'), r=a.r, found=[{k: v for k, v in f.items() if k != 'request'}
                                                                             for f in found],
                       verdict='PASS' if ok else 'FAIL')
            if ok:
                res['certificate_request'] = ok[0]['request']
        else:
            req = json.load(open(a.request))
            res = check(req)
    except InputError as e:
        print('INPUT ERROR:', e)
        return 2
    txt = json.dumps(res, indent=1)
    if a.out:
        open(a.out, 'w').write(txt)
    print(json.dumps({k: v for k, v in res.items() if k not in ('detail', 'certificate_request')}, indent=None)[:3000])
    print('VERDICT', res['verdict'])
    return {'PASS': 0, 'FAIL': 1, 'DISAGREE': 3}[res['verdict']]


if __name__ == '__main__':
    sys.exit(main())
