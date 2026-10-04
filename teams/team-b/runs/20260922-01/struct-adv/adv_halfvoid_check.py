"""Independent exact adversarial checks of TEAM-B-R01-HALFVOID.

Auditor: struct-adv (Team B, round 20260922-01).  Written from scratch; does
not import the producer's code.  Every PASS/FAIL decision uses Fraction
arithmetic; floats appear only in lines labelled "(float display)".

Blocks
  A  exact constants of the corollary (h0, 1/sqrt2, 6686/10000, monotonicity)
  B  exact algebra: trapezoid void identity (cross-checked against an
     independent shoelace area) and the clearing-of-denominators identity
     (polynomial identity certified by evaluation on a sufficiently large grid)
  C  apex-section lemma, exact: chords of Pythagorean-rotated squares computed
     by an independent polygon/line intersection, all sign/orientation cases
  D  negative control E1V (exact certificate data): hypothesis fails, and the
     per-trapezoid conclusion is also violated (exact clipping)
  E  adversarial exact constructions satisfying the hypothesis:
     E1 four-wall "sharp row" frames (corner squares touching two walls,
        sin(tilt) = h exactly, edge-to-edge sheared stacks) plus greedy interior
        filling -> theorem inequality and per-trapezoid / per-strip bounds
     E2 seeded random corner-heavy packings (rejection sampling, exact SAT),
        per-wall hypothesis only on the tested wall -> per-trapezoid bounds
  Tests in E are attempts to break the claim, not part of any proof.

Replay:  python teams/team-b/runs/20260922-01/struct-adv/adv_halfvoid_check.py
Expected last line:  VERDICT: PASS   (runtime well under a minute)
"""
from fractions import Fraction as Fr
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
CERT = os.path.join(REPO, 'teams', 'team-b', 'runs', '20260922-01',
                    'struct-extremal', 'e1v_certificate.json')
V = Fr(11689, 2500)
HALF = Fr(1, 2)
PASS = True


def check(flag, msg):
    global PASS
    PASS &= bool(flag)
    print(('  ok   ' if flag else '  FAIL ') + msg)


# ---------------------------------------------------------------- geometry
def rot(r):
    r = Fr(r)
    d = 1 + r * r
    return (1 - r * r) / d, 2 * r / d


