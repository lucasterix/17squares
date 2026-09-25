#!/usr/bin/env python3
"""Non-author exact re-check for the audit of order-research (run 20260925-06).
Independent code: imports nothing from the author. Fraction arithmetic only.
Replay (worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260925-06/xaudit-order-research/xcheck.py
"""
import json, subprocess, hashlib, sys
from fractions import Fraction as F
from itertools import combinations
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
def gshow(ref):
    return subprocess.run([GIT, "show", ref], capture_output=True, check=True).stdout
out = {}

def square(x, y, c, s, side=F(1)):
    u = (c, s); J = (-s, c); h = side / 2
    V = [(x + h*(a*u[0] + b*J[0]), y + h*(a*u[1] + b*J[1])) for a, b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    return {"c": (x, y), "u": u, "J": J, "V": V}
def rect(x, y, hx, hy):
    V = [(x-hx, y-hy), (x+hx, y-hy), (x+hx, y+hy), (x-hx, y+hy)]
    return {"c": (x, y), "u": (F(1), F(0)), "J": (F(0), F(1)), "V": V}
def dot(a, b): return a[0]*b[0] + a[1]*b[1]
def normals(P, Q):
    ns = []
    for K in (P, Q):
        for v in (K["u"], K["J"]):
            ns += [v, (-v[0], -v[1])]
    return ns
def margin(P, Q, n):  # >=0 iff n separates with P on the low side (n points P->Q)
    return min(dot(n, v) for v in Q["V"]) - max(dot(n, v) for v in P["V"])
def valid_normals(P, Q):
    return [n for n in normals(P, Q) if margin(P, Q, n) >= 0]
def xproj(K): xs = [v[0] for v in K["V"]]; return min(xs), max(xs)
def yproj(K): ys = [v[1] for v in K["V"]]; return min(ys), max(ys)
def open_overlap(a, b): return max(a[0], b[0]) < min(a[1], b[1])
def slice_at(K, x):  # exact vertical slice [a,b] of convex polygon at x
    ys = []
    V = K["V"]
    for i in range(4):
        (x0, y0), (x1, y1) = V[i], V[(i+1) % 4]
        if x0 == x1:
            if x0 == x: ys += [y0, y1]
        elif min(x0, x1) <= x <= max(x0, x1):
            t = (x - x0) / (x1 - x0); ys.append(y0 + t*(y1 - y0))
    return (min(ys), max(ys)) if ys else None
def transpose(K):
    return {"c": (K["c"][1], K["c"][0]), "u": (K["u"][1], K["u"][0]), "J": (K["J"][1], K["J"][0]),
            "V": [(v[1], v[0]) for v in K["V"]]}
def acyclic(n, arcs):
    indeg = [0]*n; adj = [[] for _ in range(n)]
    for i, j in arcs: adj[i].append(j); indeg[j] += 1
    st = [i for i in range(n) if indeg[i] == 0]; order = []
    while st:
        i = st.pop(); order.append(i)
        for j in adj[i]:
            indeg[j] -= 1
            if indeg[j] == 0: st.append(j)
    return len(order) == n, order

def order_analysis(Ks, L):
    """Return x-orientation built from SEP-CONE (sign of n_y over ALL valid normals),
    with an independent slice check at the midpoint and quarter points of each overlap."""
    n = len(Ks); arcs = []; bad = []; oriented = 0
    for i, j in combinations(range(n), 2):
        pi, pj = xproj(Ks[i]), xproj(Ks[j])
        if not open_overlap(pi, pj): continue
        oriented += 1
        ns = valid_normals(Ks[i], Ks[j])
        signs = {(n_[1] > 0) - (n_[1] < 0) for n_ in ns}
        if len(ns) == 0 or 0 in signs or len(signs) != 1: bad.append((i, j, "sep-cone", sorted(signs))); continue
        sgn = signs.pop()
        lo, hi = max(pi[0], pj[0]), min(pi[1], pj[1])
        for t in (F(1,4), F(1,2), F(3,4)):
            x = lo + t*(hi - lo); si, sj = slice_at(Ks[i], x), slice_at(Ks[j], x)
            ok = (si[1] <= sj[0]) if sgn > 0 else (sj[1] <= si[0])
            if not ok: bad.append((i, j, "slice", str(x)))
        arcs.append((i, j) if sgn > 0 else (j, i))
    ac, order = acyclic(n, arcs)
    return {"oriented_pairs": oriented, "bad": bad, "acyclic": ac, "topo_order_bottom_to_top": order}, arcs

def load(js):
    d = json.loads(js); L = F(d["L"])
    Ks = [square(F(q["x"]), F(q["y"]), F(q["cos"]), F(q["sin"])) for q in d["squares"]]
    return d, L, Ks

# ---------- E1 at L=V -------------------------------------------------------
raw = gshow("49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json")
out["E1_sha256"] = hashlib.sha256(raw).hexdigest()
d, L, Ks = load(raw)
assert L == F(11689, 2500)
unitframes = all(K["u"][0]**2 + K["u"][1]**2 == 1 for K in Ks)
contained = all(0 <= c <= L for K in Ks for v in K["V"] for c in v)
sat_all = all(valid_normals(Ks[i], Ks[j]) for i, j in combinations(range(17), 2))
xo, xarcs = order_analysis(Ks, L)
Kt = [transpose(K) for K in Ks]
yo, yarcs = order_analysis(Kt, L)   # in transposed coords: "below" == left
both = set(frozenset(a) for a in xarcs) & set(frozenset(a) for a in yarcs)
twocyc = sorted(tuple(sorted(a)) for a in set(xarcs) if (a[1], a[0]) in set(yarcs))
out["E1"] = {"unit_frames": unitframes, "contained": contained, "SAT_all_136": sat_all,
             "x": xo, "y": yo, "pairs_overlapping_both_axes": len(both),
             "union_2cycles": twocyc, "n_union_2cycles": len(twocyc)}

# CROSS-STACK exact sanity on E1: every near-axis M (cos=1), x1,x2 = the two ends of its open
# core projection shrunk by 1/10^6 (core side 3937/4000); check the inequality with exact slices.
cs = []; s = F(3937, 4000)
xarcset = set(xarcs)
for m, M in enumerate(Ks):
    if M["u"] != (1, 0): continue
    for x1, x2 in ((M["c"][0]-s/2+F(1,10**6), M["c"][0]+s/2-F(1,10**6)), (M["c"][0]+s/2-F(1,10**6), M["c"][0]-s/2+F(1,10**6))):
        B = [b for b in range(17) if b != m and open_overlap((x1, x1), (x1, x1)) is False and xproj(Ks[b])[0] < x1 < xproj(Ks[b])[1] and (b, m) in xarcset]
        C = [c for c in range(17) if c != m and xproj(Ks[c])[0] < x2 < xproj(Ks[c])[1] and (m, c) in xarcset]
        lhs = sum(slice_at(Ks[b], x1)[1] - slice_at(Ks[b], x1)[0] for b in B) \
            + slice_at(M, x2)[1] - slice_at(M, x1)[0] \
            + sum(slice_at(Ks[c], x2)[1] - slice_at(Ks[c], x2)[0] for c in C)
        cs.append((m, len(B), len(C), lhs <= L, float(L - lhs)))
out["E1_cross_stack"] = {"instances": len(cs), "all_hold": all(r[3] for r in cs),
                         "min_slack_float_info": min(r[4] for r in cs)}

# ---------- C4 and C1 -------------------------------------------------------
u = (F(3,5), F(4,5))
A0, A1 = square(F(0), F(0), *u), square(F(4,5), F(-3,5), *u)
vn = valid_normals(A0, A1)
out["C4"] = {"valid_normals": [[str(a) for a in n_] for n_ in vn],
             "x_overlap": open_overlap(xproj(A0), xproj(A1)), "y_overlap": open_overlap(yproj(A0), yproj(A1)),
             "0_left_of_1": all(n_[0] > 0 for n_ in vn), "1_below_0": all(n_[1] < 0 for n_ in vn)}
S0, S1 = rect(F(1,2), F(1,2), F(1,2), F(1,2)), rect(F(3,2), F(1,2), F(1,2), F(1,2))
out["C1"] = {"open_x_overlap": open_overlap(xproj(S0), xproj(S1)), "slice0_at_1": [str(t) for t in slice_at(S0, F(1))],
             "slice1_at_1": [str(t) for t in slice_at(S1, F(1))]}

# ---------- ATC slope bound: tan(1/64) <= (1/64)/(1-(1/64)^2/2) < 1/63 -------
t = F(1, 64); ub = t / (1 - t*t/2)
out["tan_bound"] = {"upper_bound_tan_1_64": str(ub), "lt_1_63": ub < F(1, 63)}

# ---------- BAND pieces: COREBAR-CEILING table (transcribed from CORELINE_CEILING.tex @7250a76)
tab = [(3236231322,3389358390,'F'),(500001348,4173998652,'A'),(500001348,500001348,'A'),(1647635404,2109759166,'F'),
       (3071704212,2058075920,'F'),(3966986470,2704209445,'F'),(500001348,1500004044,'A'),(1428088900,3371309418,'H'),
       (2385450038,2796627194,'F'),(1500004044,500001348,'A'),(2323987942,4173998652,'A'),(4173998652,500001348,'A'),
       (3173995956,500001348,'A'),(2333889578,1371207892,'F'),(4173998652,4173998652,'A'),(500001348,2611924480,'A'),
       (4172750478,1500004044,'A')]
fr = {'A': (F(1), F(0)), 'F': (F(320868544865,501219115393), F(385050618168,501219115393)),
      'H': (F(376373021103,468959811665), F(279761780704,468959811665))}
def band_family(sq, near, Lb, horizontal=False):
    s = F(3937, 4000); fam = []
    for i, K in enumerate(sq):
        if i in near:
            x, y = K["c"]; fam.append(rect(x, y, F(1,2), s/2) if horizontal else rect(x, y, s/2, F(1,2)))
        else: fam.append(K)
    pairs_ok = all(valid_normals(fam[i], fam[j]) for i, j in combinations(range(len(fam)), 2))
    full_overlaps = sum(1 for i, j in combinations(range(len(sq)), 2) if not valid_normals(sq[i], sq[j]))
    return fam, pairs_ok, full_overlaps
cb = [square(F(x, 10**9), F(y, 10**9), *fr[f]) for x, y, f in tab]
nearA = {i for i, (_, _, f) in enumerate(tab) if f == 'A'}
res = {}
for hz in (False, True):
    fam, ok, fo = band_family(cb, nearA, F(2337, 500), hz)
    famo = [transpose(K) for K in fam] if hz else fam
    oa, _ = order_analysis(famo, F(2337, 500))
    res["H" if hz else "V"] = {"pieces_pairwise_interior_disjoint": ok, "order_acyclic": oa["acyclic"], "bad": oa["bad"]}
res["full_square_overlapping_pairs"] = fo
out["COREBAR_band"] = res
# SAC17 (ATC-CROSS reference poses)
sraw = gshow("7250a76:research/master/shared-angle-20260924/SAC17_POSES.json")
sd = json.loads(sraw); sq = [square(F(q["x"]), F(q["y"]), F(q["cos"]), F(q["sin"])) for q in sd["squares"]]
nearS = set(sd["near_indices"])
# ATC-CROSS sets near angles to zero: replace near squares by axis squares at the same centres
sq0 = [square(K["c"][0], K["c"][1], F(1), F(0)) if i in nearS else K for i, K in enumerate(sq)]
res = {}
for hz in (False, True):
    fam, ok, fo = band_family(sq0, nearS, F(sd["L"]), hz)
    famo = [transpose(K) for K in fam] if hz else fam
    oa, _ = order_analysis(famo, F(sd["L"]))
    res["H" if hz else "V"] = {"pieces_pairwise_interior_disjoint": ok, "order_acyclic": oa["acyclic"], "bad": oa["bad"]}
res["full_square_overlapping_pairs"] = fo
res["near_frames_in_file_are_axis"] = all(sq[i]["u"] == (1, 0) for i in nearS)
out["SAC17_band"] = res

exp = (out["E1"]["contained"] and out["E1"]["SAT_all_136"] and not out["E1"]["x"]["bad"] and out["E1"]["x"]["acyclic"]
       and not out["E1"]["y"]["bad"] and out["E1"]["y"]["acyclic"] and out["E1_cross_stack"]["all_hold"]
       and out["C4"]["0_left_of_1"] and out["C4"]["1_below_0"] and out["tan_bound"]["lt_1_63"]
       and all(out[k][h]["pieces_pairwise_interior_disjoint"] and out[k][h]["order_acyclic"] for k in ("COREBAR_band", "SAC17_band") for h in "VH"))
print(json.dumps(out, indent=1, default=str))
print("XAUDIT_EXPECTED" if exp else "XAUDIT_MISMATCH")
