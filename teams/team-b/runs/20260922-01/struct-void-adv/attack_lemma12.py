"""Adversarial exact tests of Lemma 1 (corner triangle) and Lemma 2 (robust corner triangle)
of TEAM-B-R01-VOIDBUDGET.  Independent code (adv_geom.py), exact Fractions for every
decision.  Random sampling is seeded; these are TESTS / counterexample searches, not proofs.

Replay: python teams/team-b/runs/20260922-01/struct-void-adv/attack_lemma12.py
"""
import random
import sys
from fractions import Fraction as F
from adv_geom import (rot_from_half_tan, square, tilt_SC, area, inter_area, interiors_disjoint,
                      meets_interior, inside, corner_triangle, shrunk_triangle, frame_triangle, cross)

rng = random.Random(20260922)


def rand_frac(lo, hi, den=997):
    return F(lo) + (F(hi) - F(lo)) * F(rng.randint(0, den), den)


def beta(S, C, p, q):
    """sin(min(2t+2tau, pi/2))/8 exactly, tan tau = p/q."""
    s2t, c2t = 2 * S * C, C * C - S * S
    n = p * p + q * q
    s2u, c2u = F(2 * p * q, n), F(q * q - p * p, n)
    cos_sum = c2t * c2u - s2t * s2u
    if cos_sum <= 0:
        return F(1, 8)
    return (s2t * c2u + c2t * s2u) / 8


def place_K(A, B, O, c, s, k):
    """Unit square with edges parallel to (c,s),(-s,c) whose vertex farthest towards A+B-2O is k."""
    u = (c, s)
    v = (-s, c)
    uA = u if (u[0] * (A[0] - O[0]) + u[1] * (A[1] - O[1])) > 0 else (-u[0], -u[1])
    # leg O->A is parallel to u or v
    if cross(u, (A[0] - O[0], A[1] - O[1])) != 0:
        uA = v if (v[0] * (A[0] - O[0]) + v[1] * (A[1] - O[1])) > 0 else (-v[0], -v[1])
        vB = u if (u[0] * (B[0] - O[0]) + u[1] * (B[1] - O[1])) > 0 else (-u[0], -u[1])
    else:
        vB = v if (v[0] * (B[0] - O[0]) + v[1] * (B[1] - O[1])) > 0 else (-v[0], -v[1])
    k0 = k
    k1 = (k[0] - uA[0], k[1] - uA[1])
    k2 = (k[0] - uA[0] - vB[0], k[1] - uA[1] - vB[1])
    k3 = (k[0] - vB[0], k[1] - vB[1])
    return [k0, k1, k2, k3]


def sample_in_triangle(A, B, O, bias):
    # barycentric; bias pushes towards A or B or midpoint of AB
    while True:
        l1 = rand_frac(0, 1)
        l2 = rand_frac(0, 1)
        if l1 + l2 <= 1:
            break
    wa, wb, wo = 1 - l1 - l2, l1, l2
    if bias == 'A':
        wa, wb, wo = wa + F(7, 8) * (wb + wo), wb / 8, wo / 8
    elif bias == 'B':
        wa, wb, wo = wa / 8, wb + F(7, 8) * (wa + wo), wo / 8
    elif bias == 'M':
        wo = wo / 8
        rest = 1 - wo
        wa = rest * F(rng.randint(400, 600), 1000)
        wb = rest - wa
    return (wa * A[0] + wb * B[0] + wo * O[0], wa * A[1] + wb * B[1] + wo * O[1])


