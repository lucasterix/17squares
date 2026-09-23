#!/usr/bin/env python3
"""derive_exact.py -- Team A wp147-analytic (run 20260923-02).

Exact checks of the auditor's OWN derivations for WP147 audit items 1-5 and 7.
Standard library only; every load-bearing test uses fractions.Fraction or
Python integers.  Nothing from the producer's wp_verify.py is imported.

Polynomial identities are proved by evaluation on product grids:
  LEMMA (grid): a polynomial P(x_1..x_n) with deg_{x_k} P <= d_k that vanishes on
  a product set A_1 x ... x A_n with |A_k| = d_k + 1 is identically zero
  (induction on n: for fixed x_1..x_{n-1} in the grid, the univariate polynomial
  in x_n of degree <= d_n has d_n+1 roots, so every coefficient polynomial
  vanishes on the smaller grid).
Checks marked SANITY are finite samples and are NOT used as proofs.

Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/wp147-analytic/derive_exact.py
Writes derive_exact_out.json next to this file and prints one line per section.
"""
import hashlib
import itertools
import json
import os
import random
import re
import subprocess
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
MASTER = '04b96a7'
PKG = 'research/master/wp-review-20260923'
CERT_SHA = 'b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f'

OUT = {}


def git_show(path):
    return subprocess.run([GIT, '-C', ROOT, 'show', f'{MASTER}:{path}'],
                          check=True, capture_output=True).stdout


def grid_zero(f, degs):
    """Return True iff f vanishes on the product grid {0..d_k}; with the grid
    lemma this proves f == 0 when f is a polynomial with deg_k <= d_k."""
    for pt in itertools.product(*[range(d + 1) for d in degs]):
        if f(*[Fr(v) for v in pt]) != 0:
            return False
    return True


def need(cond, msg):
    if not cond:
        raise SystemExit('CHECK FAILED: ' + msg)


# ---------------------------------------------------------------- basics
def cs(t):
    """cos, sin of theta = 2 atan t (half-angle parametrisation)."""
    t = Fr(t)
    den = 1 + t * t
    return (1 - t * t) / den, 2 * t / den


def Fdef(i, px, py, cx, cy, t):
    """(1+t^2) * ( +-(p-c).u - 1/2 or +-(p-c).v - 1/2 ), from the DEFINITION
    p in S(c,theta) <=> |(p-c).u|<=1/2 and |(p-c).v|<=1/2, u=(cos,sin), v=(-sin,cos)."""
    c, s = cs(t)
    dx, dy = px - cx, py - cy
    du = dx * c + dy * s
    dv = -dx * s + dy * c
    val = {1: du, 2: -du, 3: dv, 4: -dv}[i]
    return (1 + t * t) * (val - Fr(1, 2))


# auditor's own quadratic forms at the auditor's own maximising corners
def q_own(i, px, py, x0, x1, y0, y1, t):
    h = Fr(1, 2)
    if i == 1:   # corner (x0,y0)
        Dx, Dy = px - x0, py - y0
        return -(Dx + h) * t * t + 2 * Dy * t + (Dx - h)
    if i == 2:   # corner (x1,y1)
        Dx, Dy = px - x1, py - y1
        return (Dx - h) * t * t - 2 * Dy * t + (-Dx - h)
    if i == 3:   # corner (x1,y0)
        Dx, Dy = px - x1, py - y0
        return -(Dy + h) * t * t - 2 * Dx * t + (Dy - h)
    Dx, Dy = px - x0, py - y1   # i == 4, corner (x0,y1)
    return (Dy - h) * t * t + 2 * Dx * t + (-Dy - h)


CORNER = {1: ('x0', 'y0'), 2: ('x1', 'y1'), 3: ('x1', 'y0'), 4: ('x0', 'y1')}


