#!/usr/bin/env python3
"""adversary-rc1repair: own exact checks for TEAM-A-R02-RC1REPAIR (RC1-Q, RC1-A).

Written independently of the producer's rc1_construct_control.py / ref_U_sturm.py
(nothing imported from them). Standard library only; all certificates use
fractions.Fraction / int. float() appears only in printed display values.

Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/adversary-rc1repair/adv_rc1_check.py
Expected: every line starts with PASS, last line "RESULT: ALL PASS", exit 0.
"""
import json, os, random, re, subprocess, sys
from fractions import Fraction as F
from math import isqrt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
FAILS = []
OUT = {}


def check(name, cond, info=''):
    print(('PASS ' if cond else 'FAIL ') + name + ((': ' + info) if info else ''), flush=True)
    if not cond:
        FAILS.append(name)


# ---------------------------------------------------------------- square geometry (exact)
# a square is (x, y, c, s) with c^2+s^2 = 1 exactly; u=(c,s), v=(-s,c); Q=[-1/2,1/2]^2
def h(sq, n):
    """support value max_{q in R Q} n.q = (|n.u|+|n.v|)/2 (exact for rational data)"""
    _, _, c, s = sq
    return (abs(n[0] * c + n[1] * s) + abs(-n[0] * s + n[1] * c)) / 2


def normals(sq):
    _, _, c, s = sq
    return [(c, s), (-s, c)]


def dgap_best(A, B):
    """max over the 4 edge normals (both orientations) of the directed gap;
    >0 iff the closed squares are disjoint (separating axis theorem for convex polygons)."""
    best = None
    for n in normals(A) + normals(B):
        d = n[0] * (B[0] - A[0]) + n[1] * (B[1] - A[1])
        hh = h(A, n) + h(B, n)
        g = max(d - hh, -d - hh)
        if best is None or g > best:
            best = g
    return best


def wall_min(sq, L):
    x, y, c, s = sq
    hx = h(sq, (F(1), F(0)))
    hy = h(sq, (F(0), F(1)))
    return min(x - hx, y - hy, L - x - hx, L - y - hy)


def assess(sqs, L):
    for q in sqs:
        assert q[2] * q[2] + q[3] * q[3] == 1, 'not on the unit circle'
    wm = min(wall_min(q, L) for q in sqs)
    gm, worst = None, None
    for i in range(len(sqs)):
        for j in range(i + 1, len(sqs)):
            g = dgap_best(sqs[i], sqs[j])
            if gm is None or g < gm:
                gm, worst = g, (i, j)
    return wm, gm, worst


def strict_ok(sqs, L):
    wm, gm, _ = assess(sqs, L)
    return wm > 0 and gm > 0


def admissible(sqs, L):
    """admissible in PROBLEM.tex sense (closed containment, disjoint interiors):
    walls >= 0 and every pair has directed gap >= 0 on some edge normal (weak SAT:
    a weakly separating line gives disjoint interiors)."""
    wm, gm, _ = assess(sqs, L)
    return wm >= 0 and gm >= 0


def eps_of(sqs, L):
    """the violation of Lemma RC1-A: smallest eps>=0 with all vertex coords in
    [-eps, L+eps] and every pair having an edge-normal directed gap >= -eps."""
    wm, gm, _ = assess(sqs, L)
    return max(F(0), -wm, -gm)


def circ(t):
    t = F(t)
    return ((1 - t * t) / (1 + t * t), 2 * t / (1 + t * t))


def sqrt_up(q, bits=200):
    """rational upper bound of sqrt(q), q>=0 (enclosure direction: >= sqrt q)."""
    q = F(q)
    N = q.numerator * (1 << (2 * bits)) // q.denominator + 1
    r = isqrt(N)
    if r * r < N:
        r += 1
    return F(r, 1 << bits)


SQRT2_OVER_2_UP = sqrt_up(F(1, 2))


