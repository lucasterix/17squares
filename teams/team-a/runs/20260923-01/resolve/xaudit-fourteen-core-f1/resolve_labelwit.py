#!/opt/homebrew/bin/python3
"""Resolver checker for objection C14-LABELWIT (FOURTEEN.tex, Prop. prop:labelwit).

Exact arithmetic only (fractions.Fraction); no floats in any certified step.
Written independently by the resolver; imports nothing from the producer
(fourteen-core) or the auditor (xaudit-fourteen-core).

Replay:  /opt/homebrew/bin/python3 resolve_labelwit.py
Expected last line: RESOLVE_LABELWIT PASS

Parts
  A  the written witness: E-intervals are forced, gamma-level footprints A_i are
     the concentric enlargements by g0=(f0-e0)/2>0; certify that on (s-g0,s) three
     distinct labels {0,1,2} and on (d,d+g0) three distinct labels {1,2,3} are
     demanded (violates Prop. labels for every K(a)).
  B  supplementary rigidity: with all three e_i = e0 and pattern (L on C1,
     S on C1+C2, R on C2), K == {1,2}, E-exclusivity forces f+2e <= 2s+d, and
     f0+2e0 > 2s+d.  Exact equal-width window of the pattern.
  C  the repaired witness (w=23/20 for all three): every demand-level condition
     cited by the proposition, at the gamma level and at the E level, plus
     2e-D>0, 2f-D>0, tilt > 8.03 deg.
  D  strengthening: the repaired footprints are realised by three actual closed
     unit squares (common tilt, centres on the diagonal) with disjoint interiors
     in [0,V]^2; vertical footprints equal horizontal ones (Lambda == {1,2}).
"""
from fractions import Fraction as F
import json, sys

V = F(11689, 2500); s = F(3937, 4000); d = V - 4 * s; gam = V - 4
h = s - d; D = s + d; c = (1 + gam) / 2          # c: E-level threshold (1+gamma)/2
assert d == F(3693, 5000) and gam == F(1689, 2500) and h == F(4913, 20000) and D == F(34457, 20000)
I = (d, s)                                         # phase interval (open)
BAND = {k: (k * s + d, (k + 1) * s) for k in range(4)}     # open bands C_k
GAP = {k: (k * s, k * s + d) for k in range(5)}            # closed gaps G_k

def fz(w, z):            # length of {offset : chord > z}, Lemma chord: w - z(w^2-1)
    return w - z * (w * w - 1)
def f_(w): return fz(w, gam)
def e_(w): return fz(w, c)

def demand(A, k):
    """{a in I : a + k s in A} for open A=(p,q); returned as open interval or None."""
    lo = max(I[0], A[0] - k * s); hi = min(I[1], A[1] - k * s)
    return (lo, hi) if lo < hi else None

def demands(A):
    return {k: demand(A, k) for k in range(4) if demand(A, k) is not None}

def meets(A, B):          # open-open intersection nonempty
    return max(A[0], B[0]) < min(A[1], B[1])

def elementary_points(ivs):
    pts = sorted(set([I[0], I[1]] + [x for iv in ivs for x in iv if I[0] <= x <= I[1]]))
    mids = [(pts[j] + pts[j + 1]) / 2 for j in range(len(pts) - 1)]
    return mids + [p for p in pts if I[0] < p < I[1]]

def inside(x, iv): return iv[0] < x < iv[1]

out = {}
# ------------------------------------------------------------------ Part A
e0 = d + F(3, 5) * h
# e is strictly decreasing on [1, sqrt2]: e'(w) = 1 - 2 c w <= 1 - 2c < 0 since c > 1/2.
assert c > F(1, 2)
lo, hi = F(1), F(1414, 1000); assert hi * hi < 2   # bracket inside [1, sqrt2]
assert e_(lo) > e0 > e_(hi)                         # root w0 in (lo, hi)
for _ in range(60):
    m = (lo + hi) / 2
    if e_(m) > e0: lo = m
    else: hi = m
