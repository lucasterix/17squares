"""g4b-l3-cantrell, PRIMARY: half-arch LPs of the Cantrell double arch in tree coordinates.
Row format and node-test interface of phase2/S4/s42-burns/code/geom.py (rig.py, flp.py are verbatim copies).

Frame: B006 data frame.  'Block' = tilted squares 13,15 (orientation a ~ 52.95 deg = 90 - tau_R) and 14,16
(orientation b ~ 37.05 deg = tau_L), representatives in (0, pi/2); 'frame' = axis squares 9,3,1,4,10 (angles d_q ~ 0).
Axis (q,0) = u(phi_q), axis (q,1) = u(phi_q + pi/2).  Link j = (A -> B), Delta = z_B - z_A.
  A1  9 -> 3   ff  N (9,1)|(3,1)      B1 10 -> 4   ff  N (10,1)|(4,1)
  A2  3 -> 13  bf  N (3,1)            B2  4 -> 14  bf  N (4,1)
  A3 13 -> 15  bb  N (13,1)|(15,1)    B3 14 -> 16  bb  N (14,0)|(16,0)
  A4 15 -> 1   bf  N (15,1)           B4 16 -> 1   bf  N (16,0)
Half LP X in {right, left} (tex: Definition 'half-arch LP'): variables (z_q)_{q in Q_X}, t (stored in the slot 'L',
the LAST variable, so that rig.node_test / flp minimise t); rows:
  (W) containment with the CONSTANT side T:  om_sigma/2 <= c_q <= T - om_sigma/2   (T = TCONT below)
  (S) (T) (N) as in S4.2 (separation along the branch normal; transverse and candidate cells with rhobar)
  (E) t = n_X . (z_1 - z_ref):  rows 'E+': t - n.z1 <= -n.z_ref ;  'E-': n.z1 - t <= n.z_ref
      n_right = axis (15,1) (normal of 15 used by A4), n_left = axis (16,0) (normal of 16 used by B4),
      z_ref = (X_REF, T - 1/2).
Tree coordinates: right p = (a, r13, d9, d3, d1): phi_15 = a, phi_13 = a + r13, phi_q = d_q;
                  left  p = (b, r14, d10, d4, d1): phi_16 = b, phi_14 = b + r14.
(The hub of each half is the square whose normal closes the arch at Q_1, so that alpha, beta of the combination
depend only on the hub angles a, b.)
Window w via env G4B_W (default 1/5 degree).  KAPPA_BB >= sin(w), KAPPA_FF >= sin(2w).
"""
from fractions import Fraction
import itertools
import math
import os as _os
import mpmath as _mp

BLOCK = (13, 15, 14, 16)
FRAME = (9, 3, 1, 4, 10)

LINKS = {
    'A1': (9, 3, 'ff', [(9, 1), (3, 1)], [(9, 0), (3, 0)]),
    'A2': (3, 13, 'bf', [(3, 1)], [(3, 0), (13, 0), (13, 1)]),
    'A3': (13, 15, 'bb', [(13, 1), (15, 1)], [(13, 0), (15, 0)]),
    'A4': (15, 1, 'bf', [(15, 1)], [(15, 0), (1, 0), (1, 1)]),
    'B1': (10, 4, 'ff', [(10, 1), (4, 1)], [(10, 0), (4, 0)]),
    'B2': (4, 14, 'bf', [(4, 1)], [(4, 0), (14, 0), (14, 1)]),
    'B3': (14, 16, 'bb', [(14, 0), (16, 0)], [(14, 1), (16, 1)]),
    'B4': (16, 1, 'bf', [(16, 0)], [(16, 1), (1, 0), (1, 1)]),
}

