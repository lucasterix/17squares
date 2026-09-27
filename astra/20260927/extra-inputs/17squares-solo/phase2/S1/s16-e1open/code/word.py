"""p2-s16-e1open -- E1 word: squares, links, forcing cells, tree coordinates, LP rows (generic number type).

Frame: E1's D4 normal form (SOLUTION_20260922_2045.tex): 2-stack 2/6 bottom-left on the left wall, chain corner
square 14 top-right.  Signed ccw angles, one fixed frame, never folded per square.
Square q: Q(z_q, phi_q) = {z_q + a u_q + b v_q : |a|,|b| <= 1/2}, u_q = (cos phi_q, sin phi_q), v_q = (-sin phi_q, cos phi_q).
Signed axis (q, k, s): s*u_q (k=0) or s*v_q (k=1).
Link j = (A -> B): Delta_j = z_B - z_A, rho_j = (1 + om(phi_A - phi_B))/2, om(a) = |cos a| + |sin a|.
  N_j: candidate separating normals (signed axes; n.Delta >= rho_j realised for one of them),
  T_j: the other axes of A and B (unsigned).
Kinds: 'bb' block-block parallel pair, 'ff' frame-frame parallel pair, 'bf' block-frame single normal,
       'pf' pocket(7)-frame single normal, 'pb' block(8)-pocket(7) single normal (a = phi8 - phi7 of either sign).
The 19 links are E1's contacts (work/probe-local-e1/contacts.json) without the rattler 9 and without the
corner-corner point contact 12|16.
"""
import itertools
from fractions import Fraction

BLOCK = (0, 3, 4, 5, 8, 13)
FRAME = (1, 2, 6, 10, 11, 12, 14, 15, 16)
POCKET = (7,)
SQUARES = (0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 16)

# name -> (A, B, kind, N (signed axes), T (axes))
LINKS = {
    # block-block (parallel pairs): two candidate normals
    'b38':   (3, 8, 'bb', [(3, 0, 1), (8, 0, 1)], [(3, 1), (8, 1)]),
    'b80':   (8, 0, 'bb', [(8, 0, 1), (0, 0, 1)], [(8, 1), (0, 1)]),
    'b313':  (3, 13, 'bb', [(3, 1, -1), (13, 1, -1)], [(3, 0), (13, 0)]),
    'b48':   (4, 8, 'bb', [(4, 1, 1), (8, 1, 1)], [(4, 0), (8, 0)]),
    'b05':   (0, 5, 'bb', [(0, 1, -1), (5, 1, -1)], [(0, 0), (5, 0)]),
    # frame-frame parallel pairs
    'f26':   (2, 6, 'ff', [(2, 1, 1), (6, 1, 1)], [(2, 0), (6, 0)]),
    'f1112': (11, 12, 'ff', [(11, 0, -1), (12, 0, -1)], [(11, 1), (12, 1)]),
    'f1116': (11, 16, 'ff', [(11, 1, 1), (16, 1, 1)], [(11, 0), (16, 0)]),
    # block-frame, vertex of the frame square on a face of the block square (or 5's vertex on 16's top)
    'x36':   (3, 6, 'bf', [(3, 0, -1)], [(3, 1), (6, 0), (6, 1)]),      # corner (1,2) of 6 on -u face of 3 (chain start)
    'x014':  (0, 14, 'bf', [(0, 0, 1)], [(0, 1), (14, 0), (14, 1)]),    # corner (L-1,L-1) of 14 on +u face of 0 (chain end)
    'x315':  (3, 15, 'bf', [(3, 1, 1)], [(3, 0), (15, 0), (15, 1)]),    # slider 15 on +v face of 3
    'x010':  (0, 10, 'bf', [(0, 1, 1)], [(0, 0), (10, 0), (10, 1)]),    # slider 10 on +v face of 0
    'x1312': (13, 12, 'bf', [(13, 1, -1)], [(13, 0), (12, 0), (12, 1)]),  # strut 13 on corner K12 of 12
    'x416':  (4, 16, 'bf', [(4, 1, -1)], [(4, 0), (16, 0), (16, 1)]),   # strut 4 on corner K16 of 16
    'x165':  (16, 5, 'bf', [(16, 1, 1)], [(16, 0), (5, 0), (5, 1)]),    # strut 5: vertex on top face of 16
    # pocket square 7
    'p71':   (7, 1, 'pf', [(7, 1, 1)], [(7, 0), (1, 0), (1, 1)]),       # corner of 1 on +v face of 7
    'p710':  (7, 10, 'pf', [(7, 0, 1)], [(7, 1), (10, 0), (10, 1)]),   # corner of 10 on +u face of 7
    'p715':  (7, 15, 'pf', [(7, 0, -1)], [(7, 1), (15, 0), (15, 1)]),  # corner of 15 on -u face of 7
    'p87':   (8, 7, 'pb', [(8, 1, 1)], [(8, 0), (7, 0), (7, 1)]),       # vertex of 7 on +v face of 8
}
PP = ('b38', 'b80', 'b313', 'b48', 'b05', 'f26', 'f1112', 'f1116')   # parallel pairs (branching)