def sec_membership():
    res = {}
    # (i) Fdef is the polynomial F_i of WP_THEOREM Lemma surely (multiplied form).
    def Fpoly(i, px, py, cx, cy, t):
        dx, dy = px - cx, py - cy
        h = (1 + t * t) / 2
        return {1: dx * (1 - t * t) + 2 * dy * t - h,
                2: -dx * (1 - t * t) - 2 * dy * t - h,
                3: -2 * dx * t + dy * (1 - t * t) - h,
                4: 2 * dx * t - dy * (1 - t * t) - h}[i]
    for i in range(1, 5):
        need(grid_zero(lambda px, py, cx, cy, t: Fdef(i, px, py, cx, cy, t) - Fpoly(i, px, py, cx, cy, t),
                       [1, 1, 1, 1, 2]), f'F{i} expansion')
    # (ii) partial derivatives in the centre (F affine in c): exact coefficients
    coef = {1: (lambda t: -(1 - t * t), lambda t: -2 * t),
            2: (lambda t: (1 - t * t), lambda t: 2 * t),
            3: (lambda t: 2 * t, lambda t: -(1 - t * t)),
            4: (lambda t: -2 * t, lambda t: (1 - t * t))}
    for i in range(1, 5):
        gx, gy = coef[i]
        need(grid_zero(lambda px, py, cx, cy, t: Fpoly(i, px, py, cx + 1, cy, t) - Fpoly(i, px, py, cx, cy, t) - gx(t),
                       [1, 1, 1, 1, 2]), f'dF{i}/dcx')
        need(grid_zero(lambda px, py, cx, cy, t: Fpoly(i, px, py, cx, cy + 1, t) - Fpoly(i, px, py, cx, cy, t) - gy(t),
                       [1, 1, 1, 1, 2]), f'dF{i}/dcy')
    # sign table on 0<=t<1: 1-t^2>0, 2t>=0  => maximising corner (analytic)
    sign = {1: ('-', '-'), 2: ('+', '+'), 3: ('+', '-'), 4: ('-', '+')}
    for i in range(1, 5):
        want = ('x0' if sign[i][0] == '-' else 'x1', 'y0' if sign[i][1] == '-' else 'y1')
        need(want == CORNER[i], f'corner of F{i}')
    # (iii) corner substitution: q_i(t) = F_i(corner, t)  (vars px,py,x0,x1,y0,y1,t)
    for i in range(1, 5):
        def diff(px, py, x0, x1, y0, y1, t, i=i):
            cx = x0 if CORNER[i][0] == 'x0' else x1
            cy = y0 if CORNER[i][1] == 'y0' else y1
            return q_own(i, px, py, x0, x1, y0, y1, t) - Fpoly(i, px, py, cx, cy, t)
        need(grid_zero(diff, [1, 1, 1, 1, 1, 1, 2]), f'q{i} corner substitution')
    res['F_expansions'] = 'PROVED (grid lemma, degrees (1,1,1,1,2))'
    res['corner_table'] = {f'F{i}': CORNER[i] for i in range(1, 5)}
    res['q_substitution'] = 'PROVED (grid lemma, 7 variables)'
    # (iv) producer coefficient lines agree with the auditor's q_i (text comparison
    #      of the coefficient formulas read from the frozen file, not imported)
    src = git_show(f'{PKG}/inputs/wp_verify.py').decode()
    lines = [l.strip() for l in src.splitlines() if l.strip().startswith('A = ')]
    res['producer_coefficient_lines'] = lines
    expect = ['A = -(DX + H); B = 2 * DY; C = DX - H',
              'A = DX - H; B = -2 * DY; C = -DX - H',
              'A = -(DY + H); B = -2 * DX; C = DY - H',
              'A = DY - H; B = 2 * DX; C = -DY - H']
    need(lines == expect, 'producer coefficient text')
    dxdy = re.findall(r'DX = px - (x[01]); DY = py - (y[01])', src)
    need(dxdy == [CORNER[i] for i in range(1, 5)], 'producer corner choice text')
    res['producer_text_matches_auditor_derivation'] = True
    return res


def qmax_le0_disc(A, B, C, t0, t1):
    """Decision used in the frozen code (re-derived): endpoints <=0 and not
    (A<0, B^2>4AC, vertex strictly inside)."""
    q = lambda t: A * t * t + B * t + C
    if q(t0) > 0 or q(t1) > 0:
        return False
    if A < 0 and B * B > 4 * A * C and t0 < Fr(-B, 1) / (2 * A) < t1:
        return False
    return True