SUB = {
    'right': dict(squares=(9, 3, 13, 15, 1), links=('A1', 'A2', 'A3', 'A4'),
                  params=('a', 'r13', 'd9', 'd3', 'd1'), pp=('A1', 'A3'), obj=(15, 1)),
    'left': dict(squares=(10, 4, 14, 16, 1), links=('B1', 'B2', 'B3', 'B4'),
                 params=('b', 'r14', 'd10', 'd4', 'd1'), pp=('B1', 'B3'), obj=(16, 0)),
}

TREE = {
    'right': {15: {'a': 1}, 13: {'a': 1, 'r13': 1}, 9: {'d9': 1}, 3: {'d3': 1}, 1: {'d1': 1}},
    'left': {16: {'b': 1}, 14: {'b': 1, 'r14': 1}, 10: {'d10': 1}, 4: {'d4': 1}, 1: {'d1': 1}},
}

W_DEG = Fraction(_os.environ.get('G4B_W', '1/5'))
U_HI = Fraction(4675530093604551, 10 ** 15)      # >= U
MU = Fraction(2, 10 ** 5)
TCONT = U_HI + MU                                  # the target T of the theorem (L >= T)
X_REF = Fraction(117, 50)
Y_REF = TCONT - Fraction(1, 2)


def _kappa_up(deg):
    _mp.mp.dps = 50
    v = _mp.sin(_mp.mpf(deg.numerator) / deg.denominator * _mp.pi / 180)
    k = Fraction(int(_mp.ceil(v * 10 ** 7)) + 1, 10 ** 7)
    assert _mp.mpf(k.numerator) / k.denominator > v
    return k


KAPPA_BB = _kappa_up(W_DEG)          # >= sin(w_rel)
KAPPA_FF = _kappa_up(2 * W_DEG)      # >= sin(2 w_fr)

# slack bounds (tex Lemma 'slack bounds, half LPs'); E rows are equalities for t := n.(z1 - z_ref)
SLACK = {'W': Fraction(368, 100), 'S': Fraction(425, 100), 'T': Fraction(25, 10), 'N': Fraction(65, 10), 'E': Fraction(0)}


def nvars(sub):
    return 2 * len(SUB[sub]['squares']) + 1


def var_index(sub):
    sq = SUB[sub]['squares']
    idx = {}
    for k, q in enumerate(sq):
        idx[(q, 'x')] = 2 * k
        idx[(q, 'y')] = 2 * k + 1
    idx['L'] = 2 * len(sq)          # the objective variable t
    return idx


def branches(sub):
    pp = SUB[sub]['pp']
    return [dict(zip(pp, bits)) for bits in itertools.product((0, 1), repeat=len(pp))]


def branch_of_index(sub, i):
    pp = SUB[sub]['pp']
    return {pp[t]: (i >> (len(pp) - 1 - t)) & 1 for t in range(len(pp))}


def angles_from_params(sub, p):
    out = {}
    for q, comb in TREE[sub].items():
        v = None
        for name, c in comb.items():
            t = p[name] if c == 1 else (-p[name] if c == -1 else c * p[name])
            v = t if v is None else v + t
        out[q] = v
    return out


def _const(F, one):
    """Fraction -> number type of `one` (float or arb)."""
    if isinstance(one, float):
        return float(F)
    from flint import arb, fmpq
    return arb(fmpq(F.numerator, F.denominator))


def row_names(sub):
    out = []
    for q in SUB[sub]['squares']:
        for c in ('x', 'y'):
            for side in ('lo', 'hi'):
                if q in BLOCK:
                    out.append(('W%d%s%s' % (q, c, side), 'W'))
                else:
                    for s in ('+', '-'):
                        out.append(('W%d%s%s%s' % (q, c, side, s), 'W'))
    for j in SUB[sub]['links']:
        A, B, kind, N, T = LINKS[j]
        if kind in ('bb', 'ff'):
            out.append(('S%s+' % j, 'S')); out.append(('S%s-' % j, 'S'))
        else:
            out.append(('S%s' % j, 'S'))
        for (q, k) in T:
            out.append(('T%s_%d%d+' % (j, q, k), 'T')); out.append(('T%s_%d%d-' % (j, q, k), 'T'))
        for (q, k) in N:
            out.append(('N%s_%d%d' % (j, q, k), 'N'))
    out.append(('E+', 'E')); out.append(('E-', 'E'))
    return out


