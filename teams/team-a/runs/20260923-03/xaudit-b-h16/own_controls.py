#!/usr/bin/env python3
"""Team A xaudit-b-h16: own controls for TEAM-B-R02-H16-R3 (Theorem R3 / Corollary M).

Standard library only.  Exact Fractions for every stated fact; floats only for printing.
No producer/adversary code imported.  Inputs (read-only, relative to the worktree root):
  archive/legacy_workspace/candidate_data.json                        (E1 at U, 60-digit decimals)
  teams/team-a/runs/20260923-01/fifteen-core-sanity/controls/e1_rational_at_V.json  (Team B E1V copy)
  teams/team-a/runs/20260923-01/fifteen-core-sanity/exact_out/best_forced.json      (actual packing, L>V)
  teams/team-a/runs/20260923-03/rd-zone-2/inputs/cm9x_witness_*.json   (CM9X relaxation witnesses)
  teams/team-a/runs/20260923-01/c14-hole-placement/witness_*.json      (C14 relaxation witnesses)
Usage (worktree root):  python3 teams/team-a/runs/20260923-03/xaudit-b-h16/own_controls.py
Expected last line: OWN CONTROLS (TASK 4) PASS
"""
import glob
import json
import os
import random
import sys
from fractions import Fraction as F

V = F(11689, 2500)
W0 = F(5479, 5000)
WCM9 = F(2289, 2000)
H0 = F(8101, 160159)
HALF = F(1, 2)
QUARTER = F(1, 4)
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", ".."))

FAIL = []


def check(cond, msg):
    if not cond:
        FAIL.append(msg)
        print("  FAIL:", msg)
    return cond


# ------------------------------------------------------------ rigorous degree brackets
def atan_bracket(x, n):
    """alternating series for atan(x), 0<x<1: partial sums S_n bracket the value"""
    s, term, k = F(0), x, 0
    sums = []
    for k in range(n):
        s += (-1) ** k * x ** (2 * k + 1) / (2 * k + 1)
        sums.append(s)
    return min(sums[-1], sums[-2]), max(sums[-1], sums[-2])


def pi_bracket():
    a = atan_bracket(F(1, 5), 25)
    b = atan_bracket(F(1, 239), 8)
    return 16 * a[0] - 4 * b[1], 16 * a[1] - 4 * b[0]


PI = pi_bracket()


def sincos_bracket(x):
    """0 < x < 1 exact rational; Taylor with alternating decreasing terms -> brackets"""
    def series(start):
        s, sums = F(0), []
        term = x if start == 1 else F(1)
        k = start
        sign = 1
        for _ in range(20):
            s += sign * term
            sums.append(s)
            term = term * x * x / ((k + 1) * (k + 2))
            k += 2
            sign = -sign
        return min(sums[-1], sums[-2]), max(sums[-1], sums[-2])
    return series(1), series(0)


def width_bracket_deg(deg):
    """bracket of cos t + sin t for t = deg degrees, 0 < deg < 45 (increasing function)"""
    lo_x, hi_x = deg * PI[0] / 180, deg * PI[1] / 180
    (slo, _), (clo, _) = sincos_bracket(lo_x)   # width is increasing: lower at lo_x
    lo = slo + clo
    (_, shi), (_, chi) = sincos_bracket(hi_x)
    hi = shi + chi
    return lo, hi


def width_h(h):
    return (1 - h * h + 2 * abs(h)) / (1 + h * h)


# ------------------------------------------------------------ exact square geometry
class Sq:
    def __init__(self, x, y, c, s):
        self.x, self.y, self.c, self.s = x, y, c, s
        self.w = abs(c) + abs(s)
        self.hw = self.w / 2

    def local(self, p):
        rx, ry = p[0] - self.x, p[1] - self.y
        return rx * self.c + ry * self.s, -rx * self.s + ry * self.c

    def contains(self, p, strict=False):
        a, b = self.local(p)
        if strict:
            return abs(a) < HALF and abs(b) < HALF
        return abs(a) <= HALF and abs(b) <= HALF

    def dist2(self, p):
        a, b = self.local(p)
        da = max(abs(a) - HALF, F(0))
        db = max(abs(b) - HALF, F(0))
        return da * da + db * db

    def verts(self):
        c, s = self.c, self.s
        u, up = (c / 2, s / 2), (-s / 2, c / 2)
        return [(self.x + e1 * u[0] + e2 * up[0], self.y + e1 * u[1] + e2 * up[1]) for e1, e2 in ((1, 1), (1, -1), (-1, -1), (-1, 1))]

    def axes(self):
        return [(self.c, self.s), (-self.s, self.c)]


def sq_from_h(x, y, h):
    d = 1 + h * h
    return Sq(x, y, (1 - h * h) / d, 2 * h / d)


