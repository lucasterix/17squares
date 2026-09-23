"""Rationalise a float record of xsearch.py and decide it EXACTLY with xcheck.py (own code).
Rotations: t = tan(theta/2) rounded to a rational, (c,s) = ((1-t^2)/(1+t^2), 2t/(1+t^2)) exactly on the circle;
core squares (k < 15) get |t| <= 1/129 so that |s|/c = 2|t|/(1-t^2) <= 1/64 (certified class membership).
Centres rounded to denominators <= 10^9 and scaled by (1+eta) about the origin, then translated so the vertex
bounding box starts at 0; L := larger side. Decision by xcheck.admissible (containment + SAT + clip area).
Usage: /opt/homebrew/bin/python3 xexact.py <records.jsonl> [eta=1/10^6]
Only records with a stored configuration "X" (L <= 4.7071) are processed.
"""
import json, math, sys
from fractions import Fraction as Fr
import xcheck as C


def rationalise(X, eta):
    sq = []
    for k in range(17):
        x, y, p = X[3 * k], X[3 * k + 1], X[3 * k + 2]
        th = math.sin(p) / 64 if k < 15 else p
        t = Fr(math.tan(th / 2)).limit_denominator(10 ** 8)
        if k < 15 and abs(t) > Fr(1, 129):
            t = Fr(1, 129) if t > 0 else Fr(-1, 129)
        c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
        sq.append([Fr(x).limit_denominator(10 ** 9) * (1 + eta), Fr(y).limit_denominator(10 ** 9) * (1 + eta), c, s])
    xs = [v[0] for q in sq for v in C.verts(*q)]
    ys = [v[1] for q in sq for v in C.verts(*q)]
    x0, y0 = min(xs), min(ys)
    L = max(max(xs) - x0, max(ys) - y0)
    return [(q[0] - x0, q[1] - y0, q[2], q[3]) for q in sq], L


if __name__ == "__main__":
    eta = Fr(sys.argv[2]) if len(sys.argv) > 2 else Fr(1, 10 ** 6)
    for line in open(sys.argv[1]):
        r = json.loads(line)
        if "X" not in r:
            continue
        sq, L = rationalise(r["X"], eta)
        ok, why = C.admissible(sq, L)
        le, gt, und, _ = C.classify(sq)
        print(r["fam"], r["seed"], "float L=%.7f" % r["L"], "| exact L=%.9f" % float(L), "admissible" if ok else why,
              "| certified <=1/64: %d" % le, "| L<=V" if L <= C.V else "| L>V",
              "| L<4+1/sqrt2" if (L < 4 or (L - 4) ** 2 < Fr(1, 2)) else "| L>=4+1/sqrt2")