def run_case(uX, p, q, n_sigma=5, n_pos=60, label=""):
    cX, sX = rot_from_half_tan(uX)
    X = square(0, 0, cX, sX)
    S, C = tilt_SC(cX, sX)
    # condition cos t + 4 sin tau < 1  <=>  4 sin tau < 1 - C  <=> 16 p^2/(p^2+q^2) < (1-C)^2
    cond = (1 - C) > 0 and F(16 * p * p, p * p + q * q) < (1 - C) ** 2
    bet = beta(S, C, p, q)
    # near-axis half-angle tangents w with |tan sigma| <= p/q: tan sigma = 2w/(1-w^2)
    ws = []
    wmax = F(p, 2 * q)  # tan(2*atan(p/(2q))) = (p/q)/(1-p^2/(4q^2)) > p/q, so shrink
    while 2 * wmax / (1 - wmax * wmax) > F(p, q):
        wmax = wmax * F(999, 1000)
    for j in range(n_sigma):
        ws.append(-wmax + 2 * wmax * F(j, n_sigma - 1))
    stats = {"cond": cond, "kept": 0, "pairs": 0, "disjoint_pairs": 0, "maxfrac": F(0),
             "beta_viol": 0, "lemma1_viol": 0}
    for ei in range(4):
        A, B, O = corner_triangle(X, ei)
        Dm = list(shrunk_triangle(A, B, O, p, q))
        kept = []
        for w in ws:
            c, s = rot_from_half_tan(w)
            tri = frame_triangle(A, B, (F(0), F(0)), c, s)
            if tri is None:
                continue
            _, _, Os = tri
            for r in range(n_pos):
                bias = ['A', 'B', 'M', None][r % 4]
                k = sample_in_triangle(A, B, Os, bias)
                # also push k outward a little beyond the triangle sometimes (Lemma 1 says impossible)
                if r % 7 == 0:
                    k = (k[0] + (A[0] + B[0] - 2 * Os[0]) / 50, k[1] + (A[1] + B[1] - 2 * Os[1]) / 50)
                K = place_K(A, B, Os, c, s, k)
                if not interiors_disjoint(K, X):
                    continue
                Dsig = [A, B, Os]
                if meets_interior(K, Dsig):
                    # Lemma 1: far corner in Delta_sigma, intersection = corner rectangle, <= |Delta_sigma|/2
                    if not inside(k, Dsig):
                        stats["lemma1_viol"] += 1
                    if inter_area(K, Dsig) > area(Dsig) / 2:
                        stats["lemma1_viol"] += 1
                if meets_interior(K, Dm):
                    a = inter_area(K, Dm)
                    if a > bet:
                        stats["beta_viol"] += 1
                    fr = a / bet
                    if fr > stats["maxfrac"]:
                        stats["maxfrac"] = fr
                    kept.append((w, K))
        stats["kept"] += len(kept)
        for i1 in range(len(kept)):
            for i2 in range(i1 + 1, len(kept)):
                stats["pairs"] += 1
                if interiors_disjoint(kept[i1][1], kept[i2][1]):
                    stats["disjoint_pairs"] += 1
    print(f"{label} tilt~{float(S):.4f}(sin) tan tau={p}/{q} cond={cond} kept={stats['kept']} "
          f"pairs={stats['pairs']} disjoint_pairs={stats['disjoint_pairs']} "
          f"lemma1_viol={stats['lemma1_viol']} beta_viol={stats['beta_viol']} "
          f"max|K cap D-|/beta={float(stats['maxfrac']):.4f}")
    return stats


def targeted_pair(uX, p, q, verbose=True):
    """Extremal attempt: K1 with far corner at distance ~1e-3 from A, K2 from B (inside their own
    Delta_sigma), all four sign combinations of near-extreme rotations +-tau.  Reports how many
    configurations have both squares entering int Delta^- (exact) and how many of those are
    interior-disjoint (a counterexample to uniqueness)."""
    cX, sX = rot_from_half_tan(uX)
    X = square(0, 0, cX, sX)
    S, C = tilt_SC(cX, sX)
    wmax = F(p, 2 * q)
    while 2 * wmax / (1 - wmax * wmax) > F(p, q):
        wmax = wmax * F(9999, 10000)
    res = []
    for ei in range(4):
        A, B, O = corner_triangle(X, ei)
        Dm = [*shrunk_triangle(A, B, O, p, q)]
        best = None
        for w1 in (wmax, -wmax):
            for w2 in (wmax, -wmax):
                c1, s1 = rot_from_half_tan(w1)
                c2, s2 = rot_from_half_tan(w2)
                T1 = frame_triangle(A, B, (F(0), F(0)), c1, s1)
                T2 = frame_triangle(A, B, (F(0), F(0)), c2, s2)
                # corners very close to A resp. B (inside Delta_sigma), slightly towards O
                eps = F(1, 1000)
                k1 = tuple(A[j] * (1 - 2 * eps) + T1[2][j] * eps + B[j] * eps for j in range(2))
                k2 = tuple(B[j] * (1 - 2 * eps) + T2[2][j] * eps + A[j] * eps for j in range(2))
                K1 = place_K(A, B, T1[2], c1, s1, k1)
                K2 = place_K(A, B, T2[2], c2, s2, k2)
                ok1 = interiors_disjoint(K1, X) and meets_interior(K1, Dm)
                ok2 = interiors_disjoint(K2, X) and meets_interior(K2, Dm)
                disj = interiors_disjoint(K1, K2)
                res.append((ei, float(w1), float(w2), ok1, ok2, disj))
    bad = [r for r in res if r[3] and r[4] and r[5]]
    both = sum(1 for r in res if r[3] and r[4])
    if verbose:
        print(f"targeted tan tau={p}/{q} sin t={float(S):.4f}: configs={len(res)} both-enter={both} "
              f"both-enter-and-disjoint={len(bad)}")
    return bad


