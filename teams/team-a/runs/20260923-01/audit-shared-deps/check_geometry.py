"""Task 2: exact consistency tests of the geometric steps of the derivation packing => R and of the
row mechanisms shared by the two LP routes (window-limit poke rows, poke sums), plus AH1, CF1,
lem:gaps, SAT, the core lemma, and the E1 negative controls.  Own kernel (asd_kernel.py), Fractions only.
Random samples are CONSISTENCY TESTS of analytic statements (proofs in DERIVATIONS.md), not proofs.

Replay: /opt/homebrew/bin/python3 check_geometry.py   (expected last line: GEOMETRY: ALL PASS)
"""
import json
import random
import subprocess
import sys
from decimal import Decimal
from fractions import Fraction as F

from asd_kernel import (V, S, D_, GAM, SQ2_LO, Square, frame, f_of, clen, clip_area_open_rect, bands, windows_B)

rng = random.Random(923)
results = []


def check(name, ok, detail=""):
    results.append({"check": name, "ok": bool(ok), "detail": str(detail)})
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail != "" else ""))


def rand_frame(maxm=F(4142, 10000)):
    m = F(rng.randint(0, int(maxm * 10000)), 10000)
    c, a = frame(m)
    sg = rng.choice((1, -1))
    return c, sg * a


def rand_square(margin=F(0)):
    c, a = rand_frame()
    w = abs(c) + abs(a)
    x = w / 2 + (V - w) * F(rng.randint(0, 10 ** 6), 10 ** 6)
    y = w / 2 + (V - w) * F(rng.randint(0, 10 ** 6), 10 ** 6)
    return Square(x, y, c, a)


# ---- G1 chord profile and superlevel lengths ------------------------------------------------------
bad = 0
for _ in range(300):
    Q = rand_square()
    c, a = abs(Q.c), abs(Q.a)
    w, K = c + a, c * a
    for _ in range(6):
        e = (w / 2) * F(rng.randint(-1100, 1100), 1000)
        L = clen(Q.vchord(Q.x + e))
        if K == 0:
            pred = F(1) if abs(e) < F(1, 2) else F(0)
        elif abs(e) >= w / 2:
            pred = F(0)
        elif abs(e) <= w / 2 - min(a, c):
            pred = 1 / max(a, c)
        else:
            pred = (w / 2 - abs(e)) / K
        bad += (L != pred)
    for z in (GAM, D_):
        if K > 0:
            edge = w / 2 - z * K          # {chord > z} = (x - edge, x + edge), length w - z(w^2-1) = w - 2zK
            ok = (clen(Q.vchord(Q.x + edge)) == z and clen(Q.vchord(Q.x + edge * F(999, 1000))) > z
                  and clen(Q.vchord(Q.x + edge * F(1001, 1000))) < z and 2 * edge == f_of(w, z))
            bad += (not ok)
check("G1 chord profile (trapezoid) and superlevel length f_z = w - z(w^2-1), z in {gamma, d}: 300 exact squares", bad == 0, bad)

# ---- G2 core lemma near the tilt limit -----------------------------------------------------------
m = F(1, 128)                       # t = 2 atan(1/128) < 1/64
c, a = frame(m)
Q = Square(0, 0, c, a)
w = c + a
ok = S * w <= 1
for sx in (1, -1):
    ok &= clen(Q.vchord(sx * S / 2)) >= 1 and clen(Q.hchord(sx * S / 2)) >= 1
ok &= all(Q.contains_closed(px * S / 2, py * S / 2) for px in (1, -1) for py in (1, -1))
check("G2 core lemma at m = 1/128 (t < 1/64): s*w <= 1, chords >= 1 at the core edges, closed core inside Q", ok)

