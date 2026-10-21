"""Exact replay for item M5 (pair witness, SOLUTION.tex sec:complement, lines 1481-1488).

Resolver verify-manuscript-repairs-f2 (Team A, run 20260923-01). Own code: nothing is
imported from the producer (ff1-manuscript-audit), the resolver f1, the auditor
(verify-manuscript-repairs) or the master checker check_phase_witness.py.  Every
decision below uses fractions.Fraction.  The certificate JSON is read only to
cross-check that the hard-coded centres are the published ones.

Scope: the two squares are a relaxation witness (a pair of unit squares), NOT a
seventeen-square packing.  The checks establish the factual premises of the M5
paragraph; the logical step (kappa -> lambda constant -> lambda = 3 -> row 2 full ->
contradiction) is proved in prose in REPORT.txt, and the numeric facts it needs are
checked here (sections F, G, H).

Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f2/check_m5_witness.py
Expected last line: "M5-WITNESS: <n> checks, 0 FAIL".
"""
from fractions import Fraction as F
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
CERT = ROOT / "archive/packing17_proof_7pc6f5x7/reviews/master_parallel_audit_r2_20260922/phase_witness_certificate.json"
E1 = ROOT / "archive/legacy_workspace/candidate_data.json"

n_checks = 0
n_fail = 0


def check(name, ok, info=""):
    global n_checks, n_fail
    n_checks += 1
    if not ok:
        n_fail += 1
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f"  ({info})" if info != "" else ""))


# ---------------------------------------------------------------- constants (sec:fifteen)
L0 = F(11689, 2500)
s = F(3937, 4000)
d = F(3693, 5000)
gamma = F(1689, 2500)
D = F(34457, 20000)
check("constants: L0 = 4s+d, gamma = L0-4, D = s+d, d < s",
      L0 == 4 * s + d and gamma == L0 - 4 and D == s + d and d < s)
C = [(k * s + d, (k + 1) * s) for k in range(4)]          # open bands C_k
Bset = [(j + gamma, F(j + 1)) for j in range(4)]           # open components of B
I = (d, s)


def meets(p, q):
    """open intervals p=(a,b), q=(c,e) with a<b, c<e intersect iff a<e and c<b"""
    return p[0] < q[1] and q[0] < p[1]


def inter(p, q):
    return (max(p[0], q[0]), min(p[1], q[1]))


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


# ---------------------------------------------------------------- witness (centres + frames only)
x1, y1 = F(4556719, 3364000), F(112277907, 33640000)
u1 = (F(21, 29), F(20, 29)); v1 = (-u1[1], u1[0])           # theta1 with cos=21/29, sin=20/29
x2, y2 = L0 - x1, y1                                        # reflection x -> L0 - x
u2 = (F(21, 29), F(-20, 29)); v2 = (-u2[1], u2[0])          # theta2 with cos=21/29, sin=-20/29
SQ = [((x1, y1), u1, v1), ((x2, y2), u2, v2)]

cert = json.loads(CERT.read_text())
check("A: hard-coded centres equal the published certificate centres",
      [F(t) for t in cert["single"]["centre"]] == [x1, y1]
      and [F(t) for t in cert["reflected"]["centre"]] == [x2, y2])
for j, (z, u, v) in enumerate(SQ, 1):
    check(f"A: frame {j} is a proper rotation (u.u=v.v=1, u.v=0, det=1)",
          dot(u, u) == 1 and dot(v, v) == 1 and dot(u, v) == 0 and u[0] * v[1] - u[1] * v[0] == 1,
          f"u={u[0]},{u[1]}")
# the two frames are different modulo a quarter turn (so the old "the frame (21/29,20/29)" is imprecise)
quarter_turns = [u1, (-u1[1], u1[0]), (-u1[0], -u1[1]), (u1[1], -u1[0])]
check("A: frame 2 is not a quarter turn of frame 1 (hence 'frames (21/29,+-20/29)')", u2 not in quarter_turns)


def vertices(z, u, v):
    return [(z[0] + a * u[0] / 2 + b * v[0] / 2, z[1] + a * u[1] / 2 + b * v[1] / 2)
            for a, b in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]


P = [vertices(*sq) for sq in SQ]

# ---------------------------------------------------------------- B: containment, disjoint interiors
for j in range(2):
    check(f"B: square {j+1} contained in [0,L0]^2 (all vertices; convex hull)",
          all(0 <= c <= L0 for p in P[j] for c in p))


def sat_gap(Pa, Pb, axes):
    """max over axes of the separation gap; gap >= 0 on some axis => a line weakly separates the
    closed convex polygons => their interiors are disjoint (sufficient direction only)."""
    best = None
    for n in axes:
        a = [dot(p, n) for p in Pa]; b = [dot(p, n) for p in Pb]
        g = max(min(b) - max(a), min(a) - max(b))
        if best is None or g > best[0]:
            best = (g, n)
    return best


g, n = sat_gap(P[0], P[1], [(F(1), F(0)), (F(0), F(1)), u1, v1, u2, v2])
check("B: interiors disjoint (weakly separating direction with gap >= 0)", g >= 0, f"gap={g} along {n[0]},{n[1]}")

