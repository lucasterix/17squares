"""bit-audit-check: independent spot-check of the reduction-hypothesis bit sizes
of BIT_COMPLEXITY.tex (item 1 of the Team B bit-audit, B-20260924-010 rev 5).

Non-author code. Written from the text of ROTATION_ARCS.tex Thm 8
(`thm:quartic`, 7779d0f, sha256 bcaef021...), NOT from the bit-audit scripts
and NOT from solver.py. Stdlib only, exact integers / Fractions, explicit
raises (no assert statements), so `python -O` would not disable any check;
still, never run it with -O.

Replay:  python own_bitsize_check.py
Expected last line: OWN_BITSIZE_CHECK PASS

What is checked (all exact):
 A. Symbolic, every row kind, every sector sign pattern, every ordered
    nonparallel line pair and every test row (walls + 3 obstacle roles):
    Cramer numerator num = det*slack is divisible by W = 1+q^2, the quotient
    P4 has q-degree <= 4, and the integral form M*prod d_s^delta_s*P4 has
    every coefficient of bit length <= alpha*B + beta; we check
    alpha <= 16 and alpha+beta <= 22 (i.e. <= 16B+6 for all B >= 1).
    Same for det (<= 4B+2) and the Cramer numerators nx, ny (<= 11B+5).
 A'. The same after identifying obstacle roles (2=1, 3=1, 3=2, 2=3=1),
    computed explicitly by substitution (no appeal to the merge argument).
 B. For mixed pairs, P4 equals +/-(8 W^2) times the paper's forms (3), (4)
    and the affine comparison, with the sign fixed by the pair order.
 C. Numerical instances: random and extreme B-bit inputs, B in {1,3,8,32,64};
    the integral form is computed and its bit length checked.
 D. Sector endpoint s/(1+c) sizes; the explicit separation constant C=1625.
 E. W1 counterexample of ca2dd00 (preserved finding) recomputed.
 F. Mixed determinants and support-sign quantities vanish inside the chart
    (0,1) only at the obstacle's split point (random exact rational frames).
"""
from fractions import Fraction as Fr
from math import gcd
import json, random, sys, time

T0 = time.time()

# ---------------------------------------------------------------- polynomials
# Monomial key: 18 exponents packed in bytes (8 bits each), little endian.
# var 0 = q, 1 = A (moving side a), 2 = L, role r=1,2,3: X,Y,K,C,S at
# 3+5(r-1)+0..4.  Coefficients are Python ints (rows are scaled by 2).
NV = 18
NAMES = ['q', 'A', 'L'] + [s + str(r) for r in (1, 2, 3) for s in 'XYKCS']


def var(i, c=1):
    return {1 << (8 * i): c}


def const(c):
    return {0: c} if c else {}


def add(p, r, s=1):
    out = dict(p)
    for k, c in r.items():
        v = out.get(k, 0) + s * c
        if v:
            out[k] = v
        else:
            out.pop(k, None)
    return out


def sub(p, r):
    return add(p, r, -1)


def scal(p, c):
    return {k: c * v for k, v in p.items()} if c else {}


def mul(p, r):
    out = {}
    for k1, c1 in p.items():
        for k2, c2 in r.items():
            k = k1 + k2
            v = out.get(k, 0) + c1 * c2
            if v:
                out[k] = v
            else:
                out.pop(k, None)
    return out


def exps(k):
    return k.to_bytes(NV, 'little')


def maxexp(p):
    if not p:
        return bytes(NV)
    return bytes(max(col) for col in zip(*[exps(k) for k in p]))


def guard(p):
    # no digit may reach 128, so packed addition never carries
    if p and max(maxexp(p)) >= 100:
        raise RuntimeError('exponent overflow risk')


q = var(0)
W = add(const(1), mul(q, q))            # 1+q^2
U = (sub(const(1), mul(q, q)), scal(q, 2))   # W*u(theta)
V = (scal(q, -2), sub(const(1), mul(q, q)))  # W*v(theta), v = J u
A = var(1)
Lv = var(2)


def J(vec):
    return (scal(vec[1], -1), vec[0])