def qmax_le0_value(A, B, C, t0, t1):
    """Independent formulation (no discriminant): the maximum of a real quadratic
    on [t0,t1] is attained at t0, t1 or, if A<0, at the vertex -B/(2A) when it lies
    in the interval; evaluate the exact rational maximum and compare with 0."""
    q = lambda t: A * t * t + B * t + C
    cand = [q(t0), q(t1)]
    if A < 0:
        v = Fr(-B, 1) / (2 * A)
        if t0 <= v <= t1:
            cand.append(q(v))
    return max(cand) <= 0


def sec_quadratic():
    # SANITY: exhaustive small-integer comparison of two exact formulations.
    n = bad = 0
    ts = [Fr(k, 4) for k in range(0, 4)]
    for A in range(-5, 6):
        for B in range(-5, 6):
            for C in range(-5, 6):
                for t0 in ts:
                    for t1 in ts:
                        if t1 < t0:
                            continue
                        n += 1
                        if qmax_le0_disc(Fr(A), Fr(B), Fr(C), t0, t1) != qmax_le0_value(Fr(A), Fr(B), Fr(C), t0, t1):
                            bad += 1
    need(bad == 0, 'quadratic decision mismatch')
    # scaling identity: A a0 + B b0 + C E0 = 2^(2T) (A t^2 + B t + C) at t = t0/2^T
    T = 46
    rnd = random.Random(147)
    for _ in range(2000):
        A_, B_, C_ = (rnd.randrange(-10**20, 10**20) for _ in range(3))
        t0 = rnd.randrange(0, 1697 << 34)
        lhs = A_ * t0 * t0 + B_ * (t0 << T) + C_ * (1 << (2 * T))
        rhs = (1 << (2 * T)) * (A_ * Fr(t0, 1 << T) ** 2 + B_ * Fr(t0, 1 << T) + C_)
        need(lhs == rhs, 'scaling identity')
        TT = 1 << T
        t1 = t0 + rnd.randrange(1, 1 << 30)
        if A_ < 0:
            code = 2 * (-A_) * t0 < B_ * TT < 2 * (-A_) * t1
            real = Fr(t0, TT) < Fr(-B_, 2 * A_) < Fr(t1, TT)
            need(code == real, 'vertex-interior scaling')
    return {'cases_compared': n, 'mismatches': bad,
            'label': 'SANITY (finite); the equivalence itself is proved analytically in REPORT section 4',
            'scaling': 'identity is exact algebra; 2000 random exact spot checks passed'}


def r_of(t):
    t = Fr(t)
    return (1 - t * t + 2 * t) / (2 * (1 + t * t))