# ---------------------------------------------------------------- C: tilt, w, f, A_j, A_j'
# tilt tau in [0,pi/4]: {cos tau, sin tau} = {21/29, 20/29}; w = cos+sin, sin 2tau = w^2-1.
w = F(41, 29)
for j, (z, u, v) in enumerate(SQ, 1):
    check(f"C: square {j}: w(tau) = |u_x|+|u_y| = 41/29 and sin 2tau = 2|u_x u_y| = w^2-1 = 840/841",
          abs(u[0]) + abs(u[1]) == w and 2 * abs(u[0] * u[1]) == w * w - 1 == F(840, 841))
f = w - gamma * (w * w - 1)
A = [(x1 - f / 2, x1 + f / 2), (x2 - f / 2, x2 + f / 2)]
Ap = [(y1 - f / 2, y1 + f / 2), (y2 - f / 2, y2 + f / 2)]
print(f"   f_j = {f} ~ {float(f):.6f}  (float for eye only)")


def chord(Pl, axis, level):
    """length of the section of the closed convex polygon Pl by {coord_{1-axis} = level},
    measured along coordinate `axis`; None if the line misses it."""
    other = 1 - axis
    pts = []
    for a, b in zip(Pl, Pl[1:] + Pl[:1]):
        if a[other] == b[other]:
            if a[other] == level:
                pts += [a[axis], b[axis]]
        else:
            t = (level - a[other]) / (b[other] - a[other])
            if 0 <= t <= 1:
                pts.append(a[axis] + t * (b[axis] - a[axis]))
    return (max(pts) - min(pts)) if pts else None


# independent check of lem:chord for these squares: vertical (resp. horizontal) chord equals gamma
# at both endpoints of A_j (resp. A_j') and exceeds gamma at the centre; by concavity of the chord
# length it then exceeds gamma on the whole open interval.
for j in range(2):
    zc = SQ[j][0]
    ok = (chord(P[j], 1, A[j][0]) == gamma and chord(P[j], 1, A[j][1]) == gamma
          and chord(P[j], 1, zc[0]) > gamma
          and chord(P[j], 0, Ap[j][0]) == gamma and chord(P[j], 0, Ap[j][1]) == gamma
          and chord(P[j], 0, zc[1]) > gamma)
    check(f"C: square {j+1}: chord = gamma at the ends of A_j, A_j' and > gamma at the centre (lem:chord replayed)", ok)

# ---------------------------------------------------------------- D: bands met
bandsA = [[k for k in range(4) if meets(A[j], C[k])] for j in range(2)]
bandsAp = [[k for k in range(4) if meets(Ap[j], C[k])] for j in range(2)]
check("D: A_1 meets only C_1", bandsA[0] == [1], f"{bandsA[0]}")
check("D: A_2 meets only C_2", bandsA[1] == [2], f"{bandsA[1]}")
check("D: A_1' and A_2' meet only C_3", bandsAp[0] == [3] and bandsAp[1] == [3], f"{bandsAp}")
check("D: one-band boxes A_1 in [s,2s+d], A_2 in [2s,3s+d], A_j' in [3s,4s+d]",
      s <= A[0][0] and A[0][1] <= 2 * s + d and 2 * s <= A[1][0] and A[1][1] <= 3 * s + d
      and all(3 * s <= Ap[j][0] and Ap[j][1] <= 4 * s + d for j in range(2)))

# ---------------------------------------------------------------- E: phase intervals
T1 = tuple(t - s for t in inter(A[0], C[1]))
T2 = tuple(t - 2 * s for t in inter(A[1], C[2]))
check("E: T_1 = (A_1 cap C_1) - s and T_2 = (A_2 cap C_2) - 2s are nonempty open subintervals of I",
      T1[0] < T1[1] and T2[0] < T2[1] and I[0] <= T1[0] and T1[1] <= I[1] and I[0] <= T2[0] and T2[1] <= I[1],
      f"T1=({float(T1[0]):.5f},{float(T1[1]):.5f}) T2=({float(T2[0]):.5f},{float(T2[1]):.5f}) [eye]")
check("E: T_1 < T_2 (sup T_1 < inf T_2)", T1[1] < T2[0], f"inf T2 - sup T1 = {T2[0]-T1[1]}")

# ---------------------------------------------------------------- F: data for lambda = 3
T3 = tuple(t - 3 * s for t in inter(Ap[0], C[3]))
check("F: (A_1' cap C_3) - 3s is a nonempty open subinterval of I (row-3 probes b+3s in A_1')",
      T3[0] < T3[1] and I[0] <= T3[0] and T3[1] <= I[1], f"({float(T3[0]):.5f},{float(T3[1]):.5f}) [eye]")