def interiors_disjoint(A, B):
    """exact SAT for two unit squares: interiors disjoint iff some edge normal separates
    (projection intervals meet in at most one point)."""
    if abs(A.x - B.x) >= A.hw + B.hw or abs(A.y - B.y) >= A.hw + B.hw:
        return True
    va, vb = A.verts(), B.verts()
    for ax in A.axes() + B.axes():
        pa = [v[0] * ax[0] + v[1] * ax[1] for v in va]
        pb = [v[0] * ax[0] + v[1] * ax[1] for v in vb]
        if max(pa) <= min(pb) or max(pb) <= min(pa):
            return True
    return False


def inside(Sq_, L):
    return all(0 <= v[0] <= L and 0 <= v[1] <= L for v in Sq_.verts())


def valid(sqs, L):
    if not all(inside(q, L) for q in sqs):
        return False
    for i in range(len(sqs)):
        for j in range(i + 1, len(sqs)):
            if not interiors_disjoint(sqs[i], sqs[j]):
                return False
    return True


# ------------------------------------------------------------ Part A: actual packings
def part_a():
    print("[A] actual packings (Corollary M requires >= 2 widths > w0 when L <= V)")
    # t0 bracket in degrees
    lo, hi = width_bracket_deg(F(57912, 10000))
    lo2, hi2 = width_bracket_deg(F(57913, 10000))
    check(hi < W0 < lo2, "t0 in (5.7912, 5.7913) deg")
    print("  t0 in (5.7912, 5.7913) deg: width(5.7912 deg) <= %.12f < w0 < %.12f <= width(5.7913 deg)" % (float(hi), float(lo2)))
    lo3, hi3 = width_bracket_deg(F(579, 100))
    check(hi3 < W0, "5.79 deg is below t0 (safe rounding)")
    # E1 at U, legacy decimals as exact rationals
    d = json.load(open(os.path.join(ROOT, "archive/legacy_workspace/candidate_data.json")))
    L = F(d["L"])
    check(L < V, "E1: L < V")
    ws = []
    nerr = F(0)
    for e in d["squares"]:
        c, s = F(e["cos"]), F(e["sin"])
        nerr = max(nerr, abs(c * c + s * s - 1))
        ws.append(abs(c) + abs(s))
    # widths from decimals carry error <= |c|+|s| perturbation; unit-norm defect bounds it
    gap = min(abs(w - W0) for w in ws)
    nwide = sum(1 for w in ws if w > W0)
    check(gap > F(1, 10 ** 6) and nerr < F(1, 10 ** 50), "E1 decimal widths robustly separated from w0")
    check(nwide >= 2, "E1: >= 2 wide squares")
    print("  E1 (legacy, L=%.14f < V): %d squares, %d with width > w0; min |width-w0| = %.4f; max |c^2+s^2-1| < 1e-50" % (float(L), len(ws), nwide, float(gap)))
    # E1V exact
    d = json.load(open(os.path.join(ROOT, "teams/team-a/runs/20260923-01/fifteen-core-sanity/controls/e1_rational_at_V.json")))
    L = F(d["L"])
    sqs = [Sq(F(e["x"]), F(e["y"]), F(e["cos"]), F(e["sin"])) for e in d["squares"]]
    check(all(q.c * q.c + q.s * q.s == 1 for q in sqs), "E1V: exact unit rotations")
    check(L == V, "E1V: L == V")
    check(valid(sqs, L), "E1V: exact admissible packing (own SAT)")
    nwide = sum(1 for q in sqs if q.w > W0)
    nwW = sum(1 for q in sqs if q.w > WCM9)
    check(nwide >= 2, "E1V: >= 2 wide")
    print("  E1V (Team B, exact, L=V): admissible (own exact SAT, 136 pairs); %d of width > w0, %d of width > W" % (nwide, nwW))
    # best_forced (L > V)
    d = json.load(open(os.path.join(ROOT, "teams/team-a/runs/20260923-01/fifteen-core-sanity/exact_out/best_forced.json")))
    L = F(d["L"])
    sqs = [Sq(F(e["x"]), F(e["y"]), F(e["cos"]), F(e["sin"])) for e in d["squares"]]
    ok = all(q.c * q.c + q.s * q.s == 1 for q in sqs) and valid(sqs, L)
    check(ok and L > V, "best_forced: exact admissible at L > V")
    print("  best_forced (FCUB class, exact): admissible, L - V = %.7f > 0; %d of width > w0 (R3/M not applicable: L > V)" % (float(L - V), sum(1 for q in sqs if q.w > W0)))
    # P_h at 4 + 1/sqrt2: 16 axis squares + one at 45 deg (width sqrt2 > w0): exactly one wide square
    check(2 * (V - 4) ** 2 < 1, "4 + 1/sqrt2 > V")
    print("  P_h (FCUB, L = 4+1/sqrt2 > V exactly since 2(V-4)^2 = %s < 1): 1 square of width > w0; "
          "Corollary M's conclusion FAILS there, so the hypothesis L <= V is essential; R3's statement also fails "
          "at L = 4+1/sqrt2 with w0 = 1 (cross 16+disk)" % (2 * (V - 4) ** 2))


