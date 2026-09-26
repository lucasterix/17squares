"""S4.2 (p2-s42-burns) -- PRIMARY implementation: Burns sub-word LPs in tree coordinates.

Row definitions of the relaxed sub-word LPs (pocket = links L1,L6..L11; chain = links L1..L5), generic
over the number type (float for the HiGHS LP, arb for rigorous point values, AD = arb value + gradient
for rigorous derivative enclosures).  See tex/burns_s42.tex, Definition 3.1 (relaxed LP).

Frame: Burns's frame (corner square 3 at the bottom-left, 2-stack 6/8 top-right on the right wall,
strut 9 on 13 at the right wall, 16 in the top row).  Block squares 14,1,4,11,10 at angle ~ b in (0,pi/2),
frame squares 3,6,8,9,13,16 at angle ~ 0.  Signed angles, one fixed frame; never folded per square.
Axis (q,0) = u(phi_q) = (cos phi_q, sin phi_q); axis (q,1) = u(phi_q + pi/2) = (-sin phi_q, cos phi_q).
Link j = (A -> B): Delta = z_B - z_A, rho_j = (1 + om(phi_A - phi_B))/2, om(a) = |cos a| + |sin a|.

Relaxed LP rows (all smooth on the whole domain):
  W  containment  c_q >= om_q/2, c_q <= L - om_q/2  (c in {x,y});
       block q: om_q = cos phi_q + sin phi_q            (phi_q in (0,pi/2));
       frame q: om_q = max_s (cos phi_q + s sin phi_q)  -> two rows, s = +1, -1.
  S  separation along the branch normal n in N_j:  n.Delta >= rho_j;
       bb/ff links: rho = max_s (1 + cos r + s sin r)/2 (r = phi_B - phi_A) -> two rows s = +1, -1;
       bf links:    rho = (1 + cos a + sin a)/2, a = phi_block - phi_frame in (0, pi/2).
  T  transverse cells  +-m.Delta <= rhobar_j  (m in T_j);   N  candidate cells  -n.Delta <= rhobar_j (n in N_j);
       bf links: rhobar = rho (exact);  bb links: rhobar = (1 + cos r + KAPPA_BB)/2 >= rho (KAPPA_BB >= sin w_rel);
       ff links (L5, L10): rhobar = (1 + cos r + KAPPA_FF)/2 >= rho  (KAPPA_FF >= sin(2 w_fr), |r| <= 2 w_fr).
"""
from fractions import Fraction
import itertools
import math

BLOCK = (14, 1, 4, 11, 10)
FRAME = (3, 6, 8, 9, 13, 16)

# name -> (A, B, kind, N candidate normals, T transverse axes); axis = (square, k)
LINKS = {
    'L1': (3, 14, 'bf', [(14, 0)], [(14, 1), (3, 0), (3, 1)]),
    'L2': (14, 1, 'bb', [(14, 0), (1, 0)], [(14, 1), (1, 1)]),
    'L3': (1, 4, 'bb', [(1, 0), (4, 0)], [(1, 1), (4, 1)]),
    'L4': (4, 6, 'bf', [(4, 0)], [(4, 1), (6, 0), (6, 1)]),
    'L5': (6, 8, 'ff', [(6, 1), (8, 1)], [(6, 0), (8, 0)]),
    'L6': (14, 11, 'bb', [(14, 0), (11, 0)], [(14, 1), (11, 1)]),
    'L7': (11, 10, 'bb', [(11, 0), (10, 0)], [(11, 1), (10, 1)]),
    'L8': (4, 10, 'bb', [(4, 1), (10, 1)], [(4, 0), (10, 0)]),
    'L9': (9, 4, 'bf', [(4, 1)], [(4, 0), (9, 0), (9, 1)]),
    'L10': (13, 9, 'ff', [(13, 1), (9, 1)], [(13, 0), (9, 0)]),
    'L11': (10, 16, 'bf', [(16, 1)], [(16, 0), (10, 0), (10, 1)]),
}

SUB = {
    'pocket': dict(squares=(3, 14, 11, 10, 4, 9, 13, 16), links=('L1', 'L6', 'L7', 'L8', 'L9', 'L10', 'L11'),
                   params=('b', 'r6', 'r7', 'r8', 'd3', 'd9', 'd13', 'd16'), pp=('L6', 'L7', 'L8', 'L10')),
    'chain': dict(squares=(3, 14, 1, 4, 6, 8), links=('L1', 'L2', 'L3', 'L4', 'L5'),
                  params=('b', 'r2', 'r3', 'd3', 'd6', 'd8'), pp=('L2', 'L3', 'L5')),
}

# tree coordinates: angle of each square = integer combination of the parameters (r_j = phi_B - phi_A)
TREE = {
    'pocket': {4: {'b': 1}, 10: {'b': 1, 'r8': 1}, 11: {'b': 1, 'r8': 1, 'r7': -1},
               14: {'b': 1, 'r8': 1, 'r7': -1, 'r6': -1},
               3: {'d3': 1}, 9: {'d9': 1}, 13: {'d13': 1}, 16: {'d16': 1}},
    'chain': {4: {'b': 1}, 1: {'b': 1, 'r3': -1}, 14: {'b': 1, 'r3': -1, 'r2': -1},
              3: {'d3': 1}, 6: {'d6': 1}, 8: {'d8': 1}},
}

KAPPA_BB = Fraction(17454, 10**7)     # >= sin(0.1 deg) = 0.00174532836..., cell majorant for bb links
KAPPA_FF = Fraction(34907, 10**7)     # >= sin(0.2 deg) = 0.00349065142..., cell majorant for ff links
import os as _os
if _os.environ.get('S42_KAPPA_BB'):   # only for other windows (negative controls / wider-window runs)
    KAPPA_BB = Fraction(_os.environ['S42_KAPPA_BB'])
    KAPPA_FF = Fraction(_os.environ['S42_KAPPA_FF'])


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