# tree coordinates.  params: th (= phi8, hub), rel. block angles r_j = phi_B - phi_A across the five bb links,
# frame tilts d_q (absolute), phi7 (absolute).  angle(q) = sum coef * param.
PARAMS = ('th', 'r38', 'r80', 'r313', 'r48', 'r05',
          'd1', 'd2', 'd6', 'd10', 'd11', 'd12', 'd14', 'd15', 'd16', 'p7')
TREE = {8: {'th': 1}, 3: {'th': 1, 'r38': -1}, 0: {'th': 1, 'r80': 1}, 4: {'th': 1, 'r48': -1},
        13: {'th': 1, 'r38': -1, 'r313': 1}, 5: {'th': 1, 'r80': 1, 'r05': 1},
        1: {'d1': 1}, 2: {'d2': 1}, 6: {'d6': 1}, 10: {'d10': 1}, 11: {'d11': 1}, 12: {'d12': 1},
        14: {'d14': 1}, 15: {'d15': 1}, 16: {'d16': 1}, 7: {'p7': 1}}


def angles_from_params(p):
    out = {}
    for q, comb in TREE.items():
        v = None
        for name, c in comb.items():
            t = p[name] if c == 1 else -p[name]
            v = t if v is None else v + t
        out[q] = v
    return out


# relative angles r_j = phi_B - phi_A and mean angles (phi_A + phi_B)/2 of the parallel pairs, written directly in the
# tree coordinates (each coordinate appears once -> exact interval ranges)
REL = {'b38': {'r38': 1}, 'b80': {'r80': 1}, 'b313': {'r313': 1}, 'b48': {'r48': 1}, 'b05': {'r05': 1},
       'f26': {'d6': 1, 'd2': -1}, 'f1112': {'d12': 1, 'd11': -1}, 'f1116': {'d16': 1, 'd11': -1}}
MEAN = {'b38': {'th': 1, 'r38': -0.5}, 'b80': {'th': 1, 'r80': 0.5}, 'b05': {'th': 1, 'r80': 1, 'r05': 0.5},
        'f26': {'d2': 0.5, 'd6': 0.5}, 'f1112': {'d11': 0.5, 'd12': 0.5}, 'f1116': {'d11': 0.5, 'd16': 0.5}}


def lin_expr(comb, p, half):
    v = None
    for name, c in comb.items():
        t = p[name] if c == 1 else (-p[name] if c == -1 else (p[name]*half if c == 0.5 else -(p[name]*half)))
        v = t if v is None else v + t
    return v


def var_index(squares=SQUARES):
    idx = {}
    for k, q in enumerate(squares):
        idx[(q, 'x')] = 2*k
        idx[(q, 'y')] = 2*k + 1
    idx['L'] = 2*len(squares)
    return idx


NVARS = 2*len(SQUARES) + 1


def branches(pp=PP):
    return [dict(zip(pp, bits)) for bits in itertools.product((0, 1), repeat=len(pp))]