def delta_up(anew, aold, csnew, csold):
    """rational UPPER bound of |a'-a| + (sqrt2/2)|(c',s')-(c,s)|"""
    d1 = sqrt_up((anew[0] - aold[0]) ** 2 + (anew[1] - aold[1]) ** 2)
    d2 = sqrt_up((csnew[0] - csold[0]) ** 2 + (csnew[1] - csold[1]) ** 2)
    return d1 + SQRT2_OVER_2_UP * d2


# ---------------------------------------------------------------- U: own enclosure
PT = [1, 8, 26, 44, 92, 236, 268, 60, 190, -116, -360, -380, -20, 132, 68, 20, -7, -4, -2]


def peval(cd, x):
    acc = F(0)
    for c in cd:
        acc = acc * x + c
    return acc


def pdiv(a, b):
    """polynomial division, descending Fraction lists"""
    a = [F(c) for c in a]
    q = []
    while len(a) >= len(b):
        f = a[0] / b[0]
        q.append(f)
        for k in range(len(b)):
            a[k] -= f * b[k]
        a.pop(0)
    while a and a[0] == 0:
        a.pop(0)
    return q, a


def sturm(p):
    p = [F(c) for c in p]
    dp = [c * (len(p) - 1 - k) for k, c in enumerate(p[:-1])]
    ch = [p, dp]
    while True:
        _, r = pdiv(ch[-2], ch[-1])
        if not r:
            break
        ch.append([-c for c in r])
    return ch


def var(ch, x):
    sg = [v for v in (peval(c, x) for c in ch) if v != 0]
    return sum(1 for a, b in zip(sg, sg[1:]) if (a > 0) != (b > 0))


def U_enclosure(bits=240):
    """own route: Sturm-count P_t on (3/8,1/2], bisect t0, then enclose
    L(t0) = N/D with N=(t+1)(t+5), D=1+2t-t^2 (both >0 and increasing on [3/8,1/2])."""
    # P_t list must match the archive (parsed from root_exact2.py text)
    src = open(os.path.join(ROOT, 'archive/legacy_workspace/root_exact2.py')).read()
    m = re.search(r'Pt_coeffs\s*=\s*\[([^\]]*)\]', src)
    check('P_t coefficients equal archive root_exact2.py',
          [int(v) for v in m.group(1).split(',')] == PT)
    ch = sturm(PT)
    lo, hi = F(3, 8), F(1, 2)
    nroots = var(ch, lo) - var(ch, hi)
    check('Sturm: P_t has exactly one root in (3/8,1/2]', nroots == 1, str(nroots))
    check('P_t(3/8)<0<P_t(1/2)', peval(PT, lo) < 0 < peval(PT, hi))
    while hi - lo > F(1, 2 ** bits):
        mid = (lo + hi) / 2
        v = peval(PT, mid)
        assert v != 0
        if v < 0:
            lo = mid
        else:
            hi = mid
    N = lambda t: (t + 1) * (t + 5)
    D = lambda t: 1 + 2 * t - t * t
    assert all(D(x) > 0 for x in (lo, hi)) and F(3, 8) <= lo < hi <= 1
    # N' = 2t+6 > 0, D' = 2-2t > 0 on [3/8,1/2]: L in (N(lo)/D(hi), N(hi)/D(lo))
    return N(lo) / D(hi), N(hi) / D(lo)


