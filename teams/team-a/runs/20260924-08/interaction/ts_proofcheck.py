"""ts_proofcheck.py -- exact rational checks of the numerical facts used in the proof of Lemma ATC.

Own code (worker `interaction`, Team A run 20260924-08).  Fractions only.  eps = 1/64.
Elementary bounds used (0 < x < 1):  sin x <= x,  cos x >= 1 - x^2/2,  sin x >= x - x^3/6,
cos x <= 1,  tan x = sin x / cos x <= x / (1 - x^2/2).

  F1 (flat zone)      cos t - sin t >= 1 - eps^2/2 - eps = 8063/8192 > s   for 0 <= t <= eps
                      (cos t - sin t is decreasing on [0, pi/4]); so every vertical line meeting the open
                      core of a square of unsigned tilt <= eps crosses exactly its two near-horizontal edges.
  F2 (slope)          tan t <= tan eps <= eps/(1 - eps^2/2) = 128/8191 < 1/63.
  F3 (closed core)    s * (cos t + sin t) <= s * (1 + eps) < 1: the closed centred core of side s lies in the
                      open square (support half-width of the core along an edge normal is s w / 2 < 1/2).
  F4 (unit chord)     chord through the core = 1/cos t >= 1 (flat zone) -- no numerics needed.
  F5 (core lemma, re-check of the accepted value)  1 - eps - eps^2/2 - eps^3/6 > s.

Usage:  /opt/homebrew/bin/python3 ts_proofcheck.py   -> TS PROOFCHECK PASS
"""
from fractions import Fraction as Fr

V = Fr(11689, 2500)
S = Fr(3937, 4000)
E = Fr(1, 64)


def main():
    ok = True
    f1 = 1 - E * E / 2 - E
    ok &= f1 == Fr(8063, 8192) and f1 > S
    print("F1 flat zone: 1 - eps^2/2 - eps = %s > s = %s : %s (margin %s)" % (f1, S, f1 > S, f1 - S))
    f2 = E / (1 - E * E / 2)
    ok &= f2 == Fr(128, 8191) and f2 < Fr(1, 63)
    print("F2 slope: eps/(1-eps^2/2) = %s < 1/63 : %s" % (f2, f2 < Fr(1, 63)))
    f3 = S * (1 + E)
    ok &= f3 < 1
    print("F3 closed core: s(1+eps) = %s < 1 : %s" % (f3, f3 < 1))
    f5 = 1 - E - E * E / 2 - E ** 3 / 6
    ok &= f5 > S
    print("F5 core lemma value: %s > s : %s (margin %s)" % (f5, f5 > S, f5 - S))
    d = V - 4 * S
    ok &= d == Fr(3693, 5000) and S > d
    print("s > d:", S > d)
    print("TS PROOFCHECK PASS" if ok else "TS PROOFCHECK FAIL")


if __name__ == "__main__":
    main()