w0_lo, w0_hi = lo, hi                               # e(w0_lo) > e0 >= e(w0_hi): w0 in (w0_lo, w0_hi]
assert w0_lo > 1
g0_lo = (1 - gam) / 4 * (w0_lo ** 2 - 1)            # g0 = (f0-e0)/2 = ((1-gam)/4)(w0^2-1) > g0_lo > 0
assert g0_lo > 0
# forced E-intervals from the written E-demands (each of length e0):
#   L: E-demand (d, d+3h/5) x {1}   -> E_L = (s, s+d+3h/5)
#   S: (s-2h/5, s) x {1} u (d, d+h/5) x {2} -> E_S = (2s-2h/5, 2s+d+h/5)
#   R: (s-3h/5, s) x {2}            -> E_R = (3s-3h/5, 3s+d)
E_w = {"L": (s, s + d + F(3, 5) * h), "S": (2 * s - F(2, 5) * h, 2 * s + d + F(1, 5) * h),
       "R": (3 * s - F(3, 5) * h, 3 * s + d)}
for nm, E in E_w.items():
    assert E[1] - E[0] == e0, nm
# check that these E-intervals reproduce exactly the written E-demands
assert demands(E_w["L"]) == {1: (d, d + F(3, 5) * h)}
assert demands(E_w["S"]) == {1: (s - F(2, 5) * h, s), 2: (d, d + F(1, 5) * h)}
assert demands(E_w["R"]) == {2: (s - F(3, 5) * h, s)}
# gamma-level footprints contain the g0_lo-enlargements (A_i concentric, half-excess g0 > g0_lo)
A_w_inner = {nm: (E[0] - g0_lo, E[1] + g0_lo) for nm, E in E_w.items()}
dem_w = {nm: demands(A) for nm, A in A_w_inner.items()}
near_s = (s - g0_lo, s); near_d = (d, d + g0_lo)
for (win, labs) in ((near_s, {0: "L", 1: "S", 2: "R"}), (near_d, {1: "L", 2: "S", 3: "R"})):
    for k, nm in labs.items():
        dm = dem_w[nm][k]
        assert dm[0] <= win[0] and win[1] <= dm[1], (nm, k)
out["A_written_witness"] = {
    "e0": str(e0), "w0_bracket": [float(w0_lo), float(w0_hi)],
    "g0_lower_bound": str(g0_lo), "g0_lower_bound_float": float(g0_lo),
    "three_labels_near_s": "labels {0(L),1(S),2(R)} demanded on (s-g0_lo, s)",
    "three_labels_near_d": "labels {1(L),2(S),3(R)} demanded on (d, d+g0_lo)",
    "A_L_meets_C0": meets(A_w_inner["L"], BAND[0]),
    "A_R_meets_C3": meets(A_w_inner["R"], BAND[3])}
assert out["A_written_witness"]["A_L_meets_C0"] and out["A_written_witness"]["A_R_meets_C3"]

# ------------------------------------------------------------------ Part B
# necessary: f + 2e <= 2s + d for equal widths in pattern (L1, S12, R2), K == {1,2}.
# at w0: f0 + 2 e0 = 3 e0 + 2 g0 > 3 e0 + 2 g0_lo
lhs_lo = 3 * e0 + 2 * g0_lo
assert lhs_lo > 2 * s + d
out["B_rigidity_written_widths"] = {"f0+2e0-(2s+d) lower bound": float(lhs_lo - 2 * s - d)}
# equal-width feasibility window [w_Phi, w_D): Phi(w)=f+2e decreasing, e decreasing
def bis(fun, lo, hi, n=60):     # fun(lo) true, fun(hi) false, monotone
    assert fun(lo) and not fun(hi)
    for _ in range(n):
        m = (lo + hi) / 2
        if fun(m): lo = m
        else: hi = m
    return lo, hi
wPhi = bis(lambda w: f_(w) + 2 * e_(w) > 2 * s + d, F(1), F(1414, 1000))   # w >= wPhi[1] => Phi <= 2s+d
wD = bis(lambda w: 2 * e_(w) > D, F(1), F(1414, 1000))                        # w <= wD[0] => 2e > D
out["B_equal_width_window"] = {"w_Phi_bracket": [float(x) for x in wPhi], "w_D_bracket": [float(x) for x in wD],
                               "w0_below_window": w0_hi < wPhi[0]}