# ---- G3 lem:gaps (repaired) -----------------------------------------------------------------------
bad = 0
for _ in range(3000):
    lengths = [1 + F(rng.randint(0, 150), 1000) for _ in range(4)]
    slack = V - sum(lengths)
    if slack <= 0:
        continue
    cuts = sorted(F(rng.randint(0, 10 ** 6), 10 ** 6) * slack for _ in range(4))
    gaps = [cuts[0]] + [cuts[i] - cuts[i - 1] for i in range(1, 4)]
    pos, Ds = F(0), []
    for g, L in zip(gaps, lengths):
        pos += g
        Ds.append((pos, pos + L))
        pos += L
    # E: random open subinterval of a random complementary gap
    comps = [(F(0), Ds[0][0])] + [(Ds[i][1], Ds[i + 1][0]) for i in range(3)] + [(Ds[3][1], V)]
    lo, hi = rng.choice(comps)
    if hi <= lo:
        continue
    e0 = lo + (hi - lo) * F(rng.randint(0, 999), 1000)
    e1 = e0 + (hi - e0) * F(rng.randint(1, 1000), 1000)
    bad += not any(j <= e0 and e1 <= j + GAM for j in range(5))
check("G3 lem:gaps: E disjoint from four disjoint intervals of length >= 1 in [0,V] lies in one H_j (3000 cases)", bad == 0, bad)

# ---- G4 window-limit poke rows and poke sums --------------------------------------------------------
bad_edges, bad_equiv, bad_limit, n = 0, 0, 0, 0
for _ in range(1500):
    c, a = rand_frame()
    if a == 0:
        continue
    ac, aa = abs(c), abs(a)
    w, K = ac + aa, ac * aa
    x0, y0 = F(2), F(2) + F(rng.randint(-500, 500), 1000)
    Q = Square(x0, y0, c, a)
    p = GAM * K * F(rng.randint(1, 1000), 1000)          # 0 < p <= gamma K (fat containment bound)
    X = x0 - w / 2 + p                                    # left side, line x = X
    ch = Q.vchord(X)
    n += 1
    if ch is None:
        bad_edges += 1
        continue
    # leftmost vertex and its two edges
    V_ = Q.vertices()
    lv = min(V_, key=lambda q: q[0])
    # outward normals of the edges at the leftmost vertex: those n with n.(lv - z) = 1/2
    normals = [(Q.u[0], Q.u[1]), (-Q.u[0], -Q.u[1]), (Q.v[0], Q.v[1]), (-Q.v[0], -Q.v[1])]
    at = [nn for nn in normals if nn[0] * (lv[0] - x0) + nn[1] * (lv[1] - y0) == F(1, 2)]
    nlo = [nn for nn in at if nn[1] < 0]
    nhi = [nn for nn in at if nn[1] > 0]
    if len(at) != 2 or len(nlo) != 1 or len(nhi) != 1:
        bad_edges += 1
        continue
    nlo, nhi = nlo[0], nhi[0]
    ylo = y0 + (F(1, 2) - nlo[0] * (X - x0)) / nlo[1]
    yhi = y0 + (F(1, 2) - nhi[0] * (X - x0)) / nhi[1]
    if (ylo, yhi) != ch or not (p < min(ac, aa)) or yhi - ylo != p / K:
        bad_edges += 1
    for M in range(5):
        in_win = (M <= ch[0] and ch[1] <= M + GAM)
        rows = (nlo[0] * (X - x0) + nlo[1] * (M - y0) >= F(1, 2)) and (nhi[0] * (X - x0) + nhi[1] * (M + GAM - y0) >= F(1, 2))
        bad_equiv += (in_win != rows)
    eta = p * F(rng.randint(1, 999), 1000)
    ch2 = Q.vchord(X - eta)
    if ch2 is None or not (ch[0] <= ch2[0] and ch2[1] <= ch[1]) or clen(ch) - clen(ch2) != eta / K:
        bad_limit += 1
check(f"G4a strict poke 0 < p <= gamma K: chord at X bounded by the two edges at the extreme vertex, length p/K, p < min(a,c) ({n} squares)",
      bad_edges == 0, bad_edges)
check("G4b poke rows (points (X,M), (X,M+gamma) beyond the two edge lines) <=> chord inside H_M, M = 0..4", bad_equiv == 0, bad_equiv)
check("G4c chords at X - eta are nested in the chord at X and converge to it (length defect eta/K)", bad_limit == 0, bad_limit)

