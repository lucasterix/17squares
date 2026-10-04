"""Randomised EXACT sanity tests (not proofs) for COUPLED.tex Remark 1 / Thm 10 (sign-blindness of
chord profiles in the four directions) and Thm 12 (four concurrent sign-aware directions).
The proofs are checked by hand in AUDIT.md; this only guards against transcription slips.
python adv_theorems.py [N]
"""
import sys, random
from fractions import Fraction as F
import adv_check as A

HALF = F(1, 2)


def rand_rot(rnd):
    # rational point on the unit circle with 0 < theta < pi/4 (c > s > 0)
    while True:
        m, n = rnd.randrange(2, 400), rnd.randrange(1, 400)
        if m <= n:
            continue
        c, s = F(m * m - n * n, m * m + n * n), F(2 * m * n, m * m + n * n)
        if c > s > 0:
            return c, s


def chord(P, n, t):
    lo, hi = A.support(P, n)
    if not (lo < t < hi):
        return F(0)
    a, b = A.closed_chord(P, n, t)
    return b - a


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 500
    rnd = random.Random(7)
    fails_sign = 0
    fails_four = 0
    for _ in range(N):
        c, s = rand_rot(rnd)
        if rnd.random() < 0.5:
            c, s = s, c          # also tilts in (pi/4, pi/2)
        P = A.ccw(A.square_vertices(F(0), F(0), c, s))
        M = A.ccw(A.square_vertices(F(0), F(0), c, -s))
        for n in A.NORMALS:
            t = F(rnd.randrange(-800, 800), 1000)
            if chord(P, n, t) != chord(M, n, t):
                fails_sign += 1
        # Theorem 12 in the reduced frame 0 < theta < pi/4
        c, s = rand_rot(rnd)
        a, b = (c - s) / 2, s
        while True:
            xi, eta = F(rnd.randrange(-800, 800), 1000), F(rnd.randrange(-800, 800), 1000)
            if abs(c * xi + s * eta) < HALF and abs(-s * xi + c * eta) < HALF:
                break
        X, H = max(abs(xi), a), max(abs(eta), a)
        Sg, Dl = max(abs(xi + eta), b), max(abs(xi - eta), b)
        # achievable window half-lengths (Cor. 7 in each family's own units)
        ok_w = (a <= X < (c + s) / 2) and (a <= H < (c + s) / 2) and (b <= Sg < c) and (b <= Dl < c)
        # K = {|x|<=X, |y|<=H, |x+y|<=Sg, |x-y|<=Dl}: clip a big box by the 8 half-planes
        big = [(F(-3), F(-3)), (F(3), F(-3)), (F(3), F(3)), (F(-3), F(3))]
        K = big
        for (nx, ny, r) in [(1, 0, X), (0, 1, H), (1, 1, Sg), (1, -1, Dl)]:
            for sg in (1, -1):
                # half-plane sg*(nx x + ny y) <= r, as a CCW clip edge
                d = (-sg * ny, sg * nx)
                if nx * nx + ny * ny == 1:
                    p0 = (sg * nx * r, sg * ny * r)
                else:
                    p0 = (sg * nx * r / 2, sg * ny * r / 2)
                a0 = (p0[0] + 10 * d[0], p0[1] + 10 * d[1])
                a1 = (p0[0] - 10 * d[0], p0[1] - 10 * d[1])
                # choose orientation so that the origin side is kept
                side0 = (a1[0] - a0[0]) * (0 - a0[1]) - (a1[1] - a0[1]) * (0 - a0[0])
                edge = [a0, a1] if side0 >= 0 else [a1, a0]
                K = clip_half(K, edge)
        inside = all(abs(c * x + s * y) < HALF and abs(-s * x + c * y) < HALF for (x, y) in K)
        v0in = abs(xi) <= X and abs(eta) <= H and abs(xi + eta) <= Sg and abs(xi - eta) <= Dl
        if not (ok_w and inside and v0in):
            fails_four += 1
    print("sign-blindness chord equalities failed:", fails_sign, "of", 4 * N)
    print("Theorem 12 instances failed:", fails_four, "of", N)


def clip_half(poly, edge):
    (ax, ay), (bx, by) = edge
    out = []
    n = len(poly)
    for j in range(n):
        P, Q = poly[j], poly[(j + 1) % n]
        sp = (bx - ax) * (P[1] - ay) - (by - ay) * (P[0] - ax)
        sq = (bx - ax) * (Q[1] - ay) - (by - ay) * (Q[0] - ax)
        if sp >= 0:
            out.append(P)
        if (sp > 0 > sq) or (sp < 0 < sq):
            lam = sp / (sp - sq)
            out.append((P[0] + lam * (Q[0] - P[0]), P[1] + lam * (Q[1] - P[1])))
    return out


if __name__ == "__main__":
    main()