# ------------------------------------------------------------ Part B: relaxation witnesses (not packings)
def part_b():
    print("[B] relaxation witnesses (NOT packings; no contradiction possible, placement only)")
    for f in sorted(glob.glob(os.path.join(ROOT, "teams/team-a/runs/20260923-03/rd-zone-2/inputs/cm9x_witness_*.json"))):
        d = json.load(open(f))
        L = F(d["L"])
        ws = sorted((width_h(F(e["tau"])) for e in d["squares"]), reverse=True)
        n0 = sum(1 for w in ws if w > W0)
        nW = sum(1 for w in ws if w > WCM9)
        print("  %s: L=%s, %d squares, %d of width > w0, %d of width > W; widths 2nd = %.5f (w0 = %.5f)"
              % (os.path.basename(f), d["L"], len(ws), n0, nW, float(ws[1]), float(W0)))
    for f in sorted(glob.glob(os.path.join(ROOT, "teams/team-a/runs/20260923-01/c14-hole-placement/witness_*.json"))):
        d = json.load(open(f))
        if "squares" not in d:
            continue
        ws = sorted((abs(F(e["cos"])) + abs(F(e["sin"])) for e in d["squares"]), reverse=True)
        n0 = sum(1 for w in ws if w > W0)
        print("  %s: %d T-squares listed, %d of width > w0 (cores are near-axis by definition)"
              % (os.path.basename(f), len(ws), n0))


# ------------------------------------------------------------ Part C: own exact random configurations
def rand_h(rnd):
    while True:
        h = F(rnd.randint(-5058, 5058), 100000)
        if abs(h) <= H0:
            return h


def split_slack(rnd, total, parts, pzero=0.35):
    raw = [F(0) if rnd.random() < pzero else F(rnd.randint(1, 1000)) for _ in range(parts)]
    s = sum(raw)
    if s == 0:
        return [F(0)] * parts
    return [total * r / s for r in raw]


def gen_columns(rnd, L):
    hs = [[rand_h(rnd) for _ in range(4)] for _ in range(4)]
    ws = [[width_h(h) for h in col] for col in hs]
    Wc = [max(col) for col in ws]
    gx = split_slack(rnd, L - sum(Wc), 5)
    sqs = []
    X = gx[0]
    for c in range(4):
        tot = sum(ws[c])
        gy = split_slack(rnd, L - tot, 5)
        Y = gy[0]
        for r in range(4):
            w = ws[c][r]
            off = (Wc[c] - w) * F(rnd.randint(0, 100), 100)
            sqs.append(sq_from_h(X + off + w / 2, Y + w / 2, hs[c][r]))
            Y += w + gy[r + 1]
        X += Wc[c] + gx[c + 1]
    return sqs


def transpose(sqs):
    # reflection in x=y maps (x,y,theta) -> (y,x,pi/2-theta); as a square, same set as orientation -theta
    return [Sq(q.y, q.x, q.c, -q.s) for q in sqs]


def compress(rnd, sqs, L, rounds=3):
    """move squares toward the lower-left while the configuration stays exactly valid (jamming)"""
    for _ in range(rounds):
        order = list(range(len(sqs)))
        rnd.shuffle(order)
        for i in order:
            for dx, dy in ((-1, 0), (0, -1)):
                step = F(1, 8)
                while step >= F(1, 4096):
                    q = sqs[i]
                    t = Sq(q.x + dx * step, q.y + dy * step, q.c, q.s)
                    if inside(t, L) and all(interiors_disjoint(t, sqs[j]) for j in range(len(sqs)) if j != i):
                        sqs[i] = t
                    else:
                        step /= 2
    return sqs


def sets(L):
    A = W0 - (W0 * W0 - 1) / 2
    l = 1 + W0 - W0 * W0
    T = [(L - A - (4 - k) * l, A + (k - 1) * l) for k in range(1, 5)]
    Aa = [(L - 5 + k, F(k)) for k in range(1, 5)]
    return A, l, T, Aa


def rand_quad(rnd, lo1, hi1, gap):
    """random quadruple with x1 in (lo1, hi1) (lo1 = L-first-3*gap, hi1 = first), gaps gap-eps_i,
    eps_i > 0, sum eps < x1 - lo1: then x1 < first, x4 = x1 + 3 gap - sum eps > L - first."""
    x1 = lo1 + (hi1 - lo1) * F(rnd.randint(1, 999), 1000)
    slack = x1 - lo1
    r = [F(rnd.randint(1, 1000)) for _ in range(3)]
    s = sum(r) * F(rnd.randint(1001, 3000), 1000)
    eps = [slack * ri / s for ri in r]
    xs = [x1]
    for e in eps:
        xs.append(xs[-1] + gap - e)
    return xs


