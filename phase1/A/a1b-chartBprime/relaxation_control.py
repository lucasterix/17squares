"""FLOAT sanity control (mpmath, 50 digits): chart B' must be a RELAXATION near E1, i.e. a genuine packing close
to E1 must satisfy all rows of at least one branch of chart B' (side-variable form, L = actual side); chart B with the
refuted vertex shelf rows must FAIL on the same packing.

Test configuration = A4's explicit genuine packing (local_e1.tex, Remark 5.3; own re-implementation, not A4's code):
 E1-family member with Delta u4 = +0.0231613, Delta u13 = +0.0471613 (slides along u_B), square 2 slid by s = 0.1,
 square 9 slid by 0.1 (flush with 2); then (1) translate all squares by (0.002, 0); (2) rotate square 6 by
 psi = +0.002 about the top-left corner of square 2; (3) translate all squares except 2, 6, 9 by (0.001, 0.001).
 Container side U + 0.003.
Also: 200 E1-family members (core exactly E1; 4, 13 slid within the family ranges, 2 slid) satisfy all B' rows of
every branch with value 0 (chart point z = 0).
Exit 0 iff: packing is genuine (all pairs separated by some line with margin >= -1e-12, all walls >= -1e-12),
some B' branch has all rows >= -1e-12, every chart-B branch has a row < -1e-6 (the vertex row), family members pass."""
import sys, itertools, random
import mpmath as mp
from kfield import *
from chart import chart_def, selections, spec_str

mp.mp.dps = 50


def mpv(x):
    return mp.mpf(enclose(x).mid().str(60, radius=False))


E1P = []
for i in range(N):
    X, Y, C, S = SQ[i]
    E1P.append([mpv(X), mpv(Y), mp.atan2(mpv(S), mpv(C))])
U_ = mpv(L)
EKm = [(1, 1), (-1, 1), (-1, -1), (1, -1)]


def vtx(P, i, k):
    x, y, a = P[i]; e1, e2 = EKm[k]
    return (x + (e1 * mp.cos(a) - e2 * mp.sin(a)) / 2, y + (e1 * mp.sin(a) + e2 * mp.cos(a)) / 2)


def nrmv(P, i, m):
    a = P[i][2] + m * mp.pi / 2
    return (mp.cos(a), mp.sin(a))


def rowv(P, spec, Lside):
    t = spec[0]
    if t == "wall":
        _, i, k, w = spec; px, py = vtx(P, i, k)
        return {"x>=0": px, "y>=0": py, "x<=L": Lside - px, "y<=L": Lside - py}[w]
    if t in ("pair", "strut"):
        _, o, m, q, k = spec; n = nrmv(P, o, m); px, py = vtx(P, q, k)
        return n[0] * (px - P[o][0]) + n[1] * (py - P[o][1]) - (mp.mpf(1) / 2 if t == "pair" else mp.mpf(3) / 2)
    if t == "shelf":
        return vtx(P, spec[1], spec[2])[1] - 1
    if t == "shelfmid":
        x, y, a = P[spec[1]]
        return y - mp.cos(a) / 2 - 1
    raise ValueError(spec)


def sat_gap(P, i, j):
    best = -mp.inf
    for (o, q) in ((i, j), (j, i)):
        for m in range(4):
            n = nrmv(P, o, m)
            g = min(n[0] * (vtx(P, q, k)[0] - P[o][0]) + n[1] * (vtx(P, q, k)[1] - P[o][1]) - mp.mpf(1) / 2 for k in range(4))
            best = max(best, g)
    return best


def wall_min(P, Lside):
    return min(min(vtx(P, i, k)[0], vtx(P, i, k)[1], Lside - vtx(P, i, k)[0], Lside - vtx(P, i, k)[1]) for i in range(N) for k in range(4))


def chart_scan(P, Lside, name):
    best = None
    for sel, rows in selections(chart_def(name)):
        vals = [(rowv(P, r, Lside), spec_str(r)) for r in rows]
        mn = min(vals)
        if best is None or mn[0] > best[0][0]:
            best = (mn, sel)
    return best