# ---- G5 SAT <=> disjoint interiors (exact convex clipping) ---------------------------------------------
def clip_convex(poly, clipper):
    out = poly
    for i in range(len(clipper)):
        A, B = clipper[i], clipper[(i + 1) % len(clipper)]
        inp, out = out, []
        if not inp:
            break

        def side(P):
            return (B[0] - A[0]) * (P[1] - A[1]) - (B[1] - A[1]) * (P[0] - A[0])

        for j in range(len(inp)):
            P, Qp = inp[j], inp[(j + 1) % len(inp)]
            sp, sq = side(P), side(Qp)
            if sp >= 0 and sq >= 0:
                out.append(Qp)
            elif sp >= 0 > sq or sq >= 0 > sp:
                t = sp / (sp - sq)
                I = (P[0] + t * (Qp[0] - P[0]), P[1] + t * (Qp[1] - P[1]))
                if sp >= 0:
                    out.append(I)
                else:
                    out.append(I)
                    out.append(Qp)
    return out


def area(poly):
    s_ = F(0)
    for i in range(len(poly)):
        P, Qp = poly[i], poly[(i + 1) % len(poly)]
        s_ += P[0] * Qp[1] - Qp[0] * P[1]
    return abs(s_) / 2


def ccw(poly):
    return poly if area_signed(poly) > 0 else poly[::-1]


def area_signed(poly):
    s_ = F(0)
    for i in range(len(poly)):
        P, Qp = poly[i], poly[(i + 1) % len(poly)]
        s_ += P[0] * Qp[1] - Qp[0] * P[1]
    return s_ / 2


bad, touching, n_ov, n_dis = 0, 0, 0, 0
for _ in range(1200):
    Q1 = rand_square()
    c, a = rand_frame()
    ang = rng.random() * 6.283
    import math
    dist = F(rng.randint(800, 1500), 1000)
    Q2 = Square(Q1.x + dist * F(round(math.cos(ang) * 1000), 1000), Q1.y + dist * F(round(math.sin(ang) * 1000), 1000), c, a)
    inter = clip_convex(ccw(Q1.vertices()), ccw(Q2.vertices()))
    ov = area(inter) if len(inter) >= 3 else F(0)
    sat = False
    for nn in (Q1.u, Q1.v, Q2.u, Q2.v):
        for sg in (1, -1):
            other = Q2 if nn in (Q1.u, Q1.v) else Q1
            hw = F(1, 2) + (abs(nn[0] * other.u[0] + nn[1] * other.u[1]) + abs(nn[0] * other.v[0] + nn[1] * other.v[1])) / 2
            if sg * (nn[0] * (Q2.x - Q1.x) + nn[1] * (Q2.y - Q1.y)) >= hw:
                sat = True
    bad += (sat == (ov > 0))
    n_ov += (ov > 0)
    n_dis += (ov == 0)
check("G5 some SAT option holds <=> interiors disjoint (exact overlap area), 1200 random pairs", bad == 0 and n_ov > 100 and n_dis > 100,
      f"mismatch={bad}, overlapping={n_ov}, disjoint={n_dis}")

# ---- G6 AH1 (thm:anisotropic) and G7 CF1 (connected footprints) ------------------------------------
Bs, Cs = windows_B(), bands()
bad6, bad7, n6 = 0, 0, 0
structured = []
for cx in [D_ / 2, S + D_ / 2, 2 * S + D_ / 2, 1 + GAM / 2, 2 + GAM / 2, F(1, 2), V / 2]:
    for cy in [D_ / 2, S + D_ / 2, 1 + GAM / 2, 2 + GAM / 2, V / 2]:
        for m in (F(4142, 10000), F(4, 10), F(3, 10), F(1, 10), F(0)):
            c, a = frame(m)
            w = c + a
            if w / 2 <= cx <= V - w / 2 and w / 2 <= cy <= V - w / 2:
                structured.append(Square(cx, cy, c, a))
samples = structured + [rand_square() for _ in range(700)]
for Q in samples:
    n6 += 1
    hitBJ = any(clip_area_open_rect(Q, b0, b1, c0, c1)[0] > 0 for (b0, b1) in Bs for (c0, c1) in Cs)
    hitJB = any(clip_area_open_rect(Q, c0, c1, b0, b1)[0] > 0 for (b0, b1) in Bs for (c0, c1) in Cs)
    bad6 += not (hitBJ and hitJB)
    # CF1: F_x(Q) = proj_x(int Q cap (R x B)) is one open interval
    ints = []
    for (b0, b1) in Bs:
        ar, poly = clip_area_open_rect(Q, -1, V + 1, b0, b1)
        if ar > 0:
            xs = [p[0] for p in poly]
            ints.append((min(xs), max(xs)))
    ok7 = bool(ints) and all(ints[i][1] > ints[i + 1][0] and ints[i + 1][1] > ints[i][0] for i in range(len(ints) - 1))
    bad7 += not ok7