def sec_clip():
    res = {}
    # derivative numerator identity N'D - N D' = 2(1-2t-t^2)
    f = lambda t: (-2 * t + 2) * (1 + t * t) - (1 - t * t + 2 * t) * (2 * t) - 2 * (1 - 2 * t - t * t)
    need(grid_zero(f, [3]), "r' numerator")
    res['r_derivative'] = "PROVED: d/dt[(1-t^2+2t)/(1+t^2)] = 2(1-2t-t^2)/(1+t^2)^2; >=0 iff (t+1)^2<=2"
    # min vertex coordinate identity, cos,sin>=0 (SANITY grid of t, exact)
    for k in range(0, 100):
        t = Fr(k, 100)
        c, s = cs(t)
        xs = [a * c - b * s for a in (Fr(-1, 2), Fr(1, 2)) for b in (Fr(-1, 2), Fr(1, 2))]
        ys = [a * s + b * c for a in (Fr(-1, 2), Fr(1, 2)) for b in (Fr(-1, 2), Fr(1, 2))]
        need(min(xs) == -(c + s) / 2 and min(ys) == -(c + s) / 2 and r_of(t) == (c + s) / 2, 'vertex min')
        need(max(xs) == (c + s) / 2 and max(ys) == (c + s) / 2, 'vertex max')
    # TM facts
    TM = Fr(1697, 4096)
    need((TM + 1) ** 2 > 2 and TM < 1, 'TM')
    res['TM'] = {'TM': '1697/4096', 'TM>sqrt2-1': True, 'TM<1': True,
                 '(TM+1)^2-2': str((TM + 1) ** 2 - 2)}
    # floor direction of the dyadic clip (auditor's derivation): R = floor(2^S r(t0)) <= 2^S r(t0)
    S = 14 + 34
    rnd = random.Random(7)
    for _ in range(500):
        t0 = rnd.randrange(0, 1697 << 34)
        R = (2 ** S * r_of(Fr(t0, 1 << 46))).__floor__()
        need(Fr(R, 2 ** S) <= r_of(Fr(t0, 1 << 46)) < Fr(R + 1, 2 ** S), 'floor')
    # PRESENTATION OBJECTION (master's): beyond sqrt2-1 the clip removes ADMISSIBLE
    # (not required) placements.  Exact example.
    t0 = Fr(13575, 32768)        # sqrt2-1 < t0 < TM
    need((t0 + 1) ** 2 > 2 and t0 < TM, 't0 range')
    rT = r_of(TM)
    R = (2 ** S * r_of(t0)).__floor__()
    Lp = Fr(147, 32)
    # S(c,2atan TM) in [0,L']^2 iff r(TM) <= c_x,c_y <= L'-r(TM) (vertex extremes, cos,sin>=0)
    cx = cy = rT
    admissible = (rT <= cx <= Lp - rT) and (rT <= cy <= Lp - rT) and cx <= Lp / 2
    clipped_away = rT < Fr(R, 2 ** S)
    need(admissible and clipped_away, 'clip example')
    res['clip_beyond_sqrt2m1_example'] = {
        'box_t_interval': ['13575/32768', '1697/4096'], 'placement_centre': 'r(TM)*(1,1)',
        'placement_tau': '1697/4096', 'admissible_at_147/32': True,
        'clipped_away_by_floor_r(t0)_at_scale_2^48': True,
        'r(t0)-r(TM)': float(r_of(t0) - rT),
        'meaning': 'refutes the literal words "every admissible placement of the box stays in the clipped box" '
                   '(WP_THEOREM (B), Prop. proof) for tau>sqrt2-1 only; required placements (tau<=sqrt2-1) are kept.'}
    return res