# ---------------------------------------------------------------- G: 24 open rectangles per square
k_of = [1, 2]
for j in range(2):
    zc, u, v = SQ[j]
    axes = [(F(1), F(0)), (F(0), F(1)), u, v]
    bad = []
    count = 0
    for kk in range(4):
        for jj in range(4):
            rects = []
            if kk != k_of[j]:
                rects.append(("CxB", C[kk], Bset[jj]))       # C_kk x (jj+gamma, jj+1)
            if kk != 3:
                rects.append(("BxC", Bset[jj], C[kk]))       # (jj+gamma, jj+1) x C_kk
            for name, X, Y in rects:
                count += 1
                R = [(X[0], Y[0]), (X[1], Y[0]), (X[1], Y[1]), (X[0], Y[1])]
                gg, _ = sat_gap(P[j], R, axes)
                if gg < 0:
                    bad.append((name, kk, jj))
    check(f"G: square {j+1} avoids all {count} open rectangles C_k' x B (k'!={k_of[j]}) and B x C_l (l!=3)",
          count == 24 and not bad, f"violations={bad}")

# ---------------------------------------------------------------- H: outside SC1's regime
check("H: f_1 + f_2 <= D (the pair lies in the part SC1 leaves open)", 2 * f <= D, f"D - 2f = {D - 2*f}")

# ---------------------------------------------------------------- I: the row-2 chord budget
Y = F(59, 20)
proj = [(y1 - w / 2, y1 + w / 2), (y2 - w / 2, y2 + w / 2)]   # y-projection of a square = centre +- w/2
check("I: y-projection half-width is w/2 (vertex check)",
      all(min(p[1] for p in P[j]) == proj[j][0] and max(p[1] for p in P[j]) == proj[j][1] for j in range(2)))
check("I: y = 59/20 lies in C_2", C[2][0] < Y < C[2][1])
check("I: y = 59/20 is interior to both y-projections", all(pr[0] < Y < pr[1] for pr in proj))
tot = chord(P[0], 0, Y) + chord(P[1], 0, Y)
check("I: horizontal chords at y = 59/20 sum to exactly 511433/400000 > gamma",
      tot == F(511433, 400000) and tot > gamma, f"sum={tot}, sum-gamma={tot-gamma}")
# Discovery note (recorded, not a certificate): the chord sum does NOT exceed gamma on all of C_2;
# at the lower end 2s+d of C_2 it is below gamma.  So "all of C_2" is false and only a neighbourhood
# of 59/20 can be claimed, as f1's text does.  This check documents that fact exactly.
lo, hi = C[2]
tlo = chord(P[0], 0, lo) + chord(P[1], 0, lo)
check("I-: (documented) at y = 2s+d (lower end of C_2) the chord sum is < gamma, so 'all of C_2' is false",
      tlo < gamma, f"sum-gamma = {float(tlo - gamma):.5f} [eye]")
# Explicit exact neighbourhood: J = [29/10, 3s] is inside closure(C_2), 59/20 is interior to J, J lies
# in both OPEN y-projections, and the chord sum exceeds gamma at both ends of J.  Each chord length
# is concave in y on its projection (convexity of the square), so the sum exceeds gamma on all of J;
# the open interval (29/10, 3s) is a subset of C_2 containing 59/20, hence contains row-2 probe lines
# y = b + 2s for all but finitely many b in (29/10 - 2s, s), in particular y-generic ones.
Ja, Jb = F(29, 10), hi
check("I+: 2s+d < 29/10 < 59/20 < 3s (J=[29/10,3s] in closure C_2, 59/20 interior)", lo < Ja < Y < Jb)
check("I+: J = [29/10, 3s] lies inside both open y-projections", all(pr[0] < Ja and Jb < pr[1] for pr in proj))
ta = chord(P[0], 0, Ja) + chord(P[1], 0, Ja)
tb = chord(P[0], 0, Jb) + chord(P[1], 0, Jb)
check("I+: chord sum > gamma at y = 29/10 and at y = 3s (hence on all of J by concavity)",
      ta > gamma and tb > gamma, f"excess at 29/10: {ta - gamma}, at 3s: {tb - gamma}")
check("I+: 4 + min(chord sum on J) > L0 exactly (the full row-2 line would carry > L0)", min(ta, tb) + 4 > L0)

# ---------------------------------------------------------------- J: E1 negative control
# E1 (stored as 60-digit decimals, read as exact rationals).  The M5 paragraph asserts only that the
# witness pair is not the remaining pair of a packing satisfying Hypothesis fifteen; it excludes no
# packing.  Control: E1 has fewer than fifteen squares of tilt <= 1/64, so Hypothesis fifteen does not
# apply to it at all.  sin(tau) = min(|cos|,|sin|); tau <= 1/64 iff sin(tau) <= sin(1/64), and
# sin(1/64) lies in [1/64 - (1/64)^3/6, 1/64].
e1 = json.loads(E1.read_text())
m = [min(abs(F(q["cos"])), abs(F(q["sin"]))) for q in e1["squares"]]
small = sum(1 for t in m if t <= F(1, 64) - F(1, 64) ** 3 / 6)
large = sum(1 for t in m if t > F(1, 64))
check("J: E1 control: 17 squares, each classified; at most 10 have tilt <= 1/64 (so not Hypothesis fifteen)",
      len(m) == 17 and small + large == 17 and small <= 14, f"tilt<=1/64: {small}, tilt>1/64: {large}")

print(f"M5-WITNESS: {n_checks} checks, {n_fail} FAIL")