def square(cx, cy, cs):
    c, s = cs
    u, v = (c, s), (-s, c)
    P = [(cx + a * HALF * u[0] + b * HALF * v[0], cy + a * HALF * u[1] + b * HALF * v[1])
         for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return {'V': P, 'u': u, 'v': v, 'cs': (c, s), 'c': (cx, cy)}


def sin_tilt(Q):
    c, s = Q['cs']
    return min(abs(c), abs(s))


def proj(Q, ax):
    vals = [p[0] * ax[0] + p[1] * ax[1] for p in Q['V']]
    return min(vals), max(vals)


def interiors_disjoint(A, B):
    for ax in (A['u'], A['v'], B['u'], B['v']):
        a0, a1 = proj(A, ax)
        b0, b1 = proj(B, ax)
        if a1 <= b0 or b1 <= a0:
            return True
    return False


def inside(Q, L):
    return all(0 <= p[0] <= L and 0 <= p[1] <= L for p in Q['V'])


def area(P):
    s = 0
    n = len(P)
    for k in range(n):
        x0, y0 = P[k]
        x1, y1 = P[(k + 1) % n]
        s += x0 * y1 - x1 * y0
    return abs(s) / 2


def clip(P, a, b, c):
    """clip convex polygon P to half-plane a*x + b*y <= c (exact)."""
    out = []
    n = len(P)
    for k in range(n):
        p, q = P[k], P[(k + 1) % n]
        fp = a * p[0] + b * p[1] - c
        fq = a * q[0] + b * q[1] - c
        if fp <= 0:
            out.append(p)
        if (fp < 0 < fq) or (fq < 0 < fp):
            t = fp / (fp - fq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def trapezoids(L, h):
    # each: list of half-planes (a,b,c) meaning a x + b y <= c
    return {
        'bottom': [(0, -1, 0), (0, 1, h), (-1, 1, 0), (1, 1, L)],
        'top': [(0, 1, L), (0, -1, -(L - h)), (-1, -1, -L), (1, -1, 0)],
        'left': [(-1, 0, 0), (1, 0, h), (1, -1, 0), (1, 1, L)],
        'right': [(1, 0, L), (-1, 0, -(L - h)), (-1, -1, -L), (-1, 1, 0)],
    }


def covered(sqs, halfplanes):
    tot = 0
    for Q in sqs:
        P = Q['V']
        for hp in halfplanes:
            P = clip(P, *hp)
            if len(P) < 3:
                break
        if len(P) >= 3:
            tot += area(P)
    return tot


def psi(L, h):
    """per-trapezoid void lower bound claimed: L^2 h / (2 (L + 2h))."""
    return L * L * h / (2 * (L + 2 * h))


def dist_to_boundary(Q, L):
    xs = [p[0] for p in Q['V']]
    ys = [p[1] for p in Q['V']]
    return min(min(xs), min(ys), L - max(xs), L - max(ys))


def hypothesis(sqs, L, h):
    """all squares meeting the open frame F_h have sin(tilt) >= h."""
    return all(sin_tilt(Q) >= h for Q in sqs if dist_to_boundary(Q, L) < h)


def chord_at(Q, y):
    """exact length of Q cap {Y = y} via edge crossings (independent routine)."""
    xs = []
    P = Q['V']
    for k in range(4):
        (x0, y0), (x1, y1) = P[k], P[(k + 1) % 4]
        if y0 == y1:
            if y0 == y:
                xs += [x0, x1]
            continue
        if min(y0, y1) <= y <= max(y0, y1):
            xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
    return (max(xs) - min(xs)) if xs else 0


# ---------------------------------------------------------------- blocks
def block_A():
    print('A  corollary constants (exact)')
    h0 = V * (V * V - 17) / 34
    check(h0 == Fr(355143625769, 531250000000), f'h0 = V(V^2-17)/34 = {h0}')
    check(2 * h0 * h0 < 1, 'h0 < 1/sqrt2  (2 h0^2 < 1), so (h0, 1/sqrt2] is nonempty')
    hs = Fr(6686, 10000)
    check(h0 < hs and 2 * hs * hs < 1, '6686/10000 lies in (h0, 1/sqrt2]')
    # L(L^2-17) strictly increasing on [4, inf): derivative 3L^2 - 17 >= 31 > 0
    check(3 * 16 - 17 > 0 and Fr(17) > 16, 'sqrt17 > 4 and 3L^2-17 > 0 for L >= 4')
    # sin(41.96 deg) < 0.6686 < sin(41.97 deg) is a float display only
    import math
    print(f'       arcsin(0.6686) = {math.degrees(math.asin(0.6686)):.4f} deg (float display)')


def block_B():
    print('B  exact algebra')
    # (i) trapezoid void: |T_b| - int_0^h min(yL/h, L-2y) dy == psi(L,h), for h <= L/2.
    # Independent route: the region {0<=y<=h, 0<=l<=min(yL/h, L-2y)} is the polygon
    # (0,0),(h,0),(h,L-2h),(y*,L-2y*) with y* = Lh/(L+2h); its area by shoelace.
    ok = True
    rng = random.Random(1)
    for _ in range(400):
        L = Fr(rng.randint(100, 2000), rng.randint(20, 400))
        h = Fr(rng.randint(1, 1000), 1000) * min(L / 2, Fr(7071, 10000))
        ys = L * h / (L + 2 * h)
        assert 0 < ys < h
        # at y*, yL/h = L - 2y
        ok &= ys * L / h == L - 2 * ys
        poly = [(Fr(0), Fr(0)), (h, Fr(0)), (h, L - 2 * h), (ys, L - 2 * ys)]
        integral = area(poly)
        T = h * L - h * h
        ok &= (T - integral == psi(L, h))
    check(ok, 'trapezoid void identity |T_b| - int min(yL/h, L-2y) = L^2h/(2(L+2h)) on 400 exact random (L,h)')
    # (ii) (L^2-n)(L+2h) - 2L^2h == L^3 - nL - 2nh : multidegree <= (3,1,1) in (L,n,h),
    # so vanishing on a 4 x 2 x 2 grid of distinct points proves the identity.
    ok = all((L * L - n) * (L + 2 * h) - 2 * L * L * h == L ** 3 - n * L - 2 * n * h
             for L in (Fr(1), Fr(2), Fr(3), Fr(5)) for n in (Fr(0), Fr(7)) for h in (Fr(1, 3), Fr(1, 2)))
    check(ok, '(L^2-n)(L+2h) - 2L^2h = L^3 - nL - 2nh (polynomial identity, grid certificate)')
    # (iii) the direction of the final inequality: L^2 - n >= 4 psi  <=>  L(L^2-n) >= 2nh (L,h>0)
    ok = all(((L * L - n) >= 4 * psi(L, h)) == (L * (L * L - n) >= 2 * n * h)
             for L in (Fr(9, 2), V, Fr(5)) for n in (Fr(17), Fr(20), Fr(21)) for h in (Fr(1, 2), Fr(2, 3), Fr(7, 10)))
    check(ok, 'equivalence of void form and cubic form (exact spot check; follows from (ii) since L+2h>0)')


def block_C():
    print('C  apex-section lemma (exact, all orientations)')
    rng = random.Random(2)
    ok_formula = ok_nested = ok_vert = True
    cases = 0
    for _ in range(300):
        r = Fr(rng.randint(1, 999), 1000) * rng.choice([1, -1])
        c, s = rot(r)
        st = min(abs(c), abs(s))
        if st == 0:
            continue
        Q0 = square(Fr(0), Fr(0), (c, s))
        b = Fr(rng.randint(0, 100), 250)
        lo = min(p[1] for p in Q0['V'])
        Q = square(Fr(rng.randint(0, 1000), 100), b - lo, (c, s))
        assert min(p[1] for p in Q['V']) == b
        # other vertices: heights >= b + sin t
        hs = sorted(p[1] for p in Q['V'])
        ok_vert &= hs[0] == b and hs[1] >= b + st
        # formula on [b, b + sin t]; per-square inequality c(y) <= (y/h) c(h) for h in (b, b+sin t], h <= 1/sqrt2
        ct = abs(c) * abs(s)
        for k in range(0, 9):
            y = b + st * Fr(k, 8)
            ok_formula &= chord_at(Q, y) == (y - b) / ct
        h = min(b + st, Fr(7071, 10000))
        if h > b:
            ch = chord_at(Q, h)
            for k in range(0, 9):
                y = h * Fr(k, 8)
                cy = chord_at(Q, y) if y >= b else 0
                ok_nested &= cy * h <= y * ch
        cases += 1
    check(ok_vert, f'{cases} squares: the three non-lowest vertices lie at height >= b + sin(tilt)')
    check(ok_formula, 'chord(y) = (y-b)/(sin t cos t) exactly for y in [b, b+sin t]')
    check(ok_nested, 'chord(y) <= (y/h) chord(h) for 0 <= y <= h <= b + sin t (the only per-square step)')


def load_e1v():
    cert = json.load(open(CERT))
    return [square(Fr(q['cx']), Fr(q['cy']), rot(Fr(q['half_angle_tangent'])))
            for q in cert['squares_E1V']]


def block_D():
    print('D  negative control E1V (exact)')
    sq = load_e1v()
    L = V
    for h in (Fr(6686, 10000), Fr(7071, 10000), Fr(1, 10)):
        hyp = hypothesis(sq, L, h)
        tr = trapezoids(L, h)
        voids = {k: (h * L - h * h) - covered(sq, hp) for k, hp in tr.items()}
        viol = [k for k, v in voids.items() if v < psi(L, h)]
        print(f'       h = {h}: hypothesis holds? {hyp}; exact trapezoid voids (float display) ' +
              ', '.join(f'{k} {float(v):.6f}' for k, v in voids.items()) +
              f'; psi = {float(psi(L, h)):.6f}; trapezoids below psi: {viol}')
        check(not hyp, f'E1V fails the hypothesis at h = {h} (so it is outside the domain, consistent)')
    # total void sanity
    tot = L * L - 17
    check(tot == L * L - 17 and tot < 4 * psi(L, Fr(6686, 10000)),
          'E1V total void V^2-17 < 4 psi(V, 0.6686): the conclusion fails for E1V, so the theorem REQUIRES E1V to violate the hypothesis (it does)')


def frame_rows(L, cs, K):
    """four sharp rows, orientation cs=(c,s) with s<c, corner squares touching two walls;
    requires L = c + s + K/c.  Returns list of squares (corners shared)."""
    c, s = cs
    assert L == c + s + K / c
    sqs = []
    w = (c + s) / 2
    step = 1 / c
    # bottom row: lowest vertex (offset -(u+v)/2 = (-(c-s)/2, -(c+s)/2)) at (s + k/c, 0)
    for k in range(K + 1):
        x = s + k * step
        sqs.append(square(x + (c - s) / 2, w, cs))
    # left row: leftmost vertex (offset (-u+v)/2 = (-(c+s)/2, (c-s)/2)) at (0, c + k/c)
    for k in range(1, K + 1):
        y = c + k * step
        sqs.append(square(w, y - (c - s) / 2, cs))
    # top row: topmost vertex (offset (u+v)/2 = ((c-s)/2, (c+s)/2)) at (L - s - k/c, L);
    # k = 0 is the top-right corner square, k = K would repeat the top-left one
    for k in range(0, K):
        x = L - s - k * step
        sqs.append(square(x - (c - s) / 2, L - w, cs))
    # right row: rightmost vertex (offset (u-v)/2 = ((c+s)/2, -(c-s)/2)) at (L, L - c - k/c), k < K
    for k in range(1, K):
        y = L - c - k * step
        sqs.append(square(L - w, y + (c - s) / 2, cs))
    return sqs


def greedy_fill(sqs, L, h, grid, cs_list):
    """add squares on a rational grid of centres; a candidate meeting F_h must have sin(tilt) >= h."""
    added = 0
    for cs in cs_list:
        for i in range(grid + 1):
            for j in range(grid + 1):
                Q = square(L * i / grid, L * j / grid, cs)
                if not inside(Q, L):
                    continue
                if dist_to_boundary(Q, L) < h and sin_tilt(Q) < h:
                    continue
                if all(interiors_disjoint(Q, P) for P in sqs):
                    sqs.append(Q)
                    added += 1
    return added


def report_config(sqs, L, h, tag):
    n = len(sqs)
    adm = all(inside(Q, L) for Q in sqs) and all(
        interiors_disjoint(sqs[i], sqs[j]) for i in range(n) for j in range(i + 1, n))
    hyp = hypothesis(sqs, L, h)
    tr = trapezoids(L, h)
    ratios = {}
    ok_trap = True
    for k, hp in tr.items():
        cov = covered(sqs, hp)
        allowed = (h * L - h * h) - psi(L, h)
        ok_trap &= cov <= allowed
        ratios[k] = cov / allowed
    strip_b = covered(sqs, [(0, -1, 0), (0, 1, h)])
    ok_strip = strip_b <= h * L / 2
    ineq = L * (L * L - n) >= 2 * n * h
    slack = L * (L * L - n) - 2 * n * h
    print(f'       {tag}: n={n}, L={float(L):.5f}, h={float(h):.5f}; admissible {adm}; hypothesis {hyp}; '
          f'covered/allowed per trapezoid (float display) ' +
          ', '.join(f'{k} {float(v):.4f}' for k, v in ratios.items()) +
          f'; bottom strip covered/(hL/2) {float(strip_b / (h * L / 2)):.4f}; '
          f'L(L^2-n)-2nh = {float(slack):.4f}')
    return adm, hyp, ok_trap and ok_strip and ineq, max(ratios.values())


def block_E1():
    print('E1 adversarial sharp-row frames (exact)')
    worst = Fr(0)
    for cs, K in (((Fr(21, 29), Fr(20, 29)), 2), ((Fr(21, 29), Fr(20, 29)), 3),
                  ((Fr(4, 5), Fr(3, 5)), 2), ((Fr(4, 5), Fr(3, 5)), 3),
                  ((Fr(12, 13), Fr(5, 13)), 3)):
        c, s = cs
        L = c + s + K / c
        h = s if 2 * s * s <= 1 else None
        sqs = frame_rows(L, cs, K)
        # interior fill: axis squares (allowed only away from F_h) and same-tilt squares
        greedy_fill(sqs, L, h, 40, [(Fr(1), Fr(0)), cs])
        adm, hyp, ok, wr = report_config(sqs, L, h, f'sin t={s}, K={K}')
        check(adm and hyp, f'construction admissible and satisfies the hypothesis (sin t = {s}, K = {K})')
        check(ok, 'per-trapezoid, per-strip and theorem inequalities all hold (no counterexample)')
        worst = max(worst, wr)
    print(f'       worst covered/allowed over E1 frames = {float(worst):.4f} (float display)')


def block_E2():
    print('E2 seeded random corner-heavy packings, per-wall hypothesis (exact)')
    rng = random.Random(20260922)
    L = Fr(4)
    h = Fr(3, 5)
    # tilts with sin(tilt) >= 3/5: theta in [36.87, 53.13] deg <=> r in [1/3, 1/2]
    good_r = [Fr(1, 3), Fr(1, 2), Fr(2, 5), Fr(3, 7), Fr(5, 12), Fr(4, 9), Fr(7, 16), Fr(9, 20), Fr(11, 24), Fr(13, 30)]
    bad_r = [Fr(0), Fr(1, 10), Fr(1, 5)]
    worst = Fr(0)
    ok_all = True
    trials = 40
    for trial in range(trials):
        sqs = []
        for _ in range(260):
            if rng.random() < 0.8:
                cs = rot(rng.choice(good_r))
            else:
                cs = rot(rng.choice(bad_r))
            Q0 = square(Fr(0), Fr(0), cs)
            lox = min(p[0] for p in Q0['V'])
            loy = min(p[1] for p in Q0['V'])
            # bias: hug the bottom wall, often also the left wall (corner)
            b = Fr(rng.randint(0, 40), 200)
            if rng.random() < 0.5:
                a = Fr(rng.randint(0, 40), 200)
            else:
                a = Fr(rng.randint(0, 800), 200)
            if rng.random() < 0.25:     # sometimes free placement in the lower half
                b = Fr(rng.randint(0, 400), 200)
            Q = square(a - lox, b - loy, cs)
            if not inside(Q, L):
                continue
            # per-wall hypotheses for bottom and left strips
            if (min(p[1] for p in Q['V']) < h or min(p[0] for p in Q['V']) < h) and sin_tilt(Q) < h:
                continue
            if all(interiors_disjoint(Q, P) for P in sqs):
                sqs.append(Q)
        tr = trapezoids(L, h)
        allowed = (h * L - h * h) - psi(L, h)
        for k in ('bottom', 'left'):
            cov = covered(sqs, tr[k])
            ok_all &= cov <= allowed
            worst = max(worst, cov / allowed)
        sb = covered(sqs, [(0, -1, 0), (0, 1, h)])
        sl = covered(sqs, [(-1, 0, 0), (1, 0, h)])
        ok_all &= sb <= h * L / 2 and sl <= h * L / 2
    check(ok_all, f'{trials} random packings: bottom/left trapezoid and strip bounds hold')
    print(f'       worst covered/allowed over E2 = {float(worst):.4f} (float display)')


def main():
    block_A()
    block_B()
    block_C()
    block_D()
    block_E1()
    block_E2()
    print('VERDICT: PASS' if PASS else 'VERDICT: FAIL')


if __name__ == '__main__':
    main()