def sec_d4():
    mats = []
    for perm in ((0, 1), (1, 0)):
        for sx in (1, -1):
            for sy in (1, -1):
                M = [[0, 0], [0, 0]]
                M[0][perm[0]] = sx
                M[1][perm[1]] = sy
                mats.append(M)
    need(len(mats) == 8, '8 signed permutations')

    def mul(X, Y):
        return [[sum(X[i][k] * Y[k][j] for k in range(2)) for j in range(2)] for i in range(2)]

    def R(t):
        c, s = cs(t)
        return [[c, -s], [s, c]]

    for M in mats:
        det = M[0][0] * M[1][1] - M[0][1] * M[1][0]
        MT = [[M[j][i] for j in range(2)] for i in range(2)]   # inverse = transpose
        # (1+t^2) * entries are polynomials of degree <= 2 in t: 3 points prove it
        for i in range(2):
            for j in range(2):
                f = lambda t, i=i, j=j: (1 + t * t) * (mul(mul(M, R(t)), MT)[i][j] - R(det * t)[i][j])
                need(grid_zero(f, [2]), 'conjugation')
        verts = {(Fr(a, 2), Fr(b, 2)) for a in (-1, 1) for b in (-1, 1)}
        img = {(M[0][0] * x + M[0][1] * y, M[1][0] * x + M[1][1] * y) for (x, y) in verts}
        need(img == verts, 'AQ=Q')
    # group generated by s1:(x,y)->(L-x,y), s2:(x,y)->(y,x) as affine maps
    L = Fr(147, 32)
    s1 = ((-1, 0, 0, 1), (L, 0))
    s2 = ((0, 1, 1, 0), (0, 0))

    def comp(g, h):   # g o h
        (a, b, c, d), (e, f) = g
        (a2, b2, c2, d2), (e2, f2) = h
        return ((a * a2 + b * c2, a * b2 + b * d2, c * a2 + d * c2, c * b2 + d * d2),
                (a * e2 + b * f2 + e, c * e2 + d * f2 + f))
    grp = {((1, 0, 0, 1), (0, 0))}
    while True:
        new = grp | {comp(g, s) for g in grp for s in (s1, s2)}
        if new == grp:
            break
        grp = new
    need(len(grp) == 8, 'group order 8')
    box = {(Fr(0), Fr(0)), (L, Fr(0)), (Fr(0), L), (L, L)}
    for (a, b, c, d), (e, f) in grp:
        need({(a * x + b * y + e, c * x + d * y + f) for (x, y) in box} == box, 'container invariant')

    # SANITY: the reduction algorithm on exact rational placements
    rnd = random.Random(17)

    def square_vertices(cx, cy, t):
        c, s = cs(t)
        return frozenset((cx + a * c - b * s, cy + a * s + b * c)
                         for a in (Fr(-1, 2), Fr(1, 2)) for b in (Fr(-1, 2), Fr(1, 2)))

    def reduce(cx, cy, t):
        # returns affine map g (as function) and reduced placement
        ops = []
        if cx > L / 2:
            cx, t = L - cx, -t; ops.append('s1')
        if cy > L / 2:
            cy, t = L - cy, -t; ops.append('sy')
        # angle 2atan t mod pi/2 into [-pi/4,pi/4]: t -> (t+1)/(1-t) adds pi/2 ... use
        # t in [-(sqrt2-1), sqrt2-1] test (t+1)^2 <= 2 and (1-t)^2 <= 2
        for _ in range(8):
            if (t + 1) ** 2 <= 2 and (1 - t) ** 2 <= 2:
                break
            if t > 0:
                t = (t - 1) / (1 + t)     # subtract pi/2
            else:
                t = (t + 1) / (1 - t)     # add pi/2
        if t < 0:
            cx, cy, t = cy, cx, -t; ops.append('s2')
        return ops, (cx, cy, t)

    def apply(ops, pts):
        out = set(pts)
        for op in ops:
            if op == 's1':
                out = {(L - x, y) for (x, y) in out}
            elif op == 'sy':
                out = {(x, L - y) for (x, y) in out}
            else:
                out = {(y, x) for (x, y) in out}
        return frozenset(out)
    for _ in range(3000):
        cx = Fr(rnd.randrange(1, 4592), 1000)
        cy = Fr(rnd.randrange(1, 4592), 1000)
        t = Fr(rnd.randrange(-3000, 3000), 1000)
        if abs(t) >= 1 and rnd.random() < 0.5:
            t = Fr(rnd.randrange(-999, 999), 1000)
        if 1 - t * t == 0:
            continue
        ops, (a, b, u) = reduce(cx, cy, t)
        need(0 <= a <= L / 2 and 0 <= b <= L / 2 and 0 <= u and (u + 1) ** 2 <= 2, 'reduced range')
        need(apply(ops, square_vertices(cx, cy, t)) == square_vertices(a, b, u), 'reduced image')
    return {'conjugation': 'PROVED: A R_theta A^-1 = R_(det A theta) for all 8 signed permutations (grid lemma)',
            'AQ=Q': True, 'group_order': 8, 'container_invariant': True,
            'reduction_sanity': '3000 exact rational placements: g(S) equals the reduced square (SANITY)'}


def sec_counters():
    rep = json.loads(git_show(f'{PKG}/default_replay.json'))
    cli = json.loads(git_show(f'{PKG}/cli_objection.json'))
    nodes, closed, empty, fails, top = rep['nodes'], rep['closed'], rep['empty'], rep['failures'], rep['top_level_boxes']
    # identity (frozen solve_task): per consumed task nodes_i = 2(C_i+E_i+F_i) + Rem_i - 1
    r_minus_rem = 2 * (closed + empty + fails) - nodes
    need(r_minus_rem == top == 2048 and fails == 0, 'default counters')
    out = {'default_run': {'nodes': nodes, 'closed': closed, 'empty': empty, 'failures': fails,
                           'R_minus_Rem': r_minus_rem, 'top_level_boxes': top,
                           'conclusion': 'R=2048 consumed tasks and Rem=0 unpopped boxes (R<=2048, Rem>=0)'}}
    for c in cli['cases']:
        m = re.search(r'top-level boxes (\d+), nodes (\d+), closed (\d+), empty\(inadmissible\) (\d+), failures (\d+)', c['stdout'])
        tb, nd, cl, em, fa = map(int, m.groups())
        out[' '.join(c['options'])] = {'top_level_boxes': tb, 'R_minus_Rem': 2 * (cl + em + fa) - nd,
                                        'complete': (2 * (cl + em + fa) - nd) == tb and tb > 0}
    need(out['--maxfail 0']['R_minus_Rem'] == 1 and not out['--maxfail 0']['complete'], 'maxfail counters')
    return out