def build_rows(branch, ang, cos, sin, half, one, kappa=None, links=None, squares=SQUARES, wanted=None,
               vmode='exact', merge=(), absf=abs, params=None):
    """Rows of the relaxed word LP  a_i . zeta <= r_i,  r_i = rs_i + vc_i * |sin(va_i)|  (V part separated).
    Returns list of (name, {var: coef}, rs, vc, va); vc in {0, +1/2, -1/2}; va an angle (number type) or None.
    Row types: W containment, S separation, T transverse cell, N candidate cell, M merged separation.
    - containment: block squares and 7: om = cos + sin (angles in (0, pi/2)); frame: om = cos d + |sin d|.
    - bb/ff pair j NOT in merge: separation along the branch normal, rho = (1 + cos r)/2 + |sin r|/2;
      cells T, N with the exact rho (V part +|sin r|/2).
    - bb/ff pair j in merge: ONE row along the bisector n_m of the two candidate normals:
      n_m . Delta >= cos r / cos(r/2)   (valid in both branches given the exact T cells; smooth), plus T, N cells.
    - bf/pf/pb: smooth exact rho.
    vmode='relaxed' drops every V part (vc -> 0; used only for FLOAT loss-rate studies)."""
    if links is None:
        links = tuple(LINKS)
    vi = var_index(squares)
    iL = vi['L']
    cs = {q: (cos(ang[q]), sin(ang[q])) for q in squares}
    V = (vmode == 'exact')

    def axis(q, k, s=1):
        c, sn = cs[q]
        a = (c, sn) if k == 0 else (-sn, c)
        return a if s == 1 else (-a[0], -a[1])

    rows = []

    def add(nm, co, rs, vc=0, va=None):
        if wanted is None or nm in wanted:
            if not V:
                vc, va = 0, None
            rows.append((nm, co, rs, vc, va))

    for q in squares:
        c, s = cs[q]
        for coord in ('x', 'y'):
            iv = vi[(q, coord)]
            if q in FRAME:
                add('W%d%slo' % (q, coord), {iv: -one}, -half*c, -half, ang[q])
                add('W%d%shi' % (q, coord), {iv: one, iL: -one}, -half*c, -half, ang[q])
            else:
                add('W%d%slo' % (q, coord), {iv: -one}, -half*(c + s))
                add('W%d%shi' % (q, coord), {iv: one, iL: -one}, -half*(c + s))
    for j in links:
        A, B, kind, N, T = LINKS[j]
        ixA, iyA, ixB, iyB = vi[(A, 'x')], vi[(A, 'y')], vi[(B, 'x')], vi[(B, 'y')]

        def dotrow(m):   # m . Delta  as coefficients
            return {ixB: m[0], iyB: m[1], ixA: -m[0], iyA: -m[1]}

        def negrow(m):
            return {ixB: -m[0], iyB: -m[1], ixA: m[0], iyA: m[1]}
        if kind in ('bb', 'ff'):
            r = lin_expr(REL[j], params, half) if params is not None else ang[B] - ang[A]
            cr = cos(r)
            rs_rho, vc_rho, va_rho = half*(one + cr), half, r
            if j in merge:
                # bisector normal: angle of candidate normal of A plus r/2 (both candidates are the same signed axis
                # index of A and B, so their angles differ by exactly r)
                (qa, ka, sa) = N[0]
                ha = r*half
                ch = cos(ha)
                if params is not None:
                    am = lin_expr(MEAN[j], params, half)          # (phi_A + phi_B)/2
                    ua = (cos(am), sin(am))
                else:
                    cA, sA = cs[qa]
                    sh = sin(ha)
                    ua = (cA*ch - sA*sh, sA*ch + cA*sh)             # u_qa rotated by +r/2
                n = ua if ka == 0 else (-ua[1], ua[0])
                if sa == -1:
                    n = (-n[0], -n[1])
                add('M%s' % j, negrow(n), -(cr/ch))
            else:
                n = axis(*N[branch.get(j, 0)])
                add('S%s' % j, negrow(n), -rs_rho, -vc_rho, va_rho)
            for (q, k) in T:
                m = axis(q, k)
                add('T%s_%d%d+' % (j, q, k), dotrow(m), rs_rho, vc_rho, va_rho)
                add('T%s_%d%d-' % (j, q, k), negrow(m), rs_rho, vc_rho, va_rho)
            for (q, k, s) in N:
                m = axis(q, k, s)
                add('N%s_%d%d%s' % (j, q, k, '+' if s == 1 else '-'), negrow(m), rs_rho, vc_rho, va_rho)
        else:
            n = axis(*N[0])
            if kind == 'pb':
                # a = phi8 - phi7 may have either sign on the domain: rho = (1 + cos a)/2 + |sin a|/2 (V part)
                a = (params['th'] - params['p7']) if params is not None else ang[8] - ang[7]
                rs_rho, vc_rho, va_rho = half*(one + cos(a)), half, a
                add('S%s' % j, negrow(n), -rs_rho, -vc_rho, va_rho)
                for (q, k) in T:
                    m = axis(q, k)
                    add('T%s_%d%d+' % (j, q, k), dotrow(m), rs_rho, vc_rho, va_rho)
                    add('T%s_%d%d-' % (j, q, k), negrow(m), rs_rho, vc_rho, va_rho)
                for (q, k, s) in N:
                    m = axis(q, k, s)
                    add('N%s_%d%d%s' % (j, q, k, '+' if s == 1 else '-'), negrow(m), rs_rho, vc_rho, va_rho)
                continue
            if kind == 'bf':
                blk, frm = (A, B) if A in BLOCK else (B, A)
                a = ang[blk] - ang[frm]
            else:  # 'pf'
                a = ang[7] - ang[B if A == 7 else A]
            rho = half*(one + cos(a) + sin(a))
            add('S%s' % j, negrow(n), -rho)
            for (q, k) in T:
                m = axis(q, k)
                add('T%s_%d%d+' % (j, q, k), dotrow(m), rho)
                add('T%s_%d%d-' % (j, q, k), negrow(m), rho)
            for (q, k, s) in N:
                m = axis(q, k, s)
                add('N%s_%d%d%s' % (j, q, k, '+' if s == 1 else '-'), negrow(m), rho)
    return rows