def dot(n, z):
    return add(mul(n[0], z[0]), mul(n[1], z[1]))


def neg(vec):
    return (scal(vec[0], -1), scal(vec[1], -1))


def divW(p):
    """Exact division by 1+q^2. Returns quotient; raises on nonzero remainder."""
    byq = {}
    for k, c in p.items():
        byq.setdefault(k & 0xFF, {})[k - (k & 0xFF)] = c
    if not byq:
        return {}
    n = max(byq)
    Q = {}
    for j in range(n, 1, -1):          # Q_{j-2} = c_j - Q_j
        Q[j - 2] = sub(byq.get(j, {}), Q.get(j, {}))
    r1 = sub(byq.get(1, {}), Q.get(1, {}))
    r0 = sub(byq.get(0, {}), Q.get(0, {}))
    if r1 or r0:
        raise RuntimeError('num not divisible by 1+q^2')
    out = {}
    for j, cj in Q.items():
        for k, c in cj.items():
            out[k + j] = c
    return out


def qdeg(p):
    return max((k & 0xFF) for k in p) if p else -1


def content(p):
    g = 0
    for c in p.values():
        g = gcd(g, c)
    return g


def alpha_beta(p, scale):
    """p = scale * P_true with integer coefficients. Returns (alpha, beta) for
    the integral form M*prod d_s^delta_s*P_true, M = lcm of the denominators of
    P_true, as in the audit: |coeff| < l1 * 2^(alpha B) <= 2^(alpha B + beta)."""
    if not p:
        return 0, 0, None
    g = gcd(content(p), scale)        # M*P_true = p / g (scale is a power of 2)
    me = maxexp(p)
    alpha = sum(me[1:])
    l1 = {}
    for k, c in p.items():
        if c % g:
            raise RuntimeError('normalisation not integral')
        l1[k & 0xFF] = l1.get(k & 0xFF, 0) + abs(c // g)
    L1 = max(l1.values())
    beta = (L1 - 1).bit_length()      # least beta with L1 <= 2^beta
    return alpha, beta, me


# ------------------------------------------------------------------- rows
# Paper (Thm 8): obstacle-owned n: n.x <= n.b - k/2 - h_{R_theta,a}(n),
# moving-owned n(theta): n.x <= n.b - a/2 - h_{u,k}(n); four walls.
# h_{u,a}(n) = a(|n.u| + |n.Ju|)/2; on a sector the |.| signs are constants
# eps1, eps2 in {+1,-1}, all four patterns enumerated. Every row is
# multiplied by 2W (W = 1+q^2) to become integral in q.
# Row record: (label, cls, N=(Nx,Ny), T, role, extra)
#   cls 'F': fixed normal; extra = ('F', n) with n the unscaled normal
#   cls 'R': rotating normal; extra = ('R', Nq) with Nq in {U,V,-U,-V}
#   normal id used for caching the normal-dependent product.


def wall_rows():
    rows = []
    width = add(sub(const(1), mul(q, q)), scal(q, 2))   # W*(cos+sin)
    for lab, n, b in (('left', (-1, 0), None), ('right', (1, 0), Lv),
                      ('bottom', (0, -1), None), ('top', (0, 1), Lv)):
        nn = (const(n[0]), const(n[1]))
        N = (scal(W, 2 * n[0]), scal(W, 2 * n[1]))
        T = scal(mul(A, width), -1)
        if b is not None:
            T = add(T, scal(mul(W, b), 2))
        rows.append(('wall_' + lab, 'F', N, T, 0, ('F', nn), 'wall_' + lab))
    return rows


def role_rows(r):
    base = 3 + 5 * (r - 1)
    X, Y, K, C, S = (var(base + i) for i in range(5))
    b = (X, Y)
    e1 = (C, S)
    e2 = (scal(S, -1), C)
    rows = []
    for ename, e in (('u', e1), ('Ju', e2)):
        for sg in (1, -1):
            n = (scal(e[0], sg), scal(e[1], sg))
            N = (scal(mul(W, n[0]), 2), scal(mul(W, n[1]), 2))
            base_T = sub(scal(mul(W, dot(n, b)), 2), mul(W, K))
            nU = dot(n, U)
            nV = dot(n, V)
            for e1s in (1, -1):
                for e2s in (1, -1):
                    h = add(scal(nU, e1s), scal(nV, e2s))
                    T = sub(base_T, mul(A, h))
                    lab = 'obs%d_%s%s_%+d%+d' % (r, '+' if sg > 0 else '-', ename, e1s, e2s)
                    rows.append((lab, 'F', N, T, r, ('F', n),
                                 'obs%d_%s%s' % (r, '+' if sg > 0 else '-', ename)))
    for nname, Nq in (('U', U), ('V', V), ('-U', neg(U)), ('-V', neg(V))):
        N = (scal(Nq[0], 2), scal(Nq[1], 2))
        base_T = sub(scal(dot(Nq, b), 2), mul(W, A))
        pu = dot(Nq, e1)
        pv = dot(Nq, e2)
        for e1s in (1, -1):
            for e2s in (1, -1):
                h = add(scal(pu, e1s), scal(pv, e2s))
                T = sub(base_T, mul(K, h))
                lab = 'mov%d_%s_%+d%+d' % (r, nname, e1s, e2s)
                rows.append((lab, 'R', N, T, r, ('R', Nq), 'mov_' + nname))
    return rows


WALLS = wall_rows()
R1 = WALLS + role_rows(1)
R2 = WALLS + role_rows(2)
R3 = WALLS + role_rows(3)
if not (len(R1) == len(R2) == len(R3) == 36):
    raise RuntimeError('row kind count')
for rr in (R1, R2, R3):
    for row in rr:
        for p in (row[2][0], row[2][1], row[3]):
            if qdeg(p) > 2:
                raise RuntimeError('row degree > 2 in q')
            if max(maxexp(p)[1:], default=0) > 1:
                raise RuntimeError('row entry not multilinear in the symbols')

# ------------------------------------------------------------------ merges
MASK = (1 << 40) - 1
OFF = {1: 24, 2: 64, 3: 104}


def move(k, src, dst):
    d = (k >> OFF[src]) & MASK
    return k - (d << OFF[src]) + (d << OFF[dst])


MERGES = {'2=1': ((2, 1),), '3=1': ((3, 1),), '3=2': ((3, 2),),
          '2=3=1': ((2, 1), (3, 1))}


def merged(p, spec):
    out = {}
    for k, c in p.items():
        for s, d in spec:
            k = move(k, s, d)
        v = out.get(k, 0) + c
        if v:
            out[k] = v
        else:
            out.pop(k, None)
    return out


# --------------------------------------------------------------- main scan
stats = {}


def rec(key, a, b, qd):
    s = stats.setdefault(key, {'alpha': 0, 'beta': 0, 'alpha_plus_beta': 0,
                               'max_qdeg': -1, 'count': 0})
    s['alpha'] = max(s['alpha'], a)
    s['beta'] = max(s['beta'], b)
    s['alpha_plus_beta'] = max(s['alpha_plus_beta'], a + b)
    s['max_qdeg'] = max(s['max_qdeg'], qd)
    s['count'] += 1


LIMITS = {'P4': (16, 22), 'det': (4, 6), 'nxny': (11, 16)}


def check_limit(kind, a, b, where):
    amax, abmax = LIMITS[kind]
    if a > amax or a + b > abmax:
        raise RuntimeError('bit bound exceeded: %s %s alpha=%d beta=%d' % (kind, where, a, b))


parallel = 0
nonpar = 0
triples = 0
zero_P4 = 0
ident = {'FR_fixed_test': 0, 'FR_u_axis_test': 0, 'FR_v_axis_test': 0,
         'RF_fixed_test': 0, 'RF_u_axis_test': 0, 'RF_v_axis_test': 0}
merged_counts = {m: 0 for m in MERGES}
merged_parallel = {m: 0 for m in MERGES}
maxsym = [0] * NV
samples = []          # (label, P4 as dict) for part C
random.seed(20260925)


def cls(row):
    return row[1]


def paper_forms(r1, r2, t, P4):
    """Part B: mixed pair. Return identity label, or raise."""
    if r1[1] == 'F':
        fr, rr_, order = r1, r2, 'FR'
    else:
        fr, rr_, order = r2, r1, 'RF'
    n = fr[5][1]
    f2 = fr[3]                 # = 2 W f
    Uq = rr_[5][1]             # = W u'   (rotating axis chosen as the row normal)
    g2 = rr_[3]                # = 2 W g
    Vq = J(Uq)                 # = W v',  v' = J u'
    c2 = t[3]                  # = 2 W c
    if t[1] == 'F':
        h = t[5][1]
        detHN = sub(mul(h[0], n[1]), mul(h[1], n[0]))
        expr = add(add(mul(mul(g2, detHN), W), mul(f2, dot(h, Vq))),
                   scal(mul(c2, dot(n, Vq)), -1))
        kind = 'fixed_test'
    else:
        Nt = t[5][1]
        if Nt == Uq or Nt == neg(Uq):
            sg = 1 if Nt == Uq else -1
            expr = mul(dot(n, Vq), sub(scal(g2, sg), c2))
            kind = 'u_axis_test'
        elif Nt == Vq or Nt == neg(Vq):
            sg = 1 if Nt == Vq else -1
            expr = sub(scal(sub(mul(f2, W), mul(g2, dot(n, Uq))), sg),
                       mul(c2, dot(n, Vq)))
            kind = 'v_axis_test'
        else:
            raise RuntimeError('test normal not an axis of the pair')
    expr = scal(expr, 4)       # 8 W^2 (paper numerator), rows are 2-scaled
    want = expr if order == 'FR' else scal(expr, -1)
    if P4 != want:
        raise RuntimeError('paper form mismatch %s %s %s %s' % (order, r1[0], r2[0], t[0]))
    return order + '_' + kind


for r1 in R1:
    for r2 in R2:
        det = sub(mul(r1[2][0], r2[2][1]), mul(r1[2][1], r2[2][0]))
        if not det:
            parallel += 1
            continue
        nonpar += 1
        nx = sub(mul(r1[3], r2[2][1]), mul(r1[2][1], r2[3]))
        ny = sub(mul(r1[2][0], r2[3]), mul(r1[3], r2[2][0]))
        pcls = r1[1] + r2[1]
        for kind, p in (('det', det), ('nxny', nx), ('nxny', ny)):
            a, b, me = alpha_beta(p, 4)
            check_limit(kind, a, b, (r1[0], r2[0]))
            rec(kind + ':' + pcls, a, b, qdeg(p))
            if qdeg(p) > 4:
                raise RuntimeError('centre formula degree')
            # role identification 2=1 for the centre formulas
            if r1[4] and r2[4]:
                pm = merged(p, MERGES['2=1'])
                if kind == 'det' and not pm:
                    merged_parallel['2=1'] += 1
                if pm:
                    a2, b2, _ = alpha_beta(pm, 4)
                    check_limit(kind, a2, b2, ('merge2=1', r1[0], r2[0]))
                    rec(kind + ':' + pcls + '|merged', a2, b2, qdeg(pm))
        cache = {}
        for t in R3:
            nid = t[6]
            if nid not in cache:
                cache[nid] = add(mul(t[2][0], nx), mul(t[2][1], ny))
            num = sub(mul(t[3], det), cache[nid])
            guard(num)
            P4 = divW(num)
            triples += 1
            qd = qdeg(P4)
            if qd > 4:
                raise RuntimeError('P4 degree > 4')
            if not P4:
                zero_P4 += 1
                continue
            a, b, me = alpha_beta(P4, 8)
            for i in range(NV):
                maxsym[i] = max(maxsym[i], me[i])
            ccls = pcls + '|' + t[1]
            check_limit('P4', a, b, (r1[0], r2[0], t[0]))
            rec('P4:' + ccls, a, b, qd)
            if pcls in ('FR', 'RF'):
                ident[paper_forms(r1, r2, t, P4)] += 1
            if random.random() < 0.004:
                samples.append(((r1[0], r2[0], t[0]), P4))
            # explicit role identifications
            dm_cache = {}
            for mname, spec in MERGES.items():
                roles = {r1[4], r2[4], t[4]} - {0}
                touched = {s for s, d in spec} | {d for s, d in spec}
                if not touched <= {r1[4], r2[4], t[4]}:
                    continue     # identification involves an absent role
                dm = merged(det, spec)
                if not dm:
                    merged_parallel[mname] += 1
                    continue
                Pm = merged(P4, spec)
                if qdeg(Pm) > 4:
                    raise RuntimeError('merged degree')
                merged_counts[mname] += 1
                if not Pm:
                    continue
                a2, b2, _ = alpha_beta(Pm, 8)
                check_limit('P4', a2, b2, ('merge' + mname, r1[0], r2[0], t[0]))
                rec('P4:' + ccls + '|merged', a2, b2, qdeg(Pm))

if max(maxsym[1:]) != 1:
    raise RuntimeError('P4 not multilinear in the symbols (distinct roles)')
if parallel != 136 or nonpar != 1160 or triples != 41760:
    raise RuntimeError('pair counts %d %d %d' % (parallel, nonpar, triples))

t_sym = time.time() - T0

# -------------------------------------------------------- C: numeric instances


def integral_form(P4, scale, vals, B):
    """vals: symbol index -> (n, d). Returns list of integer q-coefficients of
    M*prod d_s^delta_s*P_true, computed monomial by monomial, and alpha, beta."""
    a, b, me = alpha_beta(P4, scale)
    g = gcd(content(P4), scale)
    coef = {}
    for k, c in P4.items():
        e = exps(k)
        term = c // g
        for s in range(1, NV):
            if me[s]:
                n, d = vals[s]
                term *= n ** e[s] * d ** (me[s] - e[s])
        coef[e[0]] = coef.get(e[0], 0) + term
    # cross-check against direct rational evaluation
    return coef, a, b, me


def rational_eval(P4, scale, vals):
    coef = {}
    for k, c in P4.items():
        e = exps(k)
        term = Fr(c, scale)
        for s in range(1, NV):
            if e[s]:
                n, d = vals[s]
                term *= Fr(n, d) ** e[s]
        coef[e[0]] = coef.get(e[0], 0) + term
    return coef


numeric = {}
for B in (1, 3, 8, 32, 64):
    top = (1 << B) - 1
    worst = 0
    worst_prim = 0
    for idx, (lab, P4) in enumerate(samples):
        for mode in ('random', 'extreme'):
            vals = {}
            for s in range(1, NV):
                if mode == 'random':
                    n = random.randint(-top, top)
                    d = random.randint(1, top)
                else:
                    n = random.choice((top, -top))
                    d = random.choice((1, top))
                vals[s] = (n, d)
            coef, a, b, me = integral_form(P4, 8, vals, B)
            # the integral form equals M*prod d^delta times the rational value
            g = gcd(content(P4), 8)
            Mfac = Fr(8, g)
            for s in range(1, NV):
                Mfac *= vals[s][1] ** me[s]
            rv = rational_eval(P4, 8, vals)
            for j in set(coef) | set(rv):
                if Fr(coef.get(j, 0)) != Mfac * rv.get(j, 0):
                    raise RuntimeError('integral form mismatch')
            bits = max(abs(v).bit_length() for v in coef.values())
            if bits > a * B + b or bits > 16 * B + 6:
                raise RuntimeError('numeric bound exceeded %s B=%d bits=%d' % (lab, B, bits))
            worst = max(worst, bits)
            # primitive integer form of the specialised polynomial
            den = 1
            for v in rv.values():
                den = den * v.denominator // gcd(den, v.denominator)
            ints = [int(v * den) for v in rv.values()]
            gg = 0
            for v in ints:
                gg = gcd(gg, v)
            if gg:
                worst_prim = max(worst_prim, max(abs(v // gg).bit_length() for v in ints))
    numeric[str(B)] = {'bound_16B_plus_6': 16 * B + 6, 'max_bits_integral_form': worst,
                       'max_bits_primitive_form': worst_prim, 'instances': 2 * len(samples)}

# ------------------------------------------------------- D: endpoints, constant
for B in range(1, 129):
    top = (1 << B) - 1
    # s = ns/ds, c = nc/dc with 0 <= ns, nc <= top, 1 <= ds, dc <= top, c >= 0
    num_max = top * top                 # ns*dc
    den_max = top * (top + top)         # ds*(dc+nc)
    if not (num_max < 1 << (2 * B) and den_max < 1 << (2 * B + 1)):
        raise RuntimeError('endpoint size')
sep = {}
for B in range(1, 301):
    h = 16 * B + 6
    H = 5 * (1 << (2 * h)) - 1          # height of product of two event polys
    inv_sep = H ** 7 * (2 * (1 + H)) ** 27   # d <= 8 discriminant argument
    if inv_sep > 1 << (68 * h + 129) or inv_sep > 1 << (1625 * B):
        raise RuntimeError('separation constant')
    # endpoint case: event (h bits) times linear (2B+1 bits), d <= 5
    He = 2 * ((1 << h) - 1) * ((1 << (2 * B + 1)) - 1)
    inv_e = He ** 4 * (2 * (1 + He)) ** 9
    if inv_e > 1 << (1625 * B):
        raise RuntimeError('endpoint separation constant')
sep = {'checked_B': '1..300', 'C': 1625, 'claim': 'H^7 (2(1+H))^27 <= 2^(68h+129) <= 2^(1625B), h=16B+6'}

# ------------------------------------------------------------ E: W1 recheck
# r = (4q-1)(4q-3) = 16q^2 - 16q + 3, p = 4q - 3, alpha = 1/4 in (0, 1/2)
r_poly = [3, -16, 16]
p_poly = [-3, 4]


def ev(pl, x):
    v = Fr(0)
    for c in reversed(pl):
        v = v * x + c
    return v


if ev(r_poly, Fr(1, 4)) != 0 or ev(r_poly, Fr(3, 4)) != 0:
    raise RuntimeError('W1 r roots')
if ev(p_poly, Fr(3, 4)) != 0:
    raise RuntimeError('W1 gcd root')     # gcd(r,p) = p (nonconstant)
if ev(p_poly, Fr(1, 4)) != -2:
    raise RuntimeError('W1 value')
w1 = 'gcd(r,p)=4q-3 nonconstant, p(1/4)=-2 != 0: confirmed'

# ------------------------------------------ F: no det / sign zero inside sectors
# For a rational unit frame (c,s), every mixed determinant det(n, W*u or W*v)
# and every support-sign quantity n.(W*u), n.(W*v), n in {+-(c,s), +-(-s,c)},
# may vanish in the open chart (0,1) only at the split q* = s_r/(1+c_r) of the
# quarter-turn reduced frame. Walls: no zero in (0,1). Exact rational roots.


def isqrt_int(n):
    # exact integer square root (Newton), stdlib only
    if n < 0:
        raise RuntimeError('negative')
    if n < 2:
        return n
    x = 1 << ((n.bit_length() + 1) // 2)
    while True:
        y = (x + n // x) // 2
        if y >= x:
            return x
        x = y


def sqrt_fr(x):
    if x < 0:
        return None
    a, b = isqrt_int(x.numerator), isqrt_int(x.denominator)
    if a * a == x.numerator and b * b == x.denominator:
        return Fr(a, b)
    return None


def roots_quadratic(c0, c1, c2):
    """real roots of c0 + c1 q + c2 q^2 (rational coefficients); raises if
    irrational (cannot happen for unit normals) or identically zero."""
    if c2 == 0:
        if c1 == 0:
            if c0 == 0:
                raise RuntimeError('identically zero')
            return []
        return [-c0 / c1]
    disc = c1 * c1 - 4 * c0 * c2
    if disc < 0:
        return []
    r = sqrt_fr(disc)
    if r is None:
        raise RuntimeError('irrational root')
    return [(-c1 + r) / (2 * c2), (-c1 - r) / (2 * c2)]


def frame_from_t(t):
    return ((1 - t * t) / (1 + t * t), 2 * t / (1 + t * t))


frames = [(Fr(1), Fr(0)), (Fr(0), Fr(1)), (Fr(-1), Fr(0)), (Fr(0), Fr(-1))]
for _ in range(400):
    t = Fr(random.randint(-10 ** 6, 10 ** 6), random.randint(1, 10 ** 6))
    frames.append(frame_from_t(t))
split_checks = 0
for c, s in frames:
    if c * c + s * s != 1:
        raise RuntimeError('frame not unit')
    cr, sr = c, s
    for _ in range(4):
        if cr >= 0 and sr >= 0:
            break
        cr, sr = -sr, cr
    if not (cr >= 0 and sr >= 0):
        raise RuntimeError('reduction')
    qstar = sr / (1 + cr)
    for n in ((c, s), (-c, -s), (-s, c), (s, -c)):
        # W*u = (1-q^2, 2q), W*v = (-2q, 1-q^2); coefficients (c0, c1, c2)
        Uc = ((1, 0, -1), (0, 2, 0))
        Vc = ((0, -2, 0), (1, 0, -1))
        for Nc in (Uc, Vc):
            det_c = tuple(n[0] * Nc[1][i] - n[1] * Nc[0][i] for i in range(3))
            dot_c = tuple(n[0] * Nc[0][i] + n[1] * Nc[1][i] for i in range(3))
            for poly in (det_c, dot_c):
                for rt in roots_quadratic(*poly):
                    if 0 < rt < 1 and rt != qstar:
                        raise RuntimeError('interior zero off the split')
                split_checks += 1
for n in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    for Nc in (((1, 0, -1), (0, 2, 0)), ((0, -2, 0), (1, 0, -1))):
        det_c = tuple(Fr(n[0] * Nc[1][i] - n[1] * Nc[0][i]) for i in range(3))
        for rt in roots_quadratic(*det_c):
            if 0 < rt < 1:
                raise RuntimeError('wall determinant zero inside chart')
        split_checks += 1

out = {
    'object': 'BIT_COMPLEXITY.tex 493b301e (7779d0f); rows from ROTATION_ARCS.tex Thm 8 bcaef021',
    'row_kinds_per_role_incl_walls': 36,
    'ordered_pairs_identically_parallel': parallel,
    'ordered_pairs_nonparallel': nonpar,
    'triples': triples,
    'identically_zero_P4_retained': zero_P4,
    'by_class': {k: stats[k] for k in sorted(stats)},
    'max_symbol_exponent_in_P4': dict(zip(NAMES, maxsym)),
    'merged_role_triples_checked': merged_counts,
    'merged_role_pairs_parallel_discarded': merged_parallel,
    'paper_form_identities': ident,
    'numeric_instances': numeric,
    'separation': sep,
    'W1': w1,
    'split_point_checks': {'frames': len(frames), 'polynomials_checked': split_checks,
                           'result': 'every det(n,W*u|W*v) and n.(W*u|W*v) zero in (0,1) is the split s_r/(1+c_r); walls none'},
    'seconds_symbolic': round(t_sym, 1),
    'seconds_total': round(time.time() - T0, 1),
}
with open('own_bitsize_out.json', 'w', encoding='utf-8', newline='\n') as fh:
    fh.write(json.dumps(out, indent=1, sort_keys=True) + '\n')
worstP4 = max(v['alpha_plus_beta'] for k, v in stats.items() if k.startswith('P4:'))
print('triples', triples, 'pairs', nonpar, '+', parallel, 'parallel')
print('P4 worst alpha', max(v['alpha'] for k, v in stats.items() if k.startswith('P4:')),
      'worst alpha+beta', worstP4)
print('identities', ident)
print('merged', merged_counts)
print('numeric', {b: (v['max_bits_integral_form'], v['bound_16B_plus_6']) for b, v in numeric.items()})
print('OWN_BITSIZE_CHECK PASS')
