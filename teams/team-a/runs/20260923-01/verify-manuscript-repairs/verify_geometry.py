#!/opt/homebrew/bin/python3
"""verify-manuscript-repairs: own exact geometry checks for edits M1, M2, M5 (and f1's pair-witness text).

Written from scratch by this worker; no producer, auditor or resolver code is imported or run.
Inputs (data only):
  * the M1 configuration printed in resolve/ff1-manuscript-audit-f0/certify_m1_m3.out @ f505750
    (hard-coded below; every property is recomputed here),
  * archive/packing17_proof_7pc6f5x7/reviews/master_parallel_audit_r2_20260922/phase_witness_certificate.json
    (centres and frames only),
  * archive/legacy_workspace/candidate_data.json (E1, float discovery only, labelled).
All decisions except the E1 section use fractions.Fraction.
Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/verify-manuscript-repairs/verify_geometry.py
Expected last line: "GEOMETRY: <n> checks, 0 FAIL".
"""
import json, math, os, itertools
from fractions import Fraction as F

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *[".."] * 5))
L0 = F(11689, 2500); s = F(3937, 4000); d = L0 - 4 * s; gam = L0 - 4; D = s + d
C = [(k * s + d, (k + 1) * s) for k in range(4)]          # open bands
B = [(i + gam, F(i + 1)) for i in range(4)]               # open windows' complements
NCHK = [0]; NFAIL = [0]

def check(name, cond, info=""):
    NCHK[0] += 1
    if not cond:
        NFAIL[0] += 1
    print(("[PASS] " if cond else "[FAIL] ") + name + (("  (" + info + ")") if info else ""))

def square(c, u):
    v = (-u[1], u[0])
    assert u[0] ** 2 + u[1] ** 2 == 1
    pts = [(c[0] + a * u[0] / 2 + b * v[0] / 2, c[1] + a * u[1] / 2 + b * v[1] / 2)
           for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    return {"c": c, "u": u, "v": v, "pts": pts, "w": abs(u[0]) + abs(u[1])}

def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]

def interiors_disjoint(P, Q, normals):
    """Closed convex polygons P,Q: interiors disjoint iff some edge normal weakly separates (SAT)."""
    for n in normals:
        a = [dot(n, p) for p in P]; b = [dot(n, p) for p in Q]
        if max(a) <= min(b) or max(b) <= min(a):
            return True
    return False

def rect_pts(xr, yr):
    return [(xr[0], yr[0]), (xr[1], yr[0]), (xr[1], yr[1]), (xr[0], yr[1])]

def int_meets_open_rect(S, xr, yr):
    # int S meets the open rectangle xr x yr  iff  int S meets int(closure)  iff  no SAT separation
    return not interiors_disjoint(S["pts"], rect_pts(xr, yr), [(1, 0), (0, 1), S["u"], S["v"]])

def fval(w):
    return w - gam * (w * w - 1)

def individual(S, k, r):
    """Individual conditions of SOLUTION.tex (thm:samecell's region R_j) for cell (k,r); returns list of failures."""
    bad = []
    x, y = S["c"]; w = S["w"]; f = fval(w)
    if not all(0 <= p[0] <= L0 and 0 <= p[1] <= L0 for p in S["pts"]):
        bad.append("containment")
    if not (k * s + f / 2 <= x <= (k + 1) * s + d - f / 2):
        bad.append("x-band box")
    if not (r * s + f / 2 <= y <= (r + 1) * s + d - f / 2):
        bad.append("y-band box")
    for kk in range(4):
        if kk == k: continue
        for i in range(4):
            if int_meets_open_rect(S, C[kk], B[i]):
                bad.append("C%d x B%d" % (kk, i))
    for l in range(4):
        if l == r: continue
        for i in range(4):
            if int_meets_open_rect(S, B[i], C[l]):
                bad.append("B%d x C%d" % (i, l))
    if k in (1, 2) and r in (1, 2):
        # four open corner quadrants of lem:corner (not needed for the cells used here)
        if x + w / 2 > (k + 1) * s + d and y + w / 2 > (r + 1) * s + d: bad.append("quadrant ++")
        if x - w / 2 < k * s and y - w / 2 < r * s: bad.append("quadrant --")
        if x - w / 2 < k * s and y + w / 2 > (r + 1) * s + d: bad.append("quadrant -+")
        if x + w / 2 > (k + 1) * s + d and y - w / 2 < r * s: bad.append("quadrant +-")
    return bad

def sat_deficit(S1, S2):
    """g = min_n (h - |n.(a1-a2)|) over the four edge normals; interiors meet iff g > 0."""
    h = F(1, 2) + (abs(dot(S1["u"], S2["u"])) + abs(dot(S1["u"], S2["v"]))) / 2
    diff = (S1["c"][0] - S2["c"][0], S1["c"][1] - S2["c"][1])
    best = None
    for n in (S1["u"], S1["v"], S2["u"], S2["v"]):
        val = h - abs(dot(n, diff))
        if best is None or val < best[0]:
            best = (val, n)
    return best, h