def build_rows(sub, branch, ang, cos, sin, half, one, kappa_bb, kappa_ff, wanted=None):
    """Rows (name, {var: coef}, rhs) of the half LP  A z <= r  at angles `ang`."""
    vi = var_index(sub)
    it = vi['L']
    T_ = _const(TCONT, one)
    XR, YR = _const(X_REF, one), _const(Y_REF, one)
    cs = {q: (cos(ang[q]), sin(ang[q])) for q in SUB[sub]['squares']}

    def axis(q, k):
        c, s = cs[q]
        return (c, s) if k == 0 else (-s, c)

    rows = []

    def want(n):
        return wanted is None or n in wanted

    for q in SUB[sub]['squares']:
        c, s = cs[q]
        if q in BLOCK:
            oms = [('', c + s)]
        else:
            oms = [('+', c + s), ('-', c - s)]
        for coord in ('x', 'y'):
            iv = vi[(q, coord)]
            for sfx, om in oms:
                n1 = 'W%d%slo%s' % (q, coord, sfx)
                if want(n1):
                    rows.append((n1, {iv: -one}, -half * om))
                n2 = 'W%d%shi%s' % (q, coord, sfx)
                if want(n2):
                    rows.append((n2, {iv: one}, T_ - half * om))
    for j in SUB[sub]['links']:
        A, B, kind, N, T = LINKS[j]
        if kind == 'bf':
            blk, frm = (A, B) if A in BLOCK else (B, A)
            a = ang[blk] - ang[frm]
            rho_list = [('', half * (one + cos(a) + sin(a)))]
            rhobar = rho_list[0][1]
        else:
            r = ang[B] - ang[A]
            cr, sr = cos(r), sin(r)
            rho_list = [('+', half * (one + cr + sr)), ('-', half * (one + cr - sr))]
            rhobar = half * (one + cr + (kappa_bb if kind == 'bb' else kappa_ff))
        n = axis(*N[branch.get(j, 0)]) if len(N) == 2 else axis(*N[0])
        ixA, iyA, ixB, iyB = vi[(A, 'x')], vi[(A, 'y')], vi[(B, 'x')], vi[(B, 'y')]
        for sfx, rho in rho_list:
            nm = 'S%s%s' % (j, sfx)
            if want(nm):
                rows.append((nm, {ixB: -n[0], iyB: -n[1], ixA: n[0], iyA: n[1]}, -rho))
        for (q, k) in T:
            m = axis(q, k)
            nm = 'T%s_%d%d+' % (j, q, k)
            if want(nm):
                rows.append((nm, {ixB: m[0], iyB: m[1], ixA: -m[0], iyA: -m[1]}, rhobar))
            nm = 'T%s_%d%d-' % (j, q, k)
            if want(nm):
                rows.append((nm, {ixB: -m[0], iyB: -m[1], ixA: m[0], iyA: m[1]}, rhobar))
        for (q, k) in N:
            m = axis(q, k)
            nm = 'N%s_%d%d' % (j, q, k)
            if want(nm):
                rows.append((nm, {ixB: -m[0], iyB: -m[1], ixA: m[0], iyA: m[1]}, rhobar))
    # objective equality t = n.(z1 - z_ref)
    nq, nk = SUB[sub]['obj']
    n = axis(nq, nk)
    ix1, iy1 = vi[(1, 'x')], vi[(1, 'y')]
    nzr = n[0] * XR + n[1] * YR
    if want('E+'):
        rows.append(('E+', {it: one, ix1: -n[0], iy1: -n[1]}, -nzr))
    if want('E-'):
        rows.append(('E-', {it: -one, ix1: n[0], iy1: n[1]}, nzr))
    return rows
