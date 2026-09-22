"""Adversarial exact tests of Lemma 3 (MW mixed-wall void) and of Remark 1 (all-apex / HALFVOID)
of TEAM-B-R01-VOIDBUDGET.  Dense "dropped" configurations (each square falls vertically until it
touches the floor or an earlier square; exact Minkowski-difference drop heights), so contacts,
non-apex bands (e_i > 0), corner squares with I_i(h) leaving W(h) and leaning squares all occur.
All decisions exact (Fraction).  TESTS, not proofs.

Replay: python teams/team-b/runs/20260922-01/struct-void-adv/attack_lemma3.py
"""
import random
from fractions import Fraction as F
from adv_geom import (rot_from_half_tan, square, tilt_SC, area, inter_area, interiors_disjoint,
                      clip_halfplane, chord)

rng = random.Random(9172026)


def hull(pts):
    pts = sorted(set(pts))
    if len(pts) <= 2:
        return pts

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def lift_needed(P, Q):
    """Q moves by (0,lam).  Return sup{lam : int P meets int(Q+(0,lam))} or None if never."""
    M = hull([(p[0] - q[0], p[1] - q[1]) for p in P for q in Q])
    if not (min(m[0] for m in M) < 0 < max(m[0] for m in M)):
        return None  # line x=0 misses the interior of the Minkowski difference
    ys = [m[1] for m in M if m[0] == 0]
    n = len(M)
    for i in range(n):
        (x1, y1), (x2, y2) = M[i], M[(i + 1) % n]
        if (x1 < 0 < x2) or (x2 < 0 < x1):
            ys.append(y1 + (0 - x1) * (y2 - y1) / (x2 - x1))
    return max(ys)


def drop_config(L, nsq, tilt_mode):
    placed = []
    tries = 0
    while len(placed) < nsq and tries < 60:
        tries += 1
        mode = tilt_mode if tilt_mode != 'mix' else rng.choice(['axis', 'near', 'mid', 'big'])
        if mode == 'axis':
            u = F(0)
        elif mode == 'near':
            u = F(rng.randint(-7, 7), 1000)
        elif mode == 'mid':
            u = F(rng.randint(60, 300), 1000) * rng.choice([1, -1])
        else:
            u = F(rng.randint(300, 414), 1000) * rng.choice([1, -1])
        c, s = rot_from_half_tan(u)
        Q0 = square(0, 0, c, s)
        wx = max(q[0] for q in Q0) - min(q[0] for q in Q0)
        if wx > L:
            continue
        r = rng.random()
        if r < 0.15:
            cx = -min(q[0] for q in Q0)            # flush with the left wall
        elif r < 0.3:
            cx = L - max(q[0] for q in Q0)         # flush with the right wall
        else:
            cx = -min(q[0] for q in Q0) + (L - wx) * F(rng.randint(0, 1000), 1000)
        Q = [(q[0] + cx, q[1]) for q in Q0]
        lam = -min(q[1] for q in Q)
        for P in placed:
            lh = lift_needed(P, Q)
            if lh is not None and lh > lam:
                lam = lh
        Q = [(q[0], q[1] + lam) for q in Q]
        if max(q[1] for q in Q) > L:
            continue
        assert all(interiors_disjoint(P, Q) for P in placed)
        placed.append(Q)
    return placed


def mw_check(L, sq, h, D_all=True):
    """Return (hyp_ok, bound, void) for the floor trapezoid T_b(h)."""
    Tb = [(F(0), F(0)), (L, F(0)), (L - h, h), (h, h)]
    meet = [P for P in sq if min(p[1] for p in P) < h]
    hyp = True
    g_int = []
    dsum = F(0)
    esum = F(0)
    for P in meet:
        b = min(p[1] for p in P)
        # tilt from the edge vector
        ex, ey = P[1][0] - P[0][0], P[1][1] - P[0][1]
        S, C = tilt_SC(ex, ey)
        if not h <= b + C:
            hyp = False
        I = chord(P, h)
        g_int.append(I)
        lower = clip_halfplane(P, F(0), F(1), h)
        d = h * (I[1] - I[0]) - area(lower)
        if (I[0] >= h and I[1] <= L - h) and D_all:
            dsum += d
        e = max(F(0), h - b - S)
        kap = S / C
        esum += 2 * kap * e * (h - e / 2)
    # g = |W(h) \ union I|
    ints = sorted((max(a, h), min(b2, L - h)) for a, b2 in g_int if min(b2, L - h) > max(a, h))
    cov = F(0)
    cur = None
    for a, b2 in ints:
        if cur is None or a > cur[1]:
            if cur:
                cov += cur[1] - cur[0]
            cur = [a, b2]
        else:
            cur[1] = max(cur[1], b2)
    if cur:
        cov += cur[1] - cur[0]
    g = (L - 2 * h) - cov
    bound = h * g + dsum - esum
    void = area(Tb) - sum(inter_area(P, Tb) for P in sq)
    return hyp, bound, void


def psi(L, h):
    return L * L * h / (2 * (L + 2 * h))


if __name__ == "__main__":
    fails = 0
    ntest = 0
    nhyp = 0
    tight = []
    for it in range(70):
        L = F(rng.choice([3, 4, 4, 5]), 1) + F(rng.randint(0, 999), 1000)
        mode = rng.choice(['mix', 'mix', 'mid', 'big', 'axis', 'near'])
        sq = drop_config(L, rng.randint(3, 9), mode)
        for h in (F(3, 10), F(1, 2), F(6686, 10000), F(7, 10), F(3, 4), F(9, 10)):
            if h > L / 2:
                continue
            hyp, bound, void = mw_check(L, sq, h)
            if not hyp:
                continue
            nhyp += 1
            ntest += 1
            if bound > void:
                fails += 1
                print("MW VIOLATION", it, float(L), float(h), float(bound), float(void))
            tight.append((void - bound, it, h))
    tight.sort()
    print(f"Lemma 3 (MW): {ntest} exact (config, h) tests with hypothesis satisfied; violations={fails}")
    print("  smallest slack void-bound:", [(float(x[0]), x[1], float(x[2])) for x in tight[:3]])
    # Remark 1 (all-apex): only squares with sin t >= h in the strip
    fr = 0
    nr = 0
    for it in range(40):
        L = F(4) + F(rng.randint(0, 999), 1000)
        sq = drop_config(L, rng.randint(4, 8), 'big')
        for h in (F(1, 2), F(6, 10), F(6686, 10000), F(7, 10)):
            meet = [P for P in sq if min(p[1] for p in P) < h]
            ok = True
            for P in meet:
                S, C = tilt_SC(P[1][0] - P[0][0], P[1][1] - P[0][1])
                if S < h:
                    ok = False
            if not ok:
                continue
            Tb = [(F(0), F(0)), (L, F(0)), (L - h, h), (h, h)]
            void = area(Tb) - sum(inter_area(P, Tb) for P in sq)
            nr += 1
            if psi(L, h) > void:
                fr += 1
                print("HALFVOID VIOLATION", it, float(L), float(h))
    print(f"Remark 1 (all-apex psi): {nr} exact tests; violations={fr}")
    fails += fr
    print("VERDICT:", "PASS" if fails == 0 else "FAIL")