assert w0_hi < wPhi[0]

# ------------------------------------------------------------------ Part C
w = F(23, 20); e = e_(w); f = f_(w)
assert e == F(1759619, 2000000) and f == F(932119, 1000000)
g = (f - e) / 2; y = (e - d) / 2
A = {"L": (s, s + f), "S": (2 * s - y - g, 2 * s + d + y + g), "R": (3 * s + d - f, 3 * s + d)}
E = {nm: (iv[0] + g, iv[1] - g) for nm, iv in A.items()}          # concentric, length e
for nm in A:
    assert A[nm][1] - A[nm][0] == f and E[nm][1] - E[nm][0] == e
K = {1: 1, 2: 1}            # multiset {1,2}: multiplicity of each label; n_k = 4 - mult
n = {k: 4 - K.get(k, 0) for k in range(4)}
# types at gamma level
tA = {}
for nm, iv in A.items():
    bands = [k for k in range(4) if meets(iv, BAND[k])]
    tA[nm] = bands
assert tA == {"L": [1], "S": [1, 2], "R": [2]}
assert GAP[1][0] <= A["L"][0] <= GAP[1][1] and BAND[1][0] < A["L"][1] < BAND[1][1]      # type L, k=1
assert BAND[2][0] < A["R"][0] < BAND[2][1] and GAP[3][0] <= A["R"][1] <= GAP[3][1]      # type R, k=2
assert A["S"][0] < GAP[2][0] and GAP[2][1] < A["S"][1]                                   # S contains G_2
# E-level types (informational) and containment E subset A
for nm in A: assert A[nm][0] < E[nm][0] and E[nm][1] < A[nm][1]
dA = {nm: demands(iv) for nm, iv in A.items()}
dE = {nm: demands(iv) for nm, iv in E.items()}
# Prop. labels at gamma level: every demanded label in K; no label thrice; K constant (monotone)
labels_used = sorted({k for nm in dA for k in dA[nm]})
assert labels_used == [1, 2]
all_iv = [iv for nm in dA for iv in dA[nm].values()] + [iv for nm in dE for iv in dE[nm].values()]
max_users = {1: 0, 2: 0}; max_labels = 0
for a in elementary_points(all_iv):
    act = {}
    for nm in dA:
        for k, iv in dA[nm].items():
            if inside(a, iv): act.setdefault(k, []).append(nm)
    for k, users in act.items():
        assert k in K and len(users) <= 2          # in K(a); a label used thrice would force {k,k}
        max_users[k] = max(max_users[k], len(users))
    max_labels = max(max_labels, len(act))
    # E-exclusivity on 3-core columns (n_k = 3): at most one E-demand per label
    for k in range(4):
        users = [nm for nm in dE if k in dE[nm] and inside(a, dE[nm][k])]
        if n[k] == 3: assert len(users) <= 1, (a, k, users)
        if n[k] == 4: assert len(users) == 0
assert max_labels <= 2
# wall lemma
for nm, iv in A.items():
    assert iv[1] >= 1 and iv[0] <= V - 1
# centres fit: x - w/2 >= 0, x + w/2 <= V
xc = {nm: (iv[0] + iv[1]) / 2 for nm, iv in A.items()}
for nm in xc: assert xc[nm] - w / 2 >= 0 and xc[nm] + w / 2 <= V
# measures
meas = lambda dd: sum(iv[1] - iv[0] for iv in dd.values())
out["C_repaired"] = {
    "w": "23/20", "e": str(e), "f": str(f), "g": str(g), "y": str(y),
    "A": {nm: [str(x) for x in iv] for nm, iv in A.items()},
    "gamma_demands": {nm: {k: [str(x) for x in iv] for k, iv in dd.items()} for nm, dd in dA.items()},
    "E_demands": {nm: {k: [str(x) for x in iv] for k, iv in dd.items()} for nm, dd in dE.items()},
    "E_measures_minus_(e-d)": {nm: str(meas(dE[nm]) - (e - d)) for nm in dE},
    "gamma_measures": {nm: str(meas(dA[nm])) for nm in dA},
    "max_users_per_label": max_users, "max_labels_per_phase": max_labels,
    "label1_E_gap": str(dE["S"][1][0] - dE["L"][1][1]),
    "label2_E_gap": str(dE["R"][2][0] - dE["S"][2][1]),
    "2e-D": str(2 * e - D), "2f-D": str(2 * f - D)}
