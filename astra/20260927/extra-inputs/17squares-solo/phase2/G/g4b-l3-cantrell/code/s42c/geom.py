"""g4b-l3-cantrell: geometry of the CANTRELL DOUBLE ARCH in tree coordinates, in the row format of
phase2/S4/s42-burns/code/geom.py (generic part copied verbatim from there; only the definitions differ).

Frame: B006 data frame.  'Block' = the four tilted squares 13,15 (orientation a ~ 52.95 deg = 90 - tau_R) and
14,16 (orientation b ~ 37.05 deg = tau_L), representatives in (0, pi/2); 'frame' = the axis squares 9,3,1,4,10
(angles d_q ~ 0).  Axis (q,0) = u(phi_q), axis (q,1) = u(phi_q + pi/2).  Link j = (A -> B), Delta = z_B - z_A.
  L1  9 -> 3   ff  N (9,1)|(3,1)   3 on top of 9 (e2)
  L2  3 -> 13  bf  N (3,1)         vertex of 13 on the top face of 3
  L3 13 -> 15  bb  N (13,1)|(15,1) face contact along n_R = u(phi_13 + pi/2) = u(pi - tau_R)
  L4 15 -> 1   bf  N (15,1)        vertex of 1 on the n_R face of 15
  L5 10 -> 4   ff  N (10,1)|(4,1)
  L6  4 -> 14  bf  N (4,1)
  L7 14 -> 16  bb  N (14,0)|(16,0) along n_L = u(tau_L)
  L8 16 -> 1   bf  N (16,0)
Tree coordinates p = (a, b, r15, r16, d9, d3, d1, d4, d10): phi_13 = a, phi_15 = a + r15, phi_14 = b,
phi_16 = b + r16, phi_q = d_q (frame).  Kinks of the LP value: r15 = 0, r16 = 0 (bb), d_q = 0 (frame om),
d3 = d9 and d4 = d10 (ff; not coordinate hyperplanes).
Window w (degrees) via env G4B_W (default 1/5); KAPPA_BB >= sin(w), KAPPA_FF >= sin(2w) (checked with mpmath).
"""
from fractions import Fraction
import itertools
import math
import os as _os
import mpmath as _mp

BLOCK = (13, 15, 14, 16)
FRAME = (9, 3, 1, 4, 10)

LINKS = {
    'L1': (9, 3, 'ff', [(9, 1), (3, 1)], [(9, 0), (3, 0)]),
    'L2': (3, 13, 'bf', [(3, 1)], [(3, 0), (13, 0), (13, 1)]),
    'L3': (13, 15, 'bb', [(13, 1), (15, 1)], [(13, 0), (15, 0)]),
    'L4': (15, 1, 'bf', [(15, 1)], [(15, 0), (1, 0), (1, 1)]),
    'L5': (10, 4, 'ff', [(10, 1), (4, 1)], [(10, 0), (4, 0)]),
    'L6': (4, 14, 'bf', [(4, 1)], [(4, 0), (14, 0), (14, 1)]),
    'L7': (14, 16, 'bb', [(14, 0), (16, 0)], [(14, 1), (16, 1)]),
    'L8': (16, 1, 'bf', [(16, 0)], [(16, 1), (1, 0), (1, 1)]),
}

SUB = {
    'arch': dict(squares=(9, 3, 13, 15, 1, 16, 14, 4, 10), links=('L1', 'L2', 'L3', 'L4', 'L5', 'L6', 'L7', 'L8'),
                 params=('a', 'b', 'r15', 'r16', 'd9', 'd3', 'd1', 'd4', 'd10'), pp=('L1', 'L3', 'L5', 'L7')),
}

TREE = {
    'arch': {13: {'a': 1}, 15: {'a': 1, 'r15': 1}, 14: {'b': 1}, 16: {'b': 1, 'r16': 1},
             9: {'d9': 1}, 3: {'d3': 1}, 1: {'d1': 1}, 4: {'d4': 1}, 10: {'d10': 1}},
}

W_DEG = Fraction(_os.environ.get('G4B_W', '1/5'))


def _kappa_up(deg):
    """rational upper bound of sin(deg degrees) with 7 decimals, checked at 50 digits."""
    _mp.mp.dps = 50
    v = _mp.sin(_mp.mpf(deg.numerator) / deg.denominator * _mp.pi / 180)
    k = Fraction(int(_mp.ceil(v * 10**7)) + 1, 10**7)
    assert _mp.mpf(k.numerator) / k.denominator > v
    return k