def clip(poly, a, b):
    """Keep the part of convex polygon poly on the left of directed line a->b (CCW clipping polygon)."""
    out = []
    def side(p):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    for i in range(len(poly)):
        P, Q = poly[i], poly[(i + 1) % len(poly)]
        sp, sq = side(P), side(Q)
        if sp >= 0: out.append(P)
        if (sp > 0 and sq < 0) or (sp < 0 and sq > 0):
            t = sp / (sp - sq)
            out.append((P[0] + t * (Q[0] - P[0]), P[1] + t * (Q[1] - P[1])))
    return out

def area(poly):
    if len(poly) < 3: return F(0)
    return abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
                   for i in range(len(poly)))) / 2

def ccw(pts):
    a = sum(pts[i][0] * pts[(i + 1) % 4][1] - pts[(i + 1) % 4][0] * pts[i][1] for i in range(4))
    return pts if a > 0 else pts[::-1]

def inter_area(S1, S2):
    poly = ccw(S1["pts"]); Q = ccw(S2["pts"])
    for i in range(4):
        poly = clip(poly, Q[i], Q[(i + 1) % 4])
        if not poly: return F(0)
    return area(poly)

def hchord(S, y):
    xs = []
    P = S["pts"]
    for i in range(4):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % 4]
        if y1 != y2 and min(y1, y2) <= y <= max(y1, y2):
            xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
    return max(xs) - min(xs) if xs else F(0)

# ---------------------------------------------------------------- M1 / M2
print("== M1/M2: exact configuration in the excluded class f1+f2>D (cell (0,1)) ==")
u2 = (F(21107271, 28892729), F(19730000, 28892729))
a1 = (F(1, 2), F(22071, 10000))
a2 = (F(22355691988959634537, 16695795781348820000), F(4521357293084503217, 3339159156269764000))
Q1 = square(a1, (F(1), F(0))); Q2 = square(a2, u2)
f1, f2 = fval(Q1["w"]), fval(Q2["w"])
check("M1: frame 2 is an exact unit frame; tilt(theta2) in degrees (float, eye) = %.4f" % math.degrees(math.atan2(19730000, 21107271)), True)
check("M1: orientation pair lies in the regime f1+f2 > D", f1 + f2 > D, "f1+f2-D = %.6f" % float(f1 + f2 - D))
b1 = individual(Q1, 0, 1); b2 = individual(Q2, 0, 1)
check("M1: square 1 satisfies every individual condition of cell (0,1) (box, containment, 24 rectangles)", not b1, str(b1))
check("M1: square 2 satisfies every individual condition of cell (0,1)", not b2, str(b2))
(g, nstar), h = sat_deficit(Q1, Q2)
check("M1: the squares overlap (g>0), consistent with thm:samecell", g > 0, "g = %s ~ %.8f" % (g, float(g)))
check("M1: g < 0.0115 - 0.0009 and g < 0.01151 (leaf-centre sampled minimum)", g < F(106, 10000) and g < F(1151, 100000))
# separating displacement: move a2 along the minimising normal by g
diff = (a1[0] - a2[0], a1[1] - a2[1]); sgn = 1 if dot(nstar, diff) >= 0 else -1
a2p = (a2[0] - sgn * g * nstar[0], a2[1] - sgn * g * nstar[1])
Q2p = square(a2p, u2)
disp_sup = max(abs(a2p[0] - a2[0]), abs(a2p[1] - a2[1]))
check("M1: moving centre 2 by g*n* (sup-norm displacement <= g) separates the interiors",
      interiors_disjoint(Q1["pts"], Q2p["pts"], [Q1["u"], Q1["v"], Q2["u"], Q2["v"]]) and disp_sup <= g,
      "sup-norm displacement %.8f" % float(disp_sup))
A = inter_area(Q1, Q2)
check("M2: exact intersection area of this admissible in-class pair is positive and < 1.6e-4", 0 < A < F(16, 100000),
      "area = %.9f" % float(A))
check("M2 sanity: clipping returns area 1 for a square with itself", inter_area(Q1, Q1) == 1 and inter_area(Q2, Q2) == 1)

# ---------------------------------------------------------------- M5 / f1 pair witness
print("== M5: pair witness (phase_witness_certificate.json, centres and frames only) ==")
P = os.path.join(ROOT, "archive/packing17_proof_7pc6f5x7/reviews/master_parallel_audit_r2_20260922/phase_witness_certificate.json")
dat = json.load(open(P))
W = []
for key in ("single", "reflected"):
    c = tuple(F(t) for t in dat[key]["centre"]); u = tuple(F(t) for t in dat[key]["u"])
    W.append(square(c, u))
check("M5: frames are (21/29, 20/29) and (21/29, -20/29)", W[0]["u"] == (F(21, 29), F(20, 29)) and W[1]["u"] == (F(21, 29), F(-20, 29)))
check("M5: both squares contained in [0,L0]^2",
      all(0 <= p[0] <= L0 and 0 <= p[1] <= L0 for S in W for p in S["pts"]))
