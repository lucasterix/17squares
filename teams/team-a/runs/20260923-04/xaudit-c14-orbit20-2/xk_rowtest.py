"""xk_rowtest.py -- exact CONTACT tests of the row families on actual square pairs (xaudit-c14-orbit20-2).

Direction test "actual pair with disjoint interiors => row disjunction", at the tightest configurations: two
squares placed exactly in CONTACT along a random direction d.  All rotations are rational (tan of half-angles
rational), so every quantity is an exact Fraction.  For convex polygons A, B with normals N (edge normals of both),
interiors are disjoint iff lambda |n.d| >= h_A(n) + h_B(n) for some n in N (separating axis theorem), so the
contact distance along d is  lambda* = min_n (h_A(n) + h_B(n)) / |n.d|  (over n with n.d != 0).
The rows are evaluated with the auditor's kernel (xk_verify.Node.row) at a DEGENERATE tilt box (exact, and the
strictest K).  Families tested:
  ta (Lemma S2): T square (tilt t in (1/64, pi/4], sign +-) vs full A square (|tau| <= 1/64), 12 options;
  aa (Lemma S1): two A squares, 8 options;
  tt: two T squares, 8 options;
  tc: T square vs the axis-parallel core of side s centred at the A centre, 8 options.
Each case must have best-option slack >= 0.  Usage: python3 xk_rowtest.py [N]"""
import os
import random
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xk_verify as XV   # noqa: E402
from xk_core import Tilt, S  # noqa: E402


def rot(r):
    """(cos, sin) of 2 atan(r), exact."""
    return ((1 - r * r) / (1 + r * r), 2 * r / (1 + r * r))


def frame(cs):
    c, s_ = cs
    return [(c, s_), (-s_, c)]


def hw(fr, n, side=F(1)):
    return side * (abs(n[0] * fr[0][0] + n[1] * fr[0][1]) + abs(n[0] * fr[1][0] + n[1] * fr[1][1])) / 2


def contact(frA, sA, frB, sB, d):
    best = None
    for n in frA + frB:
        nd = abs(n[0] * d[0] + n[1] * d[1])
        if nd == 0:
            continue
        lam = (hw(frA, n, sA) + hw(frB, n, sB)) / nd
        best = lam if best is None or lam < best else best
    return best


class Fake:
    def __init__(self, tilts, ncores):
        self.T, self.N, self.strong = tilts, len(tilts), {"aa", "ta"}
        self.cvar = {f"c{q}": 2 * self.N + 2 * q for q in range(ncores)}


def bestslack(node, prefix, opts):
    return max(node.row(f"{prefix}:{o}")[1] for o in opts)


TAO = ["u+", "u-", "v+", "v-"] + [p + a + b for p in "xy" for a in "+-" for b in "+-"]
AAO = [p + a + b for p in "xy" for a in "+-" for b in "+-"]
TCO = ["xr", "xl", "yu", "yd", "u+", "u-", "v+", "v-"]


def rand_m(rng):
    # tan(t/2) with t in (1/64, pi/4]: m in (tan(1/128), sqrt2-1]; sample in [1/127, 41421/100000] plus edge cases
    k = rng.random()
    if k < 0.1:
        return F(1, 127)
    if k < 0.2:
        return F(41421, 100000)
    return F(rng.randint(10 ** 6 // 127 + 1, 41421 * 10), 10 ** 6)


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    if len(sys.argv) > 2 and sys.argv[2] == "ends":       # T tilts only at the domain ends m = 1/128, 41422/100000
        global rand_m
        rand_m = lambda rng: F(1, 128) if rng.random() < 0.5 else F(41422, 100000)
    rng = random.Random(20260924)
    mins = {"ta": None, "aa": None, "tt": None, "tc": None}
    for it in range(N):
        m1, m2 = rand_m(rng), rand_m(rng)
        s1, s2 = rng.choice((1, -1)), rng.choice((1, -1))
        T1, T2 = Tilt(m1, m1, s1), Tilt(m2, m2, s2)
        fr1 = [(T1.u[0][0], T1.u[1][0]), (T1.v[0][0], T1.v[1][0])]
        fr2 = [(T2.u[0][0], T2.u[1][0]), (T2.v[0][0], T2.v[1][0])]
        # A squares with |tau| <= 1/64: tan(tau/2) = r, |r| <= 1/128 gives |tau| <= 2|r| <= 1/64
        rA = F(rng.randint(-10 ** 5, 10 ** 5), 128 * 10 ** 5)
        rB = F(rng.randint(-10 ** 5, 10 ** 5), 128 * 10 ** 5)
        frA, frB = frame(rot(rA)), frame(rot(rB))
        dd = frame(rot(F(rng.randint(-10 ** 6, 10 ** 6), 10 ** 6)))[0]     # random unit direction (half-plane)
        if rng.random() < 0.5:
            dd = (-dd[0], -dd[1])
        # layout: T1, T2, A, B centres; variables T1 (0,1), T2 (2,3), cores c0 (4,5), c1 (6,7)
        C = (F(2), F(2))
        lam_ta = contact(fr1, F(1), frA, F(1), dd)
        z1 = (C[0] - lam_ta * dd[0], C[1] - lam_ta * dd[1])           # T1 touching A
        lam_aa = contact(frA, F(1), frB, F(1), dd)
        Bc = (C[0] + lam_aa * dd[0], C[1] + lam_aa * dd[1])           # B touching A
        lam_tt = contact(fr1, F(1), fr2, F(1), dd)
        z2 = (z1[0] - lam_tt * dd[0], z1[1] - lam_tt * dd[1])         # T2 touching T1 (on the far side)
        job = Fake([T1, T2], 2)
        zv = [z1[0], z1[1], z2[0], z2[1], C[0], C[1], Bc[0], Bc[1]]
        node = XV.Node(job, zv, zv)
        v = {"ta": bestslack(node, "ta:0:c0", TAO), "aa": bestslack(node, "aa:c0:c1", AAO),
             "tt": bestslack(node, "tt:0:1", [f"{o}{k}{g}" for o in (0, 1) for k in "uv" for g in ("+1", "-1")])}
        # T1 touching the axis-parallel core (side s) centred at C: separate test with its own contact distance
        lam_tc = contact(fr1, F(1), frame((F(1), F(0))), S, dd)
        z1c = (C[0] - lam_tc * dd[0], C[1] - lam_tc * dd[1])
        node2 = XV.Node(job, [z1c[0], z1c[1], z2[0], z2[1], C[0], C[1], Bc[0], Bc[1]], [z1c[0], z1c[1], z2[0], z2[1], C[0], C[1], Bc[0], Bc[1]])
        v["tc"] = bestslack(node2, "tc:0:c0", TCO)
        for k, x in v.items():
            if mins[k] is None or x < mins[k]:
                mins[k] = x
            assert x >= 0, ("row family violated by an actual contact pair", k, it, float(x), m1, s1, rA, dd)
    print("contact cases:", N, " min best-option slack:", {k: "%.3e" % float(x) for k, x in mins.items()})
    print("XK ROWTEST PASS (ta, aa, tt, tc hold on every exact contact pair)")


if __name__ == "__main__":
    main()
