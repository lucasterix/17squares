"""xa_tanbounds.py -- adversary's exact check that the producer's stored tangent bounds are outward
(m1 <= tan(a deg), m2 >= tan(b deg)) for every certificate file in ../rd-area/certs/, using own
bracketing: pi in [PI_LO, PI_HI] (own Machin bracket), and alternating sin/cos series with 25 terms
(partial sums bracket the value for 0 <= x <= 1).  Also re-checks the adversary's own tan_upper.
Replay: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 xa_tanbounds.py
"""
import json, glob, os, math
from fractions import Fraction as Fr
from xa_kernel import PI_LO, PI_HI, tan_upper

HERE = os.path.dirname(os.path.abspath(__file__))

def sc_bracket(x, n=25):
    s = [Fr(0)]; c = [Fr(0)]
    for k in range(n):
        s.append(s[-1] + (-1) ** k * x ** (2 * k + 1) / math.factorial(2 * k + 1))
        c.append(c[-1] + (-1) ** k * x ** (2 * k) / math.factorial(2 * k))
    return (min(s[-1], s[-2]), max(s[-1], s[-2])), (min(c[-1], c[-2]), max(c[-1], c[-2]))

def tan_lower(deg):
    if deg == 0:
        return Fr(0)
    x = Fr(deg) * PI_LO / 180
    (sl, sh), (cl, ch) = sc_bracket(x)
    return sl / ch

def tan_higher(deg):
    x = Fr(deg) * PI_HI / 180
    (sl, sh), (cl, ch) = sc_bracket(x)
    return sh / cl

def main():
    ok = True
    for f in sorted(glob.glob(os.path.join(HERE, "..", "rd-area", "certs", "T*.json"))):
        J = json.load(open(f))
        a, b = Fr(J["a"]), Fr(J["b"])
        o1 = Fr(J["m1"]) <= tan_lower(a)
        o2 = Fr(J["m2"]) >= tan_higher(b)
        ok &= o1 and o2
        print(f"{os.path.basename(f):14s} [{J['a']}, {J['b']}] deg: m1 <= tan(a): {o1}, m2 >= tan(b): {o2}")
    own = all(tan_upper(Fr(d)) >= tan_higher(Fr(d)) for d in ("7.5", "8.28", "9"))
    print("own tan_upper(7.5, 8.28, 9) >= tan:", own)
    print("XA_TANBOUNDS:", "ALL OK" if (ok and own) else "FAILURE")

if __name__ == "__main__":
    main()
