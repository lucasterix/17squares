"""adv_realise_float.py -- adversary-rks1: DISCOVERY ONLY (floats; HEURISTIC).  Can an exact
R14X+ obstruction point of c14-rev5-lemmas (cross pair (0101,0202), orbit 20) be realised as an
ACTUAL packing of 17 unit squares in [0,V]^2 of class C14?

Model (own code, standard library only): 17 closed unit squares (centre, angle).  A squares:
angle = sin(phi)/64 (tilt <= 1/64 exactly).  T squares: unsigned tilt in [tmin, pi/4] enforced by a
penalty (tmin = 1/64 + 1e-6).  Energy = sum over pairs of (SAT penetration depth)^2 + sum of squared
containment violations of the vertices.  Plain gradient descent with finite differences restricted
to the pairs that involve the moved square, followed by step-size decay.

Stage 0 (at the exact point, 16 squares = 14 A squares axis-parallel at the core centres + T0, T1):
report every overlapping pair and its depth.  Stage 1: third T square placed at the free spot farthest
from the 16 (grid search), then descent at L = V.  Several restarts with the third square elsewhere.
The output is a float report, never a certificate.
Usage: python3 adv_realise_float.py POINT.json [restarts] [iters]
"""
import json
import math
import os
import random
import sys

V = 11689 / 2500
TMIN = 1 / 64 + 1e-6


def verts(cx, cy, th):
    c, s = math.cos(th) / 2, math.sin(th) / 2
    return [(cx + c - s, cy + s + c), (cx - c - s, cy - s + c), (cx - c + s, cy - s - c), (cx + c + s, cy + s - c)]


def axes(th):
    return [(math.cos(th), math.sin(th)), (-math.sin(th), math.cos(th))]


def pen(A, B):
    """SAT penetration depth of two squares (>0 overlap, <=0 separated)."""
    va, vb = verts(*A), verts(*B)
    best = 1e9
    for n in axes(A[2]) + axes(B[2]):
        pa = [n[0] * x + n[1] * y for x, y in va]
        pb = [n[0] * x + n[1] * y for x, y in vb]
        o = min(max(pa) - min(pb), max(pb) - min(pa))
        if o < best:
            best = o
            if best <= 0:
                return best
    return best


def cont(A):
    e = 0.0
    for x, y in verts(*A):
        for q in (x, y):
            if q < 0:
                e += q * q
            elif q > V:
                e += (q - V) ** 2
    return e


def tilt_pen(th, is_T):
    if not is_T:
        return 0.0
    t = abs(th) % (math.pi / 2)
    t = min(t, math.pi / 2 - t)
    return (TMIN - t) ** 2 if t < TMIN else 0.0


class Model:
    def __init__(self, sq, isT):
        self.sq = [list(x) for x in sq]
        self.isT = isT
        self.n = len(sq)

    def angle(self, i):
        x = self.sq[i]
        return x[2] if self.isT[i] else math.sin(x[2]) / 64

    def geom(self, i):
        x = self.sq[i]
        return (x[0], x[1], self.angle(i))

    def local(self, i):
        gi = self.geom(i)
        e = cont(gi) + tilt_pen(gi[2], self.isT[i])
        for j in range(self.n):
            if j != i:
                p = pen(gi, self.geom(j))
                if p > 0:
                    e += p * p
        return e

    def energy(self):
        e = sum(cont(self.geom(i)) + tilt_pen(self.geom(i)[2], self.isT[i]) for i in range(self.n))
        mo = 0.0
        for i in range(self.n):
            for j in range(i + 1, self.n):
                p = pen(self.geom(i), self.geom(j))
                if p > 0:
                    e += p * p
                    mo = max(mo, p)
        return e, mo

    def descend(self, iters, step=0.02, h=1e-7):
        for it in range(iters):
            grads = []
            for i in range(self.n):
                g = []
                base = self.local(i)
                for k in range(3):
                    self.sq[i][k] += h
                    g.append((self.local(i) - base) / h)
                    self.sq[i][k] -= h
                grads.append(g)
            gn = math.sqrt(sum(x * x for g in grads for x in g)) or 1.0
            e0, _ = self.energy()
            st = step
            while st > 1e-12:
                old = [list(x) for x in self.sq]
                for i in range(self.n):
                    for k in range(3):
                        self.sq[i][k] -= st * grads[i][k] / gn * (0.2 if k == 2 else 1.0)
                e1, _ = self.energy()
                if e1 < e0:
                    break
                self.sq = old
                st /= 2
            step = min(0.05, st * 1.5)
            if e0 < 1e-20:
                break
        return self.energy()


