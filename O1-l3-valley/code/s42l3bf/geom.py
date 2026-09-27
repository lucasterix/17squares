"""BRANCH-FREE VARIANT (attempt 3, tex Lemma lem:bisector): every bb/ff link has ONE separation row along the bisector
nbar = u_{psi + r/2} of its two candidate normals, rhs cos(r/2) - 1e-5 (valid in both branches through the transverse cells;
the correction |sin(r/2)| kappa/(2 cos^2(r/2)) is <= 3.1e-6 for |r| <= 0.2 deg, kappa <= sin(0.2 deg)+1e-7); no branches (pp = ()).
Original docstring: g4b-l3-cantrell: geometry of the L3 POCKET NETWORK in tree coordinates (row format of S4.2 geom.py; generic part
copied from ../s42c/geom.py).  Frame: B004 data frame; block squares 0,1,2,3,4,6 at representative theta ~ 49.59 deg
(data -40.41), pocket square 5 at gamma ~ 36.14 deg (treated as a 'block' square: angle in (0, pi/2)); frame squares
8,11,13,14,16.  Links (A -> B, n = + axis):
  L1  0 -> 6   bb  N (0,0)|(6,0)     L7  4 -> 6   bb  N (4,1)|(6,1)
  L2 11 -> 0   bf  N (0,0)           L8 13 -> 4   bf  N (13,1)
  L3  1 -> 3   bb  N (1,1)|(3,1)     L9 11 -> 5   bf  N (5,1)
  L4  6 -> 1   bb  N (6,1)|(1,1)     L10 5 -> 16  bf  N (5,1)
  L5  2 -> 3   bb  N (2,0)|(3,0)     L11 6 -> 14  bf  N (6,0)
  L6 16 -> 2   bf  N (2,0)           L12 14 -> 8  ff  N (14,1)|(8,1)
Tree coordinates p = (t, g, r0, r1, r4, r3, r2, d8, d11, d13, d14, d16): phi6 = t, phi0 = t + r0, phi1 = t + r1,
phi4 = t + r4, phi3 = t + r1 + r3, phi2 = t + r1 + r3 + r2, phi5 = g, phi_q = d_q (frame).
"""
from fractions import Fraction
import itertools
import math
import os as _os
import mpmath as _mp

BLOCK = (0, 1, 2, 3, 4, 6, 5)
FRAME = (8, 11, 13, 14, 16)

LINKS = {
    'L1': (0, 6, 'bb', [(0, 0), (6, 0)], [(0, 1), (6, 1)]),
    'L2': (11, 0, 'bf', [(0, 0)], [(0, 1), (11, 0), (11, 1)]),
    'L3': (1, 3, 'bb', [(1, 1), (3, 1)], [(1, 0), (3, 0)]),
    'L4': (6, 1, 'bb', [(6, 1), (1, 1)], [(6, 0), (1, 0)]),
    'L5': (2, 3, 'bb', [(2, 0), (3, 0)], [(2, 1), (3, 1)]),
    'L6': (16, 2, 'bf', [(2, 0)], [(2, 1), (16, 0), (16, 1)]),
    'L7': (4, 6, 'bb', [(4, 1), (6, 1)], [(4, 0), (6, 0)]),
    'L8': (13, 4, 'bf', [(13, 1)], [(13, 0), (4, 0), (4, 1)]),
    'L9': (11, 5, 'bf', [(5, 1)], [(5, 0), (11, 0), (11, 1)]),
    'L10': (5, 16, 'bf', [(5, 1)], [(5, 0), (16, 0), (16, 1)]),
    'L11': (6, 14, 'bf', [(6, 0)], [(6, 1), (14, 0), (14, 1)]),
    'L12': (14, 8, 'ff', [(14, 1), (8, 1)], [(14, 0), (8, 0)]),
}

SUB = {
    'l3h': dict(squares=(0, 1, 2, 3, 4, 5, 6, 8, 11, 13, 14, 16),
                links=('L1', 'L2', 'L3', 'L4', 'L5', 'L6', 'L7', 'L8', 'L9', 'L10', 'L11', 'L12'),
                params=('t', 'g', 'r0', 'r1', 'r4', 'r3', 'r2', 'd8', 'd11', 'd13', 'd14', 'd16'),
                pp=()),   # branch-free variant: no parallel-pair disjunction
}

TREE = {
    'l3h': {6: {'t': 1}, 0: {'t': 1, 'r0': 1}, 1: {'t': 1, 'r1': 1}, 4: {'t': 1, 'r4': 1}, 3: {'t': 1, 'r1': 1, 'r3': 1},
            2: {'t': 1, 'r1': 1, 'r3': 1, 'r2': 1}, 5: {'g': 1},
            8: {'d8': 1}, 11: {'d11': 1}, 13: {'d13': 1}, 14: {'d14': 1}, 16: {'d16': 1}},
}

W_DEG = Fraction(_os.environ.get('G4B_W', '1/10'))


def _kappa_up(deg):
    _mp.mp.dps = 50
    v = _mp.sin(_mp.mpf(deg.numerator) / deg.denominator * _mp.pi / 180)
    k = Fraction(int(_mp.ceil(v * 10 ** 7)) + 1, 10 ** 7)
    assert _mp.mpf(k.numerator) / k.denominator > v
    return k


# bb relative angles in the tree are |r| <= 2 w for (3,2)... use the maximal relative angle over bb links: r3, r2 <= w each,
# L3 (1->3): phi3 - phi1 = r3; L5 (2->3): phi3 - phi2 = -r2; L1: -r0; L4: r1; L7: t - (t + r4) = -r4  -> all |r| <= w
KAPPA_BB = _kappa_up(W_DEG)
KAPPA_FF = _kappa_up(2 * W_DEG)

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
        out.append(('S%s' % j, 'S'))   # branch-free: one separation row per link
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
            cr = cos(r)
            rhobar = half*(one + cr + (kappa_bb if kind == 'bb' else kappa_ff))
            # bisector row (Lemma lem:bisector): nbar.Delta >= cos(r/2) - 1e-5, nbar = u_{psi_A + r/2} (+ pi/2 if k = 1)
            kk = N[0][1]
            assert N[1][1] == kk and {N[0][0], N[1][0]} == {A, B}
            mid = half*(ang[A] + ang[B])
            cm, sm = cos(mid), sin(mid)
            nbar = (cm, sm) if kk == 0 else (-sm, cm)
            rho_list = [('', cos(half*r) - one/100000)]
        if kind in ('bb', 'ff'):
            n = nbar
        else:
            n = axis(*N[0])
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
