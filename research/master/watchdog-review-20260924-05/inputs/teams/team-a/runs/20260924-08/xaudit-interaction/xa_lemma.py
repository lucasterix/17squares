"""xa_lemma.py -- auditor's exact checks of the numerical facts behind Lemma ATC and exact random tests of
its statements (i)-(v) and of TS2 on actual (rational) near-axis squares.  Own code.

Numerics re-derived (0 <= x <= eps = 1/64; Taylor bounds with alternating remainders):
  cos x >= 1 - x^2/2,  sin x <= x,  sin x >= x - x^3/6,  tan x = sin x/cos x <= x/(1 - x^2/2).
  F1  cos x - sin x >= 1 - eps^2/2 - eps = 8063/8192 > s        (flat zone strictly wider than the core)
  F2  tan x <= 128/8191 < 1/63                                     (slope)
  F3  s (cos x + sin x) <= s (1 + eps) < 1                         (closed core inside the open square)
  F5  1 - eps - eps^2/2 - eps^3/6 > s                              (accepted core value, re-check only)
Random tests (exact): rational rotations with |m| <= 1/128, so |tau| = 2 atan|m| <= 2|m| <= 1/64.
Usage: /opt/homebrew/bin/python3 xa_lemma.py   -> XA LEMMA PASS
"""
import random
from fractions import Fraction as Fr

from xa_geom import V, S, EPS, Square, chord, separated


def numerics():
    ok = True
    f1 = 1 - EPS ** 2 / 2 - EPS
    ok &= f1 == Fr(8063, 8192) and f1 > S
    f2 = EPS / (1 - EPS ** 2 / 2)
    ok &= f2 == Fr(128, 8191) and f2 < Fr(1, 63)
    ok &= S * (1 + EPS) < 1
    ok &= 1 - EPS - EPS ** 2 / 2 - EPS ** 3 / 6 > S
    # (i) via (v): the chord (y_B, y_B + 1/cos) contains [C_y - s/2, C_y + s/2] as soon as
    #     (s/2)|tan| + 1/2 < 1/(2 cos) + ... ; sufficient: s/2 * (1/63) + s/2 < 1/2 (cos <= 1)
    ok &= S / 2 * Fr(1, 63) + S / 2 < Fr(1, 2)
    print("F1 margin %s, F2 %s < 1/63, F3 %s < 1, F5 margin %s" % (
        float(f1 - S), f2, S * (1 + EPS), float(1 - EPS - EPS ** 2 / 2 - EPS ** 3 / 6 - S)))
    return ok


def random_tests(n=400, seed=924):
    rnd = random.Random(seed)
    bad = 0
    for it in range(n):
        m = Fr(rnd.randint(0, 10 ** 6), 128 * 10 ** 6)
        g = rnd.choice((-1, 1))
        cx = Fr(rnd.randint(10 ** 6, 3 * 10 ** 6), 10 ** 6)
        cy = Fr(rnd.randint(10 ** 6, 3 * 10 ** 6), 10 ** 6)
        A = Square.from_half_tan(cx, cy, m, g, "A")
        c, a = A.c, A.a
        tan = a / c
        for _ in range(6):
            # line meeting the open core: |t - cx| < s/2 (include near-boundary offsets)
            r = Fr(rnd.randint(-10 ** 6 + 1, 10 ** 6 - 1), 10 ** 6)
            for axis in ('v', 'h'):
                t = (cx if axis == 'v' else cy) + r * S / 2
                ch = chord(A, axis, t)
                if axis == 'v':
                    yB = cy + (t - cx) * tan - 1 / (2 * c)
                    core = (cy - S / 2, cy + S / 2)
                else:
                    # transposed: x_L(t) = cx - (t - cy) tan - 1/(2c) for the rotation (c, a)
                    yB = cx - (t - cy) * tan - 1 / (2 * c)
                    core = (cx - S / 2, cx + S / 2)
                exp = (yB, yB + 1 / c)
                if ch != exp:
                    bad += 1
                    print("FORMULA FAIL", it, axis, t, ch, exp)
                if not (ch[0] < core[0] and core[1] < ch[1]):
                    bad += 1
                    print("ANCHOR FAIL", it, axis)
                if not (ch[1] - ch[0] >= 1 and abs(tan) < Fr(1, 63)):
                    bad += 1
                    print("LENGTH/SLOPE FAIL", it)
    return bad == 0


def ts2_tight_example():
    """Actual interior-disjoint configuration realising TS2 almost with equality: A with m = 1/128
    (tilt < 1/64), T sharing A's bottom edge, T' sharing A's top edge (same rotation), lines t, t' at
    the two ends of the core.  Margin must be >= 0 and small."""
    m = Fr(1, 128)
    A = Square.from_half_tan(2, 2, m, 1, "A")
    u, v = A.u(), A.v()
    T = Square(A.x - v[0], A.y - v[1], A.c, A.a, "T")        # translate by -v: shares the bottom edge
    Tp = Square(A.x + v[0], A.y + v[1], A.c, A.a, "Tp")      # translate by +v: shares the top edge
    assert separated(A, T) and separated(A, Tp) and separated(T, Tp)
    best = None
    for (t, tp) in ((A.x + S / 2 - Fr(1, 10 ** 9), A.x - S / 2 + Fr(1, 10 ** 9)),
                    (A.x - S / 2 + Fr(1, 10 ** 9), A.x + S / 2 - Fr(1, 10 ** 9))):
        cT, cP = chord(T, 'v', t), chord(Tp, 'v', tp)
        mg = cP[0] - cT[1] - 1 + abs(t - tp) / 63
        best = mg if best is None or mg < best else best
    print("TS2 tight example (actual, rational): min margin %.3e (>= 0 required)" % float(best))
    return best >= 0


def main():
    ok = numerics()
    ok &= random_tests()
    ok &= ts2_tight_example()
    print("XA LEMMA PASS" if ok else "XA LEMMA FAIL")


if __name__ == "__main__":
    main()