check("M5: interiors disjoint (exact SAT)", interiors_disjoint(W[0]["pts"], W[1]["pts"], [W[0]["u"], W[0]["v"], W[1]["u"], W[1]["v"]]))
def bands(lo, hi):
    return [k for k in range(4) if lo < C[k][1] and hi > C[k][0]]
T = []
for j, S in enumerate(W):
    x, y = S["c"]; f = fval(S["w"])
    kx = bands(x - f / 2, x + f / 2); ky = bands(y - f / 2, y + f / 2)
    check("M5: A_%d meets only C_%d, A'_%d meets only C_3" % (j + 1, j + 1, j + 1), kx == [j + 1] and ky == [3],
          "A bands %s, A' bands %s" % (kx, ky))
    k = kx[0]
    lo = max(x - f / 2, C[k][0]); hi = min(x + f / 2, C[k][1])
    T.append((lo - k * s, hi - k * s))
    check("M5: A_%d within [k s,(k+1)s+d] and A'_%d within [3s,4s+d] (one-band box)" % (j + 1, j + 1),
          k * s <= x - f / 2 and x + f / 2 <= (k + 1) * s + d and 3 * s <= y - f / 2 and y + f / 2 <= 4 * s + d)
    bad = [b for b in individual(S, k, 3) if b not in ("x-band box", "y-band box")]
    check("M5: square %d avoids the 24 open rectangles C_k' x B (k'!=%d) and B x C_l (l!=3)" % (j + 1, k), not bad, str(bad))
check("M5: phase intervals T_1 < T_2 (sup T_1 <= inf T_2), both nonempty inside I=(d,s)",
      T[0][0] < T[0][1] <= T[1][0] < T[1][1] and d <= T[0][0] and T[1][1] <= s,
      "T1=(%.5f,%.5f) T2=(%.5f,%.5f)" % tuple(float(t) for t in T[0] + T[1]))
check("M5: the pair has f1+f2 <= D (it lies outside the SC1 regime, as the text implies)", fval(W[0]["w"]) + fval(W[1]["w"]) <= D)
y0 = F(59, 20)
check("M5: y = 59/20 lies in C_2 and strictly inside both y-projections",
      C[2][0] < y0 < C[2][1] and all(S["c"][1] - S["w"] / 2 < y0 < S["c"][1] + S["w"] / 2 for S in W))
tot = hchord(W[0], y0) + hchord(W[1], y0)
check("M5: the two horizontal chords at y=59/20 sum to 511433/400000 > gamma", tot == F(511433, 400000) and tot > gam,
      "sum = %s" % tot)

# ---------------------------------------------------------------- E1 description (float, labelled)
print("== E1 description used in M4 / f1 replacement (FLOAT DISCOVERY, eye only) ==")
E = json.load(open(os.path.join(ROOT, "archive/legacy_workspace/candidate_data.json")))
Lf = float(E["L"]); sq = []
for r in E["squares"]:
    c, sn = float(r["cos"]), float(r["sin"])
    t = math.atan2(sn, c) % (math.pi / 2); t = min(t, math.pi / 2 - t)
    sq.append((float(r["x"]), float(r["y"]), t))
tilts = sorted(round(math.degrees(t), 3) for _, _, t in sq)
print("   E1 tilts (deg):", tilts)
zero = sum(1 for t in tilts if t < 1e-9); t398 = sum(1 for t in tilts if abs(t - 39.805) < 0.01); t366 = sum(1 for t in tilts if abs(t - 36.624) < 0.01)
print("   [eye] zero tilts:", zero, " ~39.805 deg:", t398, " ~36.624 deg:", t366, " N(>1/64 rad):", sum(1 for _, _, t in sq if t > 1 / 64))
wf = lambda t: math.cos(t) + math.sin(t)
best = None
for idx in itertools.combinations(range(17), 5):
    for axis in (0, 1):
        iv = sorted(((sq[i][axis], i) for i in idx))
        ok = all(iv[m + 1][0] - iv[m][0] >= (1 / wf(sq[iv[m][1]][2]) + 1 / wf(sq[iv[m + 1][1]][2])) / 2 - 1e-12 for m in range(4))
        if ok:
            ts = [sq[i][2] for _, i in iv]
            cost = sum(1 / wf(t) for t in ts) + 0.5 * (wf(ts[0]) - 1 / wf(ts[0])) + 0.5 * (wf(ts[-1]) - 1 / wf(ts[-1]))
            if best is None or cost < best[0]:
                best = (cost, axis, [round(math.degrees(t), 2) for t in ts])
print("   [eye] smallest cost of an actual five-chain of E1's inscribed boxes:", best)
print("   [eye] 2+3/w(39.805 deg) =", 2 + 3 / wf(math.radians(39.805)), " L_E1 =", Lf)
print("GEOMETRY: %d checks, %d FAIL" % (NCHK[0], NFAIL[0]))
