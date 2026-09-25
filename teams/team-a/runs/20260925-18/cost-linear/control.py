#!/usr/bin/env python3
"""cost-linear exact control for CAP-LINEAR-OBSTRUCTION (A-029, lens 3).

Written by a NON-AUTHOR after the written derivation (REPORT.txt).
Fraction arithmetic only; no floats in any check. Independent of the master's
replay.py / REPLAY.json (not opened).

Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260925-18/cost-linear/control.py
"""
from fractions import Fraction as F

V = F(3, 4)


def fam(t):
    c = (1 - t * t) / (1 + t * t)
    s = 2 * t / (1 + t * t)
    x = (2 - t) / (2 * (1 - t * t))
    return c, s, x


def square(z, a1, a2):
    """Closed unit square: centre z, orthonormal axes a1, a2 (exact)."""
    return {"z": z, "a": (a1, a2),
            "V": [(z[0] + e1 * a1[0] / 2 + e2 * a2[0] / 2,
                   z[1] + e1 * a1[1] / 2 + e2 * a2[1] / 2)
                  for e1, e2 in ((1, 1), (1, -1), (-1, -1), (-1, 1))]}


def dot(u, w):
    return u[0] * w[0] + u[1] * w[1]


def sat(A, B):
    """Exact separating-axis test with the 4 edge normals (unnormalised is fine).
    Returns (disjoint_interiors, min_gap_sign) where gap >= 0 on some axis
    means interiors disjoint; gap == 0 is boundary contact."""
    best = None
    for n in A["a"] + B["a"]:
        pa = [dot(n, P) for P in A["V"]]
        pb = [dot(n, P) for P in B["V"]]
        gap = max(min(pb) - max(pa), min(pa) - max(pb))
        best = gap if best is None or gap > best else best
    return best >= 0, best


def clip_area(poly, n, k):
    """Area of convex polygon intersected with {X : n.X >= k}, exact."""
    out = []
    m = len(poly)
    for i in range(m):
        P, Q = poly[i], poly[(i + 1) % m]
        fp, fq = dot(n, P) - k, dot(n, Q) - k
        if fp >= 0:
            out.append(P)
        if (fp > 0 and fq < 0) or (fp < 0 and fq > 0):
            lam = fp / (fp - fq)
            out.append((P[0] + lam * (Q[0] - P[0]), P[1] + lam * (Q[1] - P[1])))
    a = F(0)
    for i in range(len(out)):
        P, Q = out[i], out[(i + 1) % len(out)]
        a += P[0] * Q[1] - P[1] * Q[0]
    return abs(a) / 2


def cross(u, w):
    return u[0] * w[1] - u[1] * w[0]


ok = True
for t in (F(1, 10), F(1, 20), F(1, 37), F(1, 100), F(1, 1000)):
    c, s, x = fam(t)
    o, p, r, q = (F(0), F(0)), (x, -V), (-V, x), (F(-1), F(-1))
    So = square(o, (F(1), F(0)), (F(0), F(1)))
    Sp = square(p, (c, -s), (s, c))
    Sr = square(r, (c, s), (-s, c))
    Sq = square(q, (F(1), F(0)), (F(0), F(1)))
    chk = {}
    chk["frames"] = c * c + s * s == 1 and c > s > 0
    chk["x-range"] = F(19, 20) <= x < 1
    chk["sep-op"] = x * c + V * s == (1 + c + s) / 2
    chk["sep-or"] = V * s + x * c == (1 + c + s) / 2
    chk["sep-pr"] = x + V - c > 0
    g_op, g_or, g_pr = sat(So, Sp)[1], sat(So, Sr)[1], sat(Sp, Sr)[1]
    chk["SAT"] = g_op == 0 and g_or == 0 and g_pr > 0
    d_op, d_or, d_pr = dot(p, p), dot(r, r), dot((p[0]-r[0], p[1]-r[1]), (p[0]-r[0], p[1]-r[1]))
    chk["dists"] = 1 <= d_op <= 2 and 1 <= d_or <= 2 and d_pr > 2
    Delta = abs(cross(p, r)) / 2
    chk["Delta"] = 0 < Delta < F(1, 2) and Delta == (x * x - V * V) / 2
    chk["obtuse"] = dot(p, r) < 0
    # A_o: part of S_o on far side of line pr (away from o); line pr: X+Y = x - V
    k = x - V
    Ao = clip_area(So["V"], (F(1), F(1)), k)
    chk["Ao"] = Ao == (1 - x + V) ** 2 / 2
    S = F(1, 2) - Delta - Ao
    closed = t * (1 - 2 * t) * (1 - 2 * t + 3 * t * t) / (8 * (1 - t * t) ** 2)
    chk["shortfall"] = S == (1 - x) * (x - V) == closed and S > 0
    # epsilon = 4 arctan t, bracketed rationally: 4t - 4t^3/3 <= eps <= 4t
    lo, hi = S / (4 * t), S / (4 * t - 4 * t ** 3 / 3)
    chk["ratio<1/32"] = hi < F(1, 32)
    # four-centre embedding with q = (-1,-1): packing, o interior, only opr deficient
    gq = [sat(Sq, X)[1] for X in (So, Sp, Sr)]
    chk["q-pack"] = gq[0] == 0 and gq[1] > 0 and gq[2] > 0
    def side(a, b, z):
        return cross((b[0]-a[0], b[1]-a[1]), (z[0]-a[0], z[1]-a[1]))
    inside = all(side(a, b, o) * side(a, b, cc) > 0
                 for a, b, cc in ((p, r, q), (q, p, r), (r, q, p)))
    chk["o-interior"] = inside
    A_opq, A_oqr = abs(cross(p, q)) / 2, abs(cross(q, r)) / 2
    chk["others-not-deficient"] = A_opq > F(1, 2) and A_oqr > F(1, 2)
    good = all(chk.values())
    ok &= good
    print(f"t={t}: {'PASS' if good else 'FAIL'} "
          + " ".join(k_ for k_, v_ in chk.items() if not v_)
          + f" | shortfall={S} ~{float(S):.6e} | S/(4t) in [{float(lo):.6f},{float(hi):.6f}]"
          + f" (1/32={1/32:.6f}; floats display only)")
print("ALL PASS" if ok else "SOME FAIL")