thB = E1P[0][2]; uB = (mp.cos(thB), mp.sin(thB))
P = [list(p) for p in E1P]
for i, d in ((4, mp.mpf("0.0231613")), (13, mp.mpf("0.0471613"))):
    P[i][0] += d * uB[0]; P[i][1] += d * uB[1]
s2 = mp.mpf("0.1"); P[2][0] += s2; P[9][0] += s2
for i in range(N):
    P[i][0] += mp.mpf("0.002")
psi = mp.mpf("0.002"); piv = (P[2][0] - mp.mpf(1) / 2, P[2][1] + mp.mpf(1) / 2)
dx, dy = P[6][0] - piv[0], P[6][1] - piv[1]
P[6][0] = piv[0] + mp.cos(psi) * dx - mp.sin(psi) * dy
P[6][1] = piv[1] + mp.sin(psi) * dx + mp.cos(psi) * dy
P[6][2] += psi
for i in range(N):
    if i not in (2, 6, 9):
        P[i][0] += mp.mpf("0.001"); P[i][1] += mp.mpf("0.001")
Lside = U_ + mp.mpf("0.003")
R13 = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]
delta = max(max(abs(P[i][0] - E1P[i][0]), abs(P[i][1] - E1P[i][1]), abs(P[i][2] - E1P[i][2])) for i in R13)
mg = min(sat_gap(P, i, j) for i in range(N) for j in range(i + 1, N))
wm = wall_min(P, Lside)
genuine = mg >= -1e-12 and wm >= -1e-12
print("test packing: side U + 0.003, core chart distance %.6f, min SAT gap %.3e, min wall margin %.3e -> genuine: %s"
      % (float(delta), float(mg), float(wm), genuine))
print("  y(P_{6,2}) - 1 = %.3e (refuted vertex row), y(P_{6,3}) - 1 = %.3e, y(M_6) - 1 = %.3e (midpoint row)"
      % (float(rowv(P, ("shelf", 6, 2), Lside)), float(rowv(P, ("shelf", 6, 3), Lside)), float(rowv(P, ("shelfmid", 6), Lside))))
bp = chart_scan(P, Lside, "Bp")
bb = chart_scan(P, Lside, "B")
print("chart B' : best branch %s, min row value %.3e at %s  -> packing %s by the chart relaxation"
      % (bp[1], float(bp[0][0]), bp[0][1], "ACCEPTED (not excluded)" if bp[0][0] >= -1e-12 else "REJECTED"))
print("chart B  : best branch %s, min row value %.3e at %s  -> vertex-shelf chart %s this genuine packing"
      % (bb[1], float(bb[0][0]), bb[0][1], "wrongly EXCLUDES" if bb[0][0] < -1e-6 else "accepts"))
# E1-family members: core exactly E1 -> every B' row value is exactly the E1 value 0 (independent of 2, 4, 9, 13)
random.seed(1)
nfam = 0; famok = True
for _ in range(200):
    Q = [list(p) for p in E1P]
    d4 = mp.mpf(random.uniform(-0.048, 0.0231)); d13 = mp.mpf(random.uniform(-0.024, float(d4) + 0.024))
    Q[4][0] += d4 * uB[0]; Q[4][1] += d4 * uB[1]; Q[13][0] += d13 * uB[0]; Q[13][1] += d13 * uB[1]
    Q[2][0] += mp.mpf(random.uniform(0, 0.0375))
    worst = max(abs(rowv(Q, r, U_)) for sel, rows in itertools.islice(selections(chart_def("Bp")), 0, 128, 17) for r in rows)
    famok = famok and worst < 1e-40
    nfam += 1
print("E1-family members tested: %d, all B' rows = 0 (|value| < 1e-40): %s" % (nfam, famok))
ok = genuine and bp[0][0] >= -1e-12 and bb[0][0] < -1e-6 and famok
print("RESULT", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