KAPPA_BB = _kappa_up(W_DEG)          # >= sin(w_rel)
KAPPA_FF = _kappa_up(2 * W_DEG)      # >= sin(2 w_fr)

def nvars(sub):
    return 2*len(SUB[sub]['squares']) + 1


def var_index(sub):
    sq = SUB[sub]['squares']
    idx = {}
    for k, q in enumerate(sq):
        idx[(q, 'x')] = 2*k
        idx[(q, 'y')] = 2*k + 1
    idx['L'] = 2*len(sq)
    return idx


def branches(sub):
    pp = SUB[sub]['pp']
    return [dict(zip(pp, bits)) for bits in itertools.product((0, 1), repeat=len(pp))]


def branch_of_index(sub, i):
    pp = SUB[sub]['pp']
    return {pp[t]: (i >> (len(pp) - 1 - t)) & 1 for t in range(len(pp))}


def angles_from_params(sub, p):
    """p: dict param -> value (any number type supporting + and * by int)."""
    out = {}
    for q, comb in TREE[sub].items():
        v = None
        for name, c in comb.items():
            t = p[name] if c == 1 else (-p[name] if c == -1 else c*p[name])
            v = t if v is None else v + t
        out[q] = v
    return out


def row_names(sub):
    """canonical ordered list of (name, slack_type) of the relaxed LP (branch independent)."""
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
    return out


# slack bounds S_i (valid on packings of the type with L <= U; see tex Lemma 3.4)
SLACK = {'W': Fraction(368, 100), 'S': Fraction(425, 100), 'T': Fraction(25, 10), 'N': Fraction(65, 10)}


def build_rows(sub, branch, ang, cos, sin, half, one, kappa_bb, kappa_ff, wanted=None):
    """Rows (name, {var: coef}, rhs) of the relaxed LP  A z <= r  at angles `ang` (dict q -> number).
    cos/sin: functions on the number type; half, one, kappa_bb, kappa_ff: constants in the number type.
    wanted: optional set of row names to build (others skipped)."""
    vi = var_index(sub)
    iL = vi['L']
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
                    rows.append((n1, {iv: -one}, -half*om))
                n2 = 'W%d%shi%s' % (q, coord, sfx)
                if want(n2):
                    rows.append((n2, {iv: one, iL: -one}, -half*om))
    for j in SUB[sub]['links']:
        A, B, kind, N, T = LINKS[j]
        if kind == 'bf':
            blk, frm = (A, B) if A in BLOCK else (B, A)
            a = ang[blk] - ang[frm]
            rho_list = [('', half*(one + cos(a) + sin(a)))]
            rhobar = rho_list[0][1]
        else:
            r = ang[B] - ang[A]
            cr, sr = cos(r), sin(r)
            rho_list = [('+', half*(one + cr + sr)), ('-', half*(one + cr - sr))]
            rhobar = half*(one + cr + (kappa_bb if kind == 'bb' else kappa_ff))
        n = axis(*N[branch.get(j, 0)]) if len(N) == 2 else axis(*N[0])
        ixA, iyA, ixB, iyB = vi[(A, 'x')], vi[(A, 'y')], vi[(B, 'x')], vi[(B, 'y')]
        # separation  n.(zB - zA) >= rho   <=>   -n.zB + n.zA <= -rho
        for sfx, rho in rho_list:
            nm = 'S%s%s' % (j, sfx)
            if want(nm):
                rows.append((nm, {ixB: -n[0], iyB: -n[1], ixA: n[0], iyA: n[1]}, -rho))
        for (q, k) in T:
            m = axis(q, k)
            nm = 'T%s_%d%d+' % (j, q, k)          # m.Delta <= rhobar
            if want(nm):
                rows.append((nm, {ixB: m[0], iyB: m[1], ixA: -m[0], iyA: -m[1]}, rhobar))
            nm = 'T%s_%d%d-' % (j, q, k)          # -m.Delta <= rhobar
            if want(nm):
                rows.append((nm, {ixB: -m[0], iyB: -m[1], ixA: m[0], iyA: m[1]}, rhobar))
        for (q, k) in N:
            m = axis(q, k)
            nm = 'N%s_%d%d' % (j, q, k)           # -n.Delta <= rhobar
            if want(nm):
                rows.append((nm, {ixB: -m[0], iyB: -m[1], ixA: m[0], iyA: m[1]}, rhobar))
    return rows