def sharp_example():
    """Lemma 1 equality case: axis-parallel K with far corner at the midpoint of e (exact)."""
    c, s = rot_from_half_tan(F(1, 3))            # tilt with tan = 3/4
    X = square(0, 0, c, s)
    worst = 0
    for ei in range(4):
        A, B, O = corner_triangle(X, ei)
        M = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
        K = place_K(A, B, O, F(1), F(0), M)
        D = [A, B, O]
        ok = interiors_disjoint(K, X) and inter_area(K, D) == area(D) / 2
        worst += not ok
    print(f"Lemma 1 sharpness (corner at midpoint of e, 4 edges): exact equality |K cap D| = |D|/2 "
          f"and K, X interior-disjoint: {worst == 0}")
    return worst == 0


def box_inclusion():
    """Lemma 2 step: for |tan sigma'| <= 1/64 the unit square k - [0,1]u - [0,1]v, u = (cos, sin),
    v = (-sin, cos), contains the closed box k + [-1+2|sin|, -|sin|]^2 (which contains the box with
    s = sin tau).  Exact check of the 4 box corners for 41 rational rotations incl. near-extreme."""
    wmax = F(1, 128)
    while 2 * wmax / (1 - wmax * wmax) > F(1, 64):
        wmax = wmax * F(99999, 100000)
    bad = 0
    for j in range(41):
        w = -wmax + 2 * wmax * F(j, 40)
        c, s = rot_from_half_tan(w)
        K = [(F(0), F(0)), (-c, -s), (-c + s, -s - c), (s, -c)]
        a = abs(s)
        for x in (-1 + 2 * a, -a):
            for y in (-1 + 2 * a, -a):
                if not inside((x, y), K):
                    bad += 1
    print(f"Lemma 2 box inclusion k+[-1+2s,-s]^2 in K (41 rotations, exact): violations={bad}")
    return bad == 0


if __name__ == "__main__":
    fails = 0
    if not sharp_example():
        fails += 1
    if not box_inclusion():
        fails += 1
    # (1) the corollary's regime: tan tau = 1/64, owner tilts from t0 (tan 3/4) to 45 deg
    #     half-angle tangent of 36.87 deg is 1/3; of 45 deg is sqrt2-1 ~ 0.4142
    for uX in (F(1, 3), F(7, 20), F(19, 50), F(41, 100), F(2071, 5000)):
        st = run_case(uX, 1, 64, n_sigma=5, n_pos=48, label="L2[1/64]")
        if st["cond"] and (st["disjoint_pairs"] or st["beta_viol"]):
            fails += 1
        if st["lemma1_viol"]:
            fails += 1
        if targeted_pair(uX, 1, 64):
            fails += 1
    # (2) stress: large tau with the condition barely satisfied (tan tau=1/16, t close to 45 deg)
    for uX in (F(2, 5), F(41, 100), F(207, 500)):
        st = run_case(uX, 1, 16, n_sigma=5, n_pos=48, label="L2[1/16]")
        if st["cond"] and (st["disjoint_pairs"] or st["beta_viol"]):
            fails += 1
        if st["lemma1_viol"]:
            fails += 1
        bad = targeted_pair(uX, 1, 16)
        if st["cond"] and bad:
            fails += 1
    # (3) outside the hypothesis (information only: where does uniqueness really fail?)
    for (uX, p, q) in ((F(1, 5), 1, 16), (F(1, 4), 1, 8)):
        st = run_case(uX, p, q, n_sigma=5, n_pos=24, label="INFO(outside hyp)")
        targeted_pair(uX, p, q)
    print("LEMMA12 FAILS:", fails)
    print("VERDICT:", "PASS" if fails == 0 else "FAIL")