assert 2 * e - D > 0 and 2 * f - D > 0
assert dE["S"][1][0] >= dE["L"][1][1] and dE["R"][2][0] >= dE["S"][2][1]
assert f + 2 * e <= 2 * s + d
# tilt: sin t = (23 - sqrt(271))/40, cos t = (23 + sqrt(271))/40 (roots of z^2 - w z + (w^2-1)/2)
# discriminant of z^2 - w z + (w^2-1)/2 is w^2 - 2(w^2-1) = 2 - w^2 = 271/400
assert w * w - 2 * (w * w - 1) == 2 - w * w == F(271, 400)
def arctan_bounds(x, N=30):      # alternating series, x in (0,1): partial sums bracket arctan x
    S = F(0); lo_hi = []
    for k in range(N):
        S += (-1) ** k * x ** (2 * k + 1) / (2 * k + 1); lo_hi.append(S)
    return min(lo_hi[-1], lo_hi[-2]), max(lo_hi[-1], lo_hi[-2])
a5 = arctan_bounds(F(1, 5)); a239 = arctan_bounds(F(1, 239))
pi_hi = 16 * a5[1] - 4 * a239[0]
x_hi = F(803, 100) * pi_hi / 180               # >= 8.03 deg in radians
# sin t > x_hi  <=>  sqrt(271) < 23 - 40 x_hi  <=> 271 < (23-40x_hi)^2 (both sides positive)
assert 23 - 40 * x_hi > 0 and F(271) < (23 - 40 * x_hi) ** 2
# then sin t > x_hi >= 8.03deg(rad) > sin(8.03deg) and t in [0,pi/4] => t > 8.03deg; also sin t > 1/64 > sin(1/64)
assert x_hi > F(1, 64)
out["C_tilt"] = {"pi_upper": float(pi_hi), "x_hi_rad": float(x_hi), "t_gt_8.03deg": True}

# ------------------------------------------------------------------ Part D
# three closed unit squares, common signed tilt theta (cos,sin as above), centres (x_i, x_i)
aLS = xc["S"] - xc["L"]; aSR = xc["R"] - xc["S"]
assert aLS == aSR and aLS > 0
# edge normal u=(cos,sin) of both squares: u.(a,a) = a(cos+sin) = a w; half-projections 1/2 each
assert aLS * w >= 1 and 2 * aLS * w >= 1
# containment: bounding box half-width w/2 in both axes, centres identical in x and y
for nm in xc: assert xc[nm] - w / 2 >= 0 and xc[nm] + w / 2 <= V
out["D_diagonal_realisation"] = {
    "centres": {nm: str(xc[nm]) for nm in xc}, "a": str(aLS), "a*w-1": str(aLS * w - 1),
    "note": "vertical footprints A'_i = A_i (same centre coordinate, same f,e); Lambda == {1,2}"}

json.dump(out, open("resolve_labelwit.json", "w"), indent=1, default=str)
print("A: written witness -> labels {0,1,2} on (s-g0,s), {1,2,3} on (d,d+g0); g0 >", float(g0_lo))
print("B: f0+2e0-(2s+d) >", float(lhs_lo - 2 * s - d), "; equal-width window w in [%.6f, %.6f)" % (float(wPhi[1]), float(wD[0])))
print("C: repaired w=23/20: 2e-D =", float(2 * e - D), "; label E gaps", float(dE["S"][1][0] - dE["L"][1][1]), float(dE["R"][2][0] - dE["S"][2][1]))
print("D: diagonal realisation a*w-1 =", float(aLS * w - 1))
print("RESOLVE_LABELWIT PASS")
