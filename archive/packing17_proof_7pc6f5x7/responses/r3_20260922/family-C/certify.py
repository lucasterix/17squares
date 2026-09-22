"""Exact (Fraction) certification of a candidate pair for the relaxation R(r, kappa).
Usage: python3 certify.py cand.json   (fields: z1,u1,z2,u2 as rational strings, r, breaks)
Prints every constraint with its exact violation; PASS iff all violations are 0.
"""
import sys, json
from fractions import Fraction as F
import pairgeom as pg


def fr(x):
    return F(x) if not isinstance(x, (list, tuple)) else tuple(F(t) for t in x)


def load(path):
    c = json.load(open(path))
    z1, u1, z2, u2 = fr(c["z1"]), fr(c["u1"]), fr(c["z2"]), fr(c["u2"])
    for u in (u1, u2):
        assert u[0] ** 2 + u[1] ** 2 == 1, "frame not on the unit circle"
    return (z1, u1), (z2, u2), int(c["r"]), tuple(F(t) for t in c["breaks"])


def certify(sq1, sq2, r, breaks, verbose=True):
    out = pg.evaluate(sq1, sq2, r, breaks, detail=True)
    bad = [(n, v) for n, v in out if v > 0]
    if verbose:
        for n, v in out:
            print(("VIOL " if v > 0 else "ok   ") + n + "  " + str(v))
        print("constraints checked:", len(out), " violated:", len(bad))
        print("RESULT:", "PASS (all exact violations are 0)" if not bad else "FAIL")
    return not bad, out


if __name__ == "__main__":
    sq1, sq2, r, br = load(sys.argv[1])
    certify(sq1, sq2, r, br)