def dec(x, k):
    """exact decimal truncation of a positive Fraction to k places (display only)"""
    q = x.numerator * 10 ** k // x.denominator
    return str(q // 10 ** k) + '.' + str(q % 10 ** k).zfill(k) + '...'


def cmpU(r, Ul, Uh):
    if r > Uh:
        return 'greater'
    if r < Ul:
        return 'less'
    return 'undecided'


# ---------------------------------------------------------------- E1 control (item 3)
def quarter_normalise(c, s):
    """rotate (c,s) by multiples of pi/2 (R_{pi/2}Q=Q) until c>0, s>=0"""
    for _ in range(4):
        if c > 0 and s >= 0:
            return c, s
        c, s = s, -c
    raise AssertionError


def build_rc1(E1, Ldec, Lp, cbits, tden):
    """own RC1-Q construction: lambda = L'/Ldec, centres lambda*a rounded to 2^-cbits,
    t = s/(1+c) approximated by limit_denominator(tden) (different scheme from producer)."""
    lam = Lp / Ldec
    out = []
    for (x, y, c, s) in E1:
        c, s = quarter_normalise(c, s)
        t = (s / (1 + c)).limit_denominator(tden)
        cc, ss = circ(t)
        rx = F(round(lam * x * 2 ** cbits), 2 ** cbits)
        ry = F(round(lam * y * 2 ** cbits), 2 ** cbits)
        out.append((rx, ry, cc, ss))
    return out, lam


def item3(Ul, Uh):
    data = json.load(open(os.path.join(ROOT, 'archive/legacy_workspace/candidate_data.json')))
    E1 = [tuple(F(q[k]) for k in ('x', 'y', 'cos', 'sin'))
          for q in sorted(data['squares'], key=lambda d: d['i'])]
    Ldec = F(data['L'])
    check('E1 decimal L lies within 1e-55 of the certified U enclosure',
          abs(Ldec - Ul) < F(1, 10 ** 55), f'Ldec-U ~ {float(Ldec - Ul):.3e}')
    V = F(11689, 2500)
    check('V > U (own enclosure)', cmpU(V, Ul, Uh) == 'greater')
    k = 72
    Lup = F(-((-Uh * 2 ** k).__floor__()), 2 ** k)      # ceil(U_hi*2^72)/2^72 > U
    Ldn = F((Ul * 2 ** k).__floor__(), 2 ** k)          # floor(U_lo*2^72)/2^72 < U
    check('L_up = ceil(U*2^72)/2^72 > U', cmpU(Lup, Ul, Uh) == 'greater',
          f'L_up-U ~ {float(Lup - Ul):.3e}')
    check('L_dn = floor(U*2^72)/2^72 < U', cmpU(Ldn, Ul, Uh) == 'less')
    res = {}
    runs = [('A_V', V, 48, 10 ** 12, True), ('B_up', Lup, 120, 10 ** 40, True),
            ('M1_nodilation', Lup, 120, 10 ** 40, False), ('M2_dn', Ldn, 120, 10 ** 40, False)]
    for name, Lp, cbits, tden, expect in runs:
        if name == 'M1_nodilation':
            sq, lam = build_rc1(E1, Lp, Lp, cbits, tden)     # lambda = 1: rounding only
            lam = F(1)
        else:
            sq, lam = build_rc1(E1, Ldec, Lp, cbits, tden)
        wm, gm, worst = assess(sq, Lp)
        ok = wm > 0 and gm > 0
        info = (f"L'={Lp if Lp.denominator < 10**6 else dec(Lp, 28)} ({cmpU(Lp, Ul, Uh)} than U); "
                f"strict={ok}; lambda-1~{float(lam - 1):.4e}; min wall~{float(wm):.4e} "
                f"(pred (lambda-1)/2 ~{float((lam - 1) / 2):.4e}); min gap~{float(gm):.4e} at {worst}")
        if name.startswith('M'):
            check(f'E1 control {name}: exact check rejects (expected)', ok == expect, info)
            eps = eps_of(sq, Lp)
            mu = 1 / (1 - 2 * eps) + F(1, 10 ** 60)
            sq2 = [(mu * x, mu * y, c, s) for (x, y, c, s) in sq]
            L2 = mu * Lp
            ok2 = strict_ok(sq2, L2)
            check(f'  RC1-A repair of {name} is strict', ok2,
                  f'eps~{float(eps):.4e}; repaired side {cmpU(L2, Ul, Uh)} than U '
                  f'(side-U ~{float(L2 - Ul):.3e})')
            check(f'  repaired side of {name} > U (E1-derived; never below U)',
                  cmpU(L2, Ul, Uh) == 'greater')
            res[name] = {'strict': ok, 'eps': float(eps), 'repaired_side_minus_U': float(L2 - Ul)}
        else:
            check(f'E1 control {name}: strict rational packing, L\' > U', ok == expect and
                  cmpU(Lp, Ul, Uh) == 'greater', info)
            check(f'  {name}: min wall >= (lambda-1)/2 - 2^-{cbits-2} and gap >= lambda-1 - 2^-{cbits-3}',
                  wm >= (lam - 1) / 2 - F(1, 2 ** (cbits - 2)) and gm >= lam - 1 - F(1, 2 ** (cbits - 3)))
            with open(os.path.join(HERE, f'adv_cert_{name}.json'), 'w') as fh:
                json.dump({'note': 'CONTROL: RC1-Q image of E1 at L\' > U (own construction); not an improvement',
                           'L': str(Lp), 'squares': [{'x': str(a), 'y': str(b), 'cos': str(c), 'sin': str(s)}
                                                     for (a, b, c, s) in sq]}, fh, indent=0)
            res[name] = {'strict': ok, 'min_wall': float(wm), 'min_gap': float(gm), 'worst': worst,
                         'lambda_minus_1': float(lam - 1)}
    # Team B rational packing at V (49d4f23): own check, control only
    try:
        txt = subprocess.run([GIT, '-C', ROOT, 'show',
                              '49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json'],
                             capture_output=True, text=True, check=True).stdout
        dB = json.loads(txt)
        sqB = [tuple(F(q[k]) for k in ('x', 'y', 'cos', 'sin')) for q in dB['squares']]
        wm, gm, worst = assess(sqB, F(dB['L']))
        check('Team B e1_rational_at_V (49d4f23) is a strict admissible packing at V (control)',
              F(dB['L']) == V and len(sqB) == 17 and wm > 0 and gm > 0,
              f'min wall~{float(wm):.3e}, min gap~{float(gm):.3e} at {worst}')
    except Exception as e:  # noqa
        check('Team B control readable', False, repr(e))
    OUT['item3'] = res


# ---------------------------------------------------------------- RC1-Q adversarial tests
def exact_packings():
    """small exact admissible packings with many contacts (boundary contact allowed)"""
    P = {}
    # four axis squares in [0,2]^2: edge contacts, flush walls
    P['grid4'] = ([(F(1, 2), F(1, 2), F(1), F(0)), (F(3, 2), F(1, 2), F(1), F(0)),
                   (F(1, 2), F(3, 2), F(1), F(0)), (F(3, 2), F(3, 2), F(1), F(0))], F(2))
    # axis square + (4/5,3/5) square touching it with a vertex, floor with a vertex
    c, s = F(4, 5), F(3, 5)
    P['vertex_edge'] = ([(F(1, 2), F(1, 2), F(1), F(0)), (F(17, 10), F(7, 10), c, s)], F(12, 5))
    # two parallel (3/5,4/5) squares in edge contact along u, plus walls
    c, s = F(3, 5), F(4, 5)
    a = (F(7, 10), F(7, 10))
    P['parallel_rot'] = ([(a[0], a[1], c, s), (a[0] + c, a[1] + s, c, s)], a[1] + s + F(7, 10))
    for k, (sq, L) in P.items():
        assert admissible(sq, L), k
    return P


def rc1q_tests(rng):
    P = exact_packings()
    ntest, nfail = 0, 0
    for name, (sq, L) in P.items():
        for rho in (F(1, 10), F(1, 1000), F(1, 10 ** 6)):
            Lp = L * (1 + rho)
            lam = Lp / L
            r = (lam - 1) / 2
            for trial in range(60):
                new = []
                for (x, y, c, s) in sq:
                    # random rational perturbation with delta_up < r (budget up to 99.9%)
                    frac = F(rng.randrange(1, 999), 1000)
                    share = F(rng.randrange(0, 1001), 1000)
                    # rotation part: t -> t + dt ; centre part: random direction
                    t0 = s / (1 + c)
                    for _ in range(50):
                        dt = F(rng.randrange(-10 ** 6, 10 ** 6), 10 ** 6) * r * share
                        cs = circ(t0 + dt)
                        drot = SQRT2_OVER_2_UP * sqrt_up((cs[0] - c) ** 2 + (cs[1] - s) ** 2)
                        if drot < r * frac:
                            break
                    else:
                        cs, drot = (c, s), F(0)
                    rem = r * frac - drot
                    ang = circ(F(rng.randrange(-10 ** 6, 10 ** 6), 10 ** 5))
                    dx, dy = ang[0] * rem * F(999, 1000), ang[1] * rem * F(999, 1000)
                    nx, ny = lam * x + dx, lam * y + dy
                    d = delta_up((nx, ny), (lam * x, lam * y), cs, (c, s))
                    assert d < r
                    new.append((nx, ny, cs[0], cs[1]))
                ntest += 1
                if not strict_ok(new, Lp):
                    nfail += 1
            # adversarial: move contact partners straight at each other by 0.999 r
    check('RC1-Q: random rational roundings with delta < (L\'-L)/(2L) are strict packings',
          nfail == 0, f'{ntest} trials, {nfail} failures')
    # sharpness of the budget: parallel edge contact, both moved toward each other by exactly r
    sq, L = P['parallel_rot']
    Lp = L * F(11, 10)
    lam = Lp / L
    r = (lam - 1) / 2
    (x1, y1, c, s), (x2, y2, _, _) = sq
    A = (lam * x1 + r * c, lam * y1 + r * s, c, s)
    B = (lam * x2 - r * c, lam * y2 - r * s, c, s)
    g = dgap_best(A, B)
    check('RC1-Q sharp: delta_i = r exactly on a parallel edge contact gives gap exactly 0 (not strict)',
          g == 0, f'gap={g}')
    A = (lam * x1 + r * c * F(999, 1000), lam * y1 + r * s * F(999, 1000), c, s)
    B = (lam * x2 - r * c * F(999, 1000), lam * y2 - r * s * F(999, 1000), c, s)
    check('RC1-Q: same with delta = 0.999 r is strict (gap = (lambda-1)/1000)',
          dgap_best(A, B) == (lam - 1) / 1000)
    # wall sharpness: flush axis square moved by r toward the wall
    sq, L = P['grid4']
    Lp = L * F(11, 10)
    lam = Lp / L
    r = (lam - 1) / 2
    x, y, c, s = sq[0]
    check('RC1-Q sharp: flush wall square moved by exactly r touches the wall (margin 0)',
          wall_min((lam * x - r, lam * y, c, s), Lp) == 0)
    # the dilation (not the rounding) creates the slack: lambda=1 with any nonzero push fails
    new = [(x + F(1, 10 ** 9), y, c, s) if i == 0 else (x, y, c, s) for i, (x, y, c, s) in enumerate(P['grid4'][0])]
    check('RC1-Q negative control: no dilation (lambda=1), push 1e-9 -> overlap detected',
          not admissible(new, P['grid4'][1]))


# ---------------------------------------------------------------- RC1-A adversarial tests
def rand_square(rng, L):
    t = F(rng.randrange(-10 ** 4, 10 ** 4), rng.randrange(1, 10 ** 4))
    c, s = circ(t)
    return (F(rng.randrange(0, 10 ** 6), 10 ** 6) * L, F(rng.randrange(0, 10 ** 6), 10 ** 6) * L, c, s)


def rc1a_tests(rng):
    # (a) random small configurations with small violations (constructed by shrinking
    # exact contacts toward each other) and fully random ones filtered by eps < 1/2
    L = F(3)
    n_ok = n_bad = n_edge = n_edge_bad = n_impr_bad = 0
    tries = 0
    while n_ok + n_bad < 3000 and tries < 200000:
        tries += 1
        k = rng.choice((2, 2, 3))
        sqs = [rand_square(rng, L) for _ in range(k)]
        eps = eps_of(sqs, L)
        if eps >= F(1, 2) or eps == 0:
            continue
        mu = 1 / (1 - 2 * eps)
        # strictly above threshold -> strict packing in [0, mu L]^2
        mu2 = mu + F(1, 10 ** 12)
        if strict_ok([(mu2 * x, mu2 * y, c, s) for (x, y, c, s) in sqs], mu2 * L):
            n_ok += 1
        else:
            n_bad += 1
        # exactly at the threshold -> admissible (walls >= 0, pairs > 0)
        n_edge += 1
        wmE, gmE, _ = assess([(mu * x, mu * y, c, s) for (x, y, c, s) in sqs], mu * L)
        if not (wmE >= 0 and gmE > 0 and gmE >= eps / (1 - 2 * eps)):
            n_edge_bad += 1
        # improved repair (translate by (e,e), scale by mu' > 1/(1-eps), side mu'(L+2eps))
        if eps < 1:
            mup = 1 / (1 - eps) + F(1, 10 ** 12)
            sq3 = [(mup * (x + eps), mup * (y + eps), c, s) for (x, y, c, s) in sqs]
            if not strict_ok(sq3, mup * (L + 2 * eps)):
                n_impr_bad += 1
    check('RC1-A: random exact configs (eps in (0,1/2)), mu = 1/(1-2eps)+1e-12 gives strict packing',
          n_bad == 0 and n_ok > 1000, f'{n_ok} ok, {n_bad} bad, {tries} draws')
    check('RC1-A boundary: mu = 1/(1-2eps) exactly still admissible (walls >= 0, pair gaps >= eps/(1-2eps) > 0)',
          n_edge_bad == 0, f'{n_edge} cases')
    check('Improved repair A\' (translate, mu > 1/(1-eps), side mu(L+2eps)) strict on same cases',
          n_impr_bad == 0)
    # (b) near-contact small penetrations (the brief's requested counterexample attempt):
    # two rotated squares, B pushed into A along a random unit rational direction
    nb = nbad = 0
    for _ in range(1500):
        A = (F(3, 2), F(3, 2)) + circ(F(rng.randrange(-999, 999), 1000))
        cb = circ(F(rng.randrange(-999, 999), 1000))
        dirn = circ(F(rng.randrange(-10 ** 5, 10 ** 5), 997))
        # find contact distance along dirn by bisection on the exact SAT gap, then push in
        lo, hi = F(0), F(2)
        for _ in range(60):
            m = (lo + hi) / 2
            B = (A[0] + m * dirn[0], A[1] + m * dirn[1]) + cb
            if dgap_best(A, B) > 0:
                hi = m
            else:
                lo = m
        pen = F(rng.randrange(1, 1000), 10 ** rng.randrange(3, 9))
        m = lo - pen
        B = (A[0] + m * dirn[0], A[1] + m * dirn[1]) + cb
        sqs = [A, B]
        LL = F(5)
        eps = eps_of(sqs, LL)
        if not (0 < eps < F(1, 2)):
            continue
        mu = 1 / (1 - 2 * eps)
        nb += 1
        if not admissible([(mu * x, mu * y, c, s) for (x, y, c, s) in sqs], mu * LL) or \
           not strict_ok([((mu + F(1, 10 ** 30)) * x, (mu + F(1, 10 ** 30)) * y, c, s)
                          for (x, y, c, s) in sqs], (mu + F(1, 10 ** 30)) * LL):
            nbad += 1
    check('RC1-A: rotated pairs pushed into contact by small depths; no counterexample at mu=1/(1-2eps)',
          nbad == 0 and nb > 1000, f'{nb} cases, {nbad} bad')
    # (c) sharpness of the constant 1/(1-2eps) (walls): axis square overshooting x>=0 by eps
    eps = F(1, 100)
    sq = [(F(1, 2) - eps, F(3, 2), F(1), F(0))]
    L = F(3)
    mu = 1 / (1 - 2 * eps)
    check('RC1-A sharp for walls: margin exactly 0 at mu=1/(1-2eps), negative just below',
          wall_min((mu * sq[0][0], mu * sq[0][1], F(1), F(0)), mu * L) == 0 and
          wall_min(((mu - F(1, 10 ** 9)) * sq[0][0], (mu - F(1, 10 ** 9)) * sq[0][1], F(1), F(0)),
                   (mu - F(1, 10 ** 9)) * L) < 0)
    # pairs alone need only 1/(1-eps): parallel overlap of depth eps
    A = (F(1), F(1), F(1), F(0))
    B = (F(2) - eps, F(1), F(1), F(0))
    mp = 1 / (1 - eps)
    check('RC1-A pairs: threshold 1/(1-eps) is sharp for parallel edge overlap of depth eps',
          dgap_best((mp * A[0], mp * A[1], 1, 0), (mp * B[0], mp * B[1], 1, 0)) == 0)
    # (d) scope: eps must be the SAT (edge-normal) depth; vertex penetration is NOT enough.
    c, s = circ(F(2, 5))       # (21/29, 20/29), about 43.6 degrees
    A = (F(3, 2), F(3, 2), F(1), F(0))
    B = (F(3, 2) + F(1, 20), F(3, 2), c, s)
    def vin(P, S):
        x, y, cc, ss = S
        dx, dy = P[0] - x, P[1] - y
        return abs(dx * cc + dy * ss) < F(1, 2) and abs(-dx * ss + dy * cc) < F(1, 2)
    def verts(S):
        x, y, cc, ss = S
        return [(x + (e * cc - d * ss) / 2, y + (e * ss + d * cc) / 2) for e, d in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    no_vertex_inside = not any(vin(p, B) for p in verts(A)) and not any(vin(p, A) for p in verts(B))
    depth = -dgap_best(A, B)
    mu = 1 / (1 - 2 * F(1, 10 ** 6))
    check('Scope: crossing squares with NO vertex inside the other overlap with SAT depth > 1/2 '
          '(a vertex-penetration eps~0 would be invalid; lemma uses SAT gap, correctly)',
          no_vertex_inside and depth > F(1, 2) and
          not admissible([(mu * x, mu * y, cc, ss) for (x, y, cc, ss) in (A, B)], 5 * mu),
          f'SAT depth ~{float(depth):.4f}')
    # (e) non-edge normals: lemma also valid with ANY unit rational normal (h >= 1/2 for all n)
    bad = 0
    for _ in range(2000):
        S1, S2 = rand_square(rng, F(3)), rand_square(rng, F(3))
        n = circ(F(rng.randrange(-10 ** 4, 10 ** 4), 997))
        d = n[0] * (S2[0] - S1[0]) + n[1] * (S2[1] - S1[1])
        g = d - h(S1, n) - h(S2, n)
        mu = F(rng.randrange(1000, 3000), 1000)
        gp = mu * d - h(S1, n) - h(S2, n)
        if gp != mu * g + (mu - 1) * (h(S1, n) + h(S2, n)) or h(S1, n) < F(1, 2):
            bad += 1
    check('Identity g\' = mu g + (mu-1)(h_i+h_j) and h >= 1/2 for arbitrary rational unit n', bad == 0)


def main():
    Ul, Uh = U_enclosure()
    check('U enclosure width < 2^-200 and inside (9351/2000, 11689/2500)',
          Uh - Ul < F(1, 2 ** 200) and F(9351, 2000) < Ul < Uh < F(11689, 2500),
          f'U in [{dec(Ul, 40)}, {dec(Uh, 40)}]')
    OUT['U_lo_decimal30'] = str(Ul.numerator * 10 ** 30 // Ul.denominator)
    item3(Ul, Uh)
    rng = random.Random(20260923)
    rc1q_tests(rng)
    rc1a_tests(rng)
    with open(os.path.join(HERE, 'adv_rc1_summary.json'), 'w') as fh:
        json.dump({'fails': FAILS, **OUT}, fh, indent=1)
    print('RESULT: ' + ('ALL PASS' if not FAILS else 'FAILURES: ' + ', '.join(FAILS)))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