check(f"G6 AH1: int Q meets B x J and J x B ({n6} squares incl. {len(structured)} structured near-extremal ones)", bad6 == 0, bad6)
# non-vacuity control for G6: at the core side s' = 12303/12500 (gamma + d' > sqrt2) a near-45-degree square
# centred at (1 + gamma/2, s' + d'/2) AVOIDS B x J' (so the test detects a failure when AH1's hypothesis
# fails), while at the official scale the analogous square (centre (1 + gamma/2, s + d/2)) meets B x J.
sp = F(12303, 12500); dp = V - 4 * sp
Cs_p = [(k * sp + dp, (k + 1) * sp) for k in range(4)]
Qp = Square(1 + GAM / 2, sp + dp / 2, F(4059, 5741), F(4060, 5741))
Qo = Square(1 + GAM / 2, S + D_ / 2, F(4059, 5741), F(4060, 5741))
hit_p = any(clip_area_open_rect(Qp, b0, b1, c0, c1)[0] > 0 for (b0, b1) in Bs for (c0, c1) in Cs_p)
hit_o = any(clip_area_open_rect(Qo, b0, b1, c0, c1)[0] > 0 for (b0, b1) in Bs for (c0, c1) in Cs)
check("G6-control: at s' a near-45-degree square avoids B x J' (hypothesis gamma+d<sqrt2 needed; test not vacuous); "
      "the same square at the official scale meets B x J", (not hit_p) and hit_o)
check(f"G7 CF1: the open projections of int Q cap (R x B_i) over consecutive windows overlap ({n6} squares)", bad7 == 0, bad7)

# ---- G8 E1 negative controls (actual packings; must stay outside the fifteen-core class) ---------------
def near_axis(c, s_):
    # unsigned tilt <= 1/64 iff min/max <= tan(1/64); 1/64 < tan(1/64) < 1/63; E1's ratios avoid [1/64, 1/63]
    r = min(abs(c), abs(s_)) / max(abs(c), abs(s_))
    if r <= F(1, 64):
        return True
    if r >= F(1, 63):
        return False
    return None


E1 = json.load(open(subprocess.run(["/Library/Developer/CommandLineTools/usr/bin/git", "rev-parse", "--show-toplevel"],
                                   capture_output=True, text=True).stdout.strip() + "/archive/legacy_workspace/candidate_data.json"))
cls = [near_axis(F(Decimal(q["cos"])), F(Decimal(q["sin"]))) for q in E1["squares"]]
check("G8a E1 (legacy, 60-digit decimals as rationals): 10 near-axis, 7 not, 0 undecided -> outside the class",
      cls.count(True) == 10 and cls.count(False) == 7 and cls.count(None) == 0, (cls.count(True), cls.count(False)))
tb = subprocess.run(["/Library/Developer/CommandLineTools/usr/bin/git", "show",
                     "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"], capture_output=True, text=True).stdout
TB = json.loads(tb)
cls2 = [near_axis(F(q["cos"]), F(q["sin"])) for q in TB["squares"]]
check("G8b Team B rational E1 at L = V (49d4f23): 10 near-axis, 7 not -> outside the class",
      F(TB["L"]) == V and cls2.count(True) == 10 and cls2.count(False) == 7 and cls2.count(None) == 0, (cls2.count(True), cls2.count(False)))
check("G8c E1 side: U < V (L of E1 below V)", F(Decimal(E1["L"])) < V, float(V - F(Decimal(E1["L"]))))

ok = all(r["ok"] for r in results)
json.dump({"results": results, "all_pass": ok}, open("out_geometry.json", "w"), indent=1)
print("GEOMETRY: ALL PASS" if ok else "GEOMETRY: FAILURES PRESENT")
sys.exit(0 if ok else 1)