INT_RE = re.compile(r'^(0|[1-9][0-9]*)$')


def sec_certificate():
    raw = git_show(f'{PKG}/inputs/WP_L1176_256.txt')
    sha = hashlib.sha256(raw).hexdigest()
    need(sha == CERT_SHA, 'certificate sha256')
    toks = raw.decode('ascii').split()
    need(all(INT_RE.match(x) for x in toks), 'canonical nonnegative decimal tokens')
    v = list(map(int, toks))
    K, Lint, W0, n = v[:4]
    need(len(v) == 4 + 3 * n, 'token count')
    pts = [tuple(v[4 + 3 * i: 7 + 3 * i]) for i in range(n)]
    need(Fr(Lint, 2 ** K) == Fr(147, 32), 'side 147/32')
    need(W0 >= 1 and all(w >= 1 for (_, _, w) in pts), 'weights')
    need(all(0 <= x <= Lint and 0 <= y <= Lint for (x, y, _) in pts), 'inside')
    d = {}
    for (x, y, w) in pts:
        need((x, y) not in d, 'distinct')
        d[(x, y)] = w
    # full D4 orbit invariance (all 8 maps, not only generators)
    maps = [lambda x, y: (x, y), lambda x, y: (Lint - x, y), lambda x, y: (x, Lint - y),
            lambda x, y: (Lint - x, Lint - y), lambda x, y: (y, x), lambda x, y: (Lint - y, x),
            lambda x, y: (y, Lint - x), lambda x, y: (Lint - y, Lint - x)]
    for (x, y), w in d.items():
        for g in maps:
            need(d.get(g(x, y)) == w, 'D4 invariance')
    tot = sum(d.values())
    need(tot == 16973646912 and tot < 17 * W0, 'total weight')
    orbit_sizes = {}
    seen = set()
    for p in d:
        if p in seen:
            continue
        orb = {g(*p) for g in maps}
        seen |= orb
        orbit_sizes[len(orb)] = orbit_sizes.get(len(orb), 0) + 1
    return {'sha256': sha, 'K': K, 'Lint': Lint, 'Lprime': '147/32', 'W0': W0, 'n': n,
            'total_weight': tot, 'slack': 17 * W0 - tot, 'min_w': min(d.values()), 'max_w': max(d.values()),
            'D4_orbits_by_size': orbit_sizes,
            'negative_control': 'L\'=147/32 < U~4.67553 < V=11689/2500: E1 and the Team B rational packings at V are '
                                'not excluded (the claim only concerns L<147/32).'}


def main():
    OUT['membership'] = sec_membership(); print('membership/corners/quadratics: PROVED identities')
    OUT['quadratic_decision'] = sec_quadratic(); print('quadratic decision: sanity', OUT['quadratic_decision']['cases_compared'], 'cases, 0 mismatches')
    OUT['clip'] = sec_clip(); print('clip: r monotone on [0,sqrt2-1]; floor direction; example beyond sqrt2-1 clipped (presentation only)')
    OUT['d4'] = sec_d4(); print('D4: conjugation identities PROVED; group order 8; reduction sanity OK')
    OUT['counters'] = sec_counters(); print('counters: default run R-Rem =', OUT['counters']['default_run']['R_minus_Rem'],
                                            '; maxfail 0 run R-Rem =', OUT['counters']['--maxfail 0']['R_minus_Rem'])
    OUT['certificate'] = sec_certificate(); print('certificate integers: PASS', OUT['certificate']['sha256'][:16],
                                                  'total', OUT['certificate']['total_weight'])
    with open(os.path.join(HERE, 'derive_exact_out.json'), 'w') as f:
        json.dump(OUT, f, indent=1, sort_keys=True, default=str)
        f.write('\n')
    print('ALL DERIVATION CHECKS PASSED')


if __name__ == '__main__':
    main()