def quad_ok(xs, first, last, gap, L):
    return xs[0] < first and xs[3] > L - first and all(0 < xs[i + 1] - xs[i] < gap for i in range(3))


def test_config(rnd, sqs, L):
    A, l, T, Aa = sets(L)
    # Lemma C (grid covering) in both orientations, on random tight/loose quadruples
    for trial in range(4):
        tx = rand_quad(rnd, L - A - 3 * l, A, l)
        ly = rand_quad(rnd, L - 4, F(1), F(1))
        if not check(quad_ok(tx, A, A, l, L) and quad_ok(ly, 1, 1, 1, L), "quadruple generator"):
            return
        for xs, ys in ((tx, ly), (ly, tx)):
            owner = []
            for x in xs:
                for y in ys:
                    hits = [i for i, q in enumerate(sqs) if q.contains((x, y), strict=True)]
                    if not check(len(hits) == 1, "Lemma C: grid point in %d interiors" % len(hits)):
                        return
                    owner.append(hits[0])
            check(len(set(owner)) == 16, "Lemma C: bijection")
    # Lemma D (octagons) and Lemma E (combined points)
    labels = {}
    for k in range(4):
        for j in range(4):
            a, b = T[k]
            al, be = Aa[k]
            aj, bj = T[j]
            alj, bej = Aa[j]
            O = [(b, bej), (be, bj), (a, bej), (al, bj), (al, aj), (a, alj), (b, alj), (be, aj)]
            hits = [i for i, q in enumerate(sqs) if all(q.contains(v) for v in O)]
            if not check(len(hits) == 1, "Lemma D: octagon (%d,%d) in %d squares" % (k, j, len(hits))):
                return
            i = hits[0]
            labels[(k, j)] = i
            q = sqs[i]
            for P in O:
                for Pp in O:
                    pu = P[0] * q.c + P[1] * q.s
                    ppu = -Pp[0] * q.s + Pp[1] * q.c
                    z = (pu * q.c - ppu * q.s, pu * q.s + ppu * q.c)
                    if not q.contains(z):
                        check(False, "Lemma E point outside")
                        return
    check(len(set(labels.values())) == 16, "Lemma D: distinct labels")
    # R3 conclusion on a grid of disk centres (exact; finitely many points, consistency only)
    G = [HALF + (L - 1) * F(t, 60) for t in range(61)]
    worst = F(0)
    for x in G:
        for y in G:
            m = min(q.dist2((x, y)) for q in sqs)
            if not check(m < QUARTER, "R3: free disk centre found at grid point"):
                return
    return True


def part_c(n=24, seed=20260923):
    print("[C] own exact configurations at L = V (16 squares, |tan(theta/2)| <= h0): Lemmas C, D, E and R3 on a 61x61 centre grid")
    rnd = random.Random(seed)
    nvalid = 0
    for t in range(n):
        sqs = gen_columns(rnd, V)
        if t % 2 == 1:
            sqs = transpose(sqs)
        if t % 3 == 2:
            sqs = compress(rnd, sqs, V)
        if not check(valid(sqs, V) and all(q.w <= W0 for q in sqs), "generated configuration invalid"):
            continue
        nvalid += 1
        test_config(rnd, sqs, V)
    print("  %d exact configurations (columns / transposed rows / jammed by exact compression) tested" % nvalid)
    # mutation sensitivity: enlarge loose sets by 3/100 -> some octagon must fail in some config
    rnd = random.Random(seed + 1)
    detected = 0
    for t in range(8):
        sqs = gen_columns(rnd, V)
        A, l, T, Aa = sets(V)
        bad = [(a - F(3, 100), b + F(3, 100)) for a, b in Aa]
        for k in range(4):
            found = False
            for j in range(4):
                a, b = T[k]
                al, be = bad[k]
                aj, bj = T[j]
                alj, bej = bad[j]
                O = [(b, bej), (be, bj), (a, bej), (al, bj), (al, aj), (a, alj), (b, alj), (be, aj)]
                if not any(all(q.contains(v) for v in O) for q in sqs):
                    found = True
            if found:
                detected += 1
                break
    check(detected >= 6, "mutation sensitivity")
    print("  mutation (loose sets enlarged by 3/100): detected in %d of 8 configurations" % detected)


def main():
    part_a()
    part_b()
    part_c()
    if FAIL:
        print("OWN CONTROLS (TASK 4) FAIL:", len(FAIL))
        sys.exit(1)
    print("OWN CONTROLS (TASK 4) PASS")


if __name__ == "__main__":
    main()