def free_spot(sq, rng=None, n=90):
    """grid point of [1/2, V-1/2]^2 farthest (inscribed-disk sense, approx.) from the given squares."""
    best = None
    pts = []
    for a in range(n + 1):
        for b in range(n + 1):
            pts.append((0.5 + a * (V - 1) / n, 0.5 + b * (V - 1) / n))
    if rng is not None:
        rng.shuffle(pts)
    for p in pts:
        d = 1e9
        for (cx, cy, th) in sq:
            # distance from p to the square (convex): in the square's frame
            c, s = math.cos(th), math.sin(th)
            dx, dy = p[0] - cx, p[1] - cy
            u, v = c * dx + s * dy, -s * dx + c * dy
            qx, qy = max(abs(u) - 0.5, 0), max(abs(v) - 0.5, 0)
            d = min(d, math.hypot(qx, qy) if (qx > 0 or qy > 0) else -min(0.5 - abs(u), 0.5 - abs(v)))
        if best is None or d > best[0]:
            best = (d, p)
    return best


def main():
    path = sys.argv[1]
    restarts = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    iters = int(sys.argv[3]) if len(sys.argv) > 3 else 300
    pt = json.load(open(path))
    from fractions import Fraction
    m = [float(Fraction(x)) for x in pt["m"]]
    T = [(float(Fraction(a)), float(Fraction(b)), s * 2 * math.atan(mm)) for (a, b), s, mm in zip(pt["T"], pt["signs"], m)]
    keys = sorted(pt["cores"])
    A = [(float(Fraction(pt["cores"][k][0])), float(Fraction(pt["cores"][k][1])), 0.0) for k in keys]
    sq16 = A + T
    names = keys + ["T0", "T1"]
    ov = []
    for i in range(16):
        for j in range(i + 1, 16):
            p = pen(sq16[i], sq16[j])
            if p > 1e-12:
                ov.append((round(p, 5), names[i], names[j]))
    ov.sort(reverse=True)
    out = {"point": os.path.basename(path), "stage0_overlapping_pairs": len(ov), "stage0_top": ov[:8],
           "stage0_max_overlap": ov[0][0] if ov else 0.0,
           "stage0_containment": max(cont(x) for x in sq16)}
    fs = free_spot(sq16)
    out["stage0_best_free_spot_clearance"] = round(fs[0], 5)
    out["stage0_best_free_spot"] = [round(fs[1][0], 4), round(fs[1][1], 4)]
    rng = random.Random(20260924)
    runs = []
    for r in range(restarts):
        if r == 0:
            p3 = fs[1]
        else:
            p3 = (rng.uniform(0.5, V - 0.5), rng.uniform(0.5, V - 0.5))
        th3 = rng.uniform(TMIN, math.pi / 4)
        init = [(x, y, 0.0) for (x, y, _) in A] + [T[0], T[1], (p3[0], p3[1], th3)]
        isT = [False] * 14 + [True] * 3
        mod = Model(init, isT)
        e, mo = mod.descend(iters)
        tilts = [abs(mod.angle(i)) % (math.pi / 2) for i in range(14, 17)]
        tilts = [math.degrees(min(t, math.pi / 2 - t)) for t in tilts]
        runs.append({"restart": r, "energy": e, "max_overlap": mo, "T_tilts_deg": [round(t, 3) for t in tilts]})
        print(json.dumps(runs[-1]), flush=True)
    out["stage1_runs"] = runs
    out["stage1_best_max_overlap"] = min(x["max_overlap"] for x in runs)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
