#!/opt/homebrew/bin/python3
"""sn-audit: independent NON-AUTHOR exact controls for SHORT-NEIGHBOUR.

Written from scratch by the Team A auditor (run 20260924-19, A-20260924-016).
It does NOT import or execute the master check.py.  All certificate
arithmetic is exact (fractions.Fraction).  The only floats appear in the
clearly labelled display fields (degrees) and are never used in a decision.

Replay (from the worktree root, never with python -O):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-19/sn-audit/sn_audit_check.py
Expected last line:  SN-AUDIT EXACT CONTROLS: ALL PASS
Output file: teams/team-a/runs/20260924-19/sn-audit/SN_AUDIT_CHECKS.json
Inputs are read with `git show a47d209:<path>` (read-only) and pinned by sha256.
"""
import hashlib
import json
import math
import subprocess
import sys
from fractions import Fraction as Fr
from itertools import combinations
from pathlib import Path

assert __debug__, "never run with python -O"

GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
PIN = "a47d209"
OBJ = "research/master/short-neighbour-20260924/"
E1V = "research/master/spatial-structure-20260924/inputs/e1v.json"
JW = "research/master/joint-model-20260924/WITNESS_SIMPLE.json"
E1DEC = "archive/legacy_workspace/candidate_data.json"
R2 = Fr(5, 4)                      # R_*^2, R_* = sqrt(5)/2
OUT = {}


def show(path, commit=PIN):
    return subprocess.run([GIT, "-C", str(ROOT), "show", f"{commit}:{path}"],
                          capture_output=True, check=True).stdout


def sha(b):
    return hashlib.sha256(b).hexdigest()


# ---------------------------------------------------------------- geometry
def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def J(a):                     # rotation by +pi/2
    return (-a[1], a[0])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def n2(a):
    return dot(a, a)


def halfwidth(n, w):
    """Support radius of the unit square with unit axis w in unit direction n."""
    return (abs(dot(n, w)) + abs(dot(n, J(w)))) / 2


def sat_gap(p, u, q, v):
    """max over the four edge normals of the weak separation gap.

    Closed convex polygons with nonempty interior have disjoint interiors iff
    some edge normal n of either one gives |n.(q-p)| >= h_P(n) + h_Q(n)
    (Minkowski-sum facet argument, re-derived in the report, item 3).
    Hence: interiors disjoint  <=>  sat_gap >= 0;  overlap  <=>  sat_gap < 0.
    """
    d = sub(q, p)
    return max(abs(dot(n, d)) - halfwidth(n, u) - halfwidth(n, v)
               for n in (u, J(u), v, J(v)))


def contained(p, u, L):
    """Axis-aligned bounding box of the square lies in [0,L]^2 (support form)."""
    hx = (abs(u[0]) + abs(u[1])) / 2        # support in x and in y coincide
    return p[0] - hx >= 0 and p[0] + hx <= L and p[1] - hx >= 0 and p[1] + hx <= L


def short_graph(P, strict=True):
    E = []
    for i, j in combinations(range(len(P)), 2):
        r2 = n2(sub(P[i], P[j]))
        if (r2 < R2) if strict else (r2 <= R2):
            E.append((i, j))
    adj = [set() for _ in P]
    for i, j in E:
        adj[i].add(j)
        adj[j].add(i)
    return E, adj


def components(n, adj):
    parent = list(range(n))

    def f(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for i in range(n):
        for j in adj[i]:
            a, b = f(i), f(j)
            if a != b:
                parent[max(a, b)] = min(a, b)
    comp = {}
    for i in range(n):
        comp.setdefault(f(i), []).append(i)
    return sorted(sorted(c) for c in comp.values())


def triangles(adj):
    n = len(adj)
    return [(i, j, k) for i, j, k in combinations(range(n), 3)
            if j in adj[i] and k in adj[i] and k in adj[j]]


def port(pi, ui, pj):
    """Signed port of j in the frame of i per Lemma 1; returns (index, normal, transverse)."""
    d = sub(pj, pi)
    x, y = dot(ui, d), dot(J(ui), d)
    vals = [(0, x, y), (1, -x, y), (2, y, x), (3, -y, x)]
    hit = [(k, a, b) for k, a, b in vals if a >= 1]
    return hit


def reduce_rel(ui, uj):
    """(c,s) of theta_j - theta_i rotated by a multiple of pi/2 into c>|s|.

    Returns (c', s'): cos and sin of the unique representative eps in
    (-pi/4, pi/4) of theta_j - theta_i mod pi/2 (requires |s'| != c')."""
    c, s = dot(ui, uj), dot(J(ui), uj)
    for _ in range(4):
        if c > abs(s):
            return c, s
        c, s = s, -c                   # multiply by -i: subtract pi/2
    raise AssertionError("relative angle exactly pi/4 mod pi/2")


def cmul(a, b):
    return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])


def seg_cross(a, b, c, d):
    """True iff closed segments ab and cd share a point other than a common endpoint."""
    def orient(p, q, r):
        v = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        return (v > 0) - (v < 0)

    def onseg(p, q, r):   # r on closed segment pq, given collinear
        return min(p[0], q[0]) <= r[0] <= max(p[0], q[0]) and min(p[1], q[1]) <= r[1] <= max(p[1], q[1])
    shared = {a, b} & {c, d}
    o1, o2, o3, o4 = orient(a, b, c), orient(a, b, d), orient(c, d, a), orient(c, d, b)
    if shared:
        # adjacent edges: they intersect elsewhere only if collinear and overlapping
        if o1 == 0 and o2 == 0:
            e1 = b if a in shared else a          # far endpoint of ab
            e2 = d if c in shared else c          # far endpoint of cd
            return onseg(a, b, e2) or onseg(c, d, e1)
        return False
    if o1 * o2 < 0 and o3 * o4 < 0:
        return True
    for (p, q, r, o) in ((a, b, c, o1), (a, b, d, o2), (c, d, a, o3), (c, d, b, o4)):
        if o == 0 and onseg(p, q, r):
            return True
    return False


def degenerate_order(adj, k):
    """Greedy peeling: True iff every nonempty subgraph has a vertex of degree <= k."""
    alive = set(range(len(adj)))
    while alive:
        v = next((v for v in sorted(alive) if len(adj[v] & alive) <= k), None)
        if v is None:
            return False
        alive.remove(v)
    return True


def fundamental_cycles(n, adj, E):
    parent, seen = {}, set()
    for r in range(n):
        if r in seen:
            continue
        seen.add(r)
        parent[r] = None
        stack = [r]
        while stack:
            x = stack.pop()
            for y in sorted(adj[x]):
                if y not in seen:
                    seen.add(y)
                    parent[y] = x
                    stack.append(y)
    tree = {(min(v, p), max(v, p)) for v, p in parent.items() if p is not None}

    def path_to_root(v):
        out = [v]
        while parent[out[-1]] is not None:
            out.append(parent[out[-1]])
        return out
    cycles = []
    for (i, j) in E:
        if (i, j) in tree:
            continue
        pi, pj = path_to_root(i), path_to_root(j)
        common = next(x for x in pi if x in set(pj))
        cyc = pi[:pi.index(common) + 1] + list(reversed(pj[:pj.index(common)]))
        cycles.append(cyc)             # closed walk i -> ... -> common -> ... -> j -> i
    return cycles


def lemma_checks_on_packing(P, U, L, name, expect_legal):
    """All conclusions of SHORT_NEIGHBOURS on one exact rational pose set."""
    n = len(P)
    for u in U:
        assert n2(u) == 1, f"{name}: non-unit orientation"
    res = {"name": name, "N": n, "L": str(L)}
    res["all_contained"] = all(contained(p, u, L) for p, u in zip(P, U))
    gaps = {(i, j): sat_gap(P[i], U[i], P[j], U[j]) for i, j in combinations(range(n), 2)}
    overlaps = sorted(k for k, g in gaps.items() if g < 0)
    res["overlaps"] = [list(o) for o in overlaps]
    res["min_centre_dist2"] = str(min(n2(sub(P[i], P[j])) for i, j in combinations(range(n), 2)))
    E, adj = short_graph(P)
    res["edges"] = [list(e) for e in E]
    res["edge_count"] = len(E)
    C = components(n, adj)
    res["components"] = C
    res["degrees"] = [len(a) for a in adj]
    res["triangles"] = [list(t) for t in triangles(adj)]
    res["closest_r2_to_threshold"] = str(min(abs(n2(sub(P[i], P[j])) - R2)
                                           for i, j in combinations(range(n), 2)))
    # Lemma 1 / 2: ports in the frame of each endpoint, injective per vertex
    ports_ok, inj_ok = True, True
    for i in range(n):
        used = []
        for j in adj[i]:
            hit = port(P[i], U[i], P[j])
            if len(hit) != 1 or not (hit[0][2] ** 2 < Fr(1, 4)):
                ports_ok = False
            else:
                used.append(hit[0][0])
        if len(used) != len(set(used)):
            inj_ok = False
    res["lemma1_ports_valid"] = ports_ok
    res["lemma2_ports_injective"] = inj_ok
    # Lemma 3, inequality (2), all pairs: 4 r^2 >= (1 + w)^2
    ineq2 = all(4 * n2(sub(P[i], P[j])) >= (1 + abs(dot(U[i], U[j])) + abs(dot(J(U[i]), U[j]))) ** 2
                for i, j in combinations(range(n), 2))
    res["ineq2_all_pairs"] = ineq2
    res["ineq2_pairs_checked"] = n * (n - 1) // 2
    # short edges: tan(delta) <= 3/10 implies delta <= arctan(3/10) < 3/10
    tmax = Fr(0)
    for i, j in E:
        c, s = reduce_rel(U[i], U[j])
        tmax = max(tmax, abs(s) / c)
    res["max_tan_delta_on_edges"] = str(tmax)
    res["delta_lt_3_10_on_edges"] = tmax <= Fr(3, 10)
    res["max_delta_on_edges_deg_display_only"] = math.degrees(math.atan(float(tmax)))
    # Theorem 5: straight-line planarity, empty diameter disks, 2N-4, 3-degenerate
    res["diameter_disks_empty"] = all(
        4 * n2(sub(P[z], ((P[a][0] + P[b][0]) / 2, (P[a][1] + P[b][1]) / 2))) > n2(sub(P[a], P[b]))
        for a, b in E for z in range(n) if z not in (a, b))
    res["no_edge_crossings"] = not any(seg_cross(P[a], P[b], P[c], P[d])
                                       for (a, b), (c, d) in combinations(E, 2))
    res["edges_le_2N_minus_4"] = len(E) <= 2 * n - 4
    res["three_degenerate"] = degenerate_order(adj, 3)
    res["max_degree_le_4"] = max(res["degrees"]) <= 4
    # Theorem 6: exact winding on a cycle basis: product of reduced unit complex numbers
    cyc_info = []
    for cyc in fundamental_cycles(n, adj, E):
        prod = (Fr(1), Fr(0))
        walk = cyc + [cyc[0]]
        for a, b in zip(walk, walk[1:]):
            prod = cmul(prod, reduce_rel(U[a], U[b]))
        # |sum eps| < len*0.3 <= 1.5 < 2*pi, so prod == 1 certifies sum eps == 0 exactly
        cyc_info.append({"cycle": cyc, "length": len(cyc), "winding_zero": prod == (1, 0)})
    res["cycle_basis"] = cyc_info
    # Component frames in one interval of length < pi/6 (exact tangent criterion)
    comp_int = []
    for c in C:
        r = c[0]
        ts = []
        for v in c:
            cc, ss = reduce_rel(U[r], U[v])
            ts.append(ss / cc)                  # tan of representative in (-pi/4, pi/4)
        tM, tm = max(ts), min(ts)
        ok = 3 * (tM - tm) ** 2 < (1 + tM * tm) ** 2   # length < pi/6
        comp_int.append({"component": c, "common_interval_lt_pi_over_6": ok})
    res["component_frame_intervals"] = comp_int
    comp_of = {v: k for k, c in enumerate(C) for v in c}
    res["within_component_pairs_disjoint"] = all(comp_of[i] != comp_of[j] for i, j in overlaps)
    res["short_edges_disjoint"] = all(gaps[e] >= 0 for e in E)
    res["overlaps_between_components"] = all(comp_of[i] != comp_of[j] for i, j in overlaps)
    if expect_legal:
        assert res["all_contained"] and not overlaps, f"{name}: not legal"
    return res


def load_poses(raw):
    d = json.loads(raw)
    P = [(Fr(s["x"]), Fr(s["y"])) for s in d["squares"]]
    U = [(Fr(s["cos"]), Fr(s["sin"])) for s in d["squares"]]
    return P, U, Fr(d["L"]), d


# ---------------------------------------------------------------- section 0: pins
man = json.loads(show(OBJ + "MANIFEST.json"))
pins = {}
for f in man["files"]:
    b = show(f["path"])
    pins[f["path"]] = sha(b) == f["sha256"]
assert all(pins.values()), pins
# identical at the dispatch input commit c6746771
for f in man["files"]:
    assert show(f["path"], "c67467717d79c259102178184770efb7c2117c77") == show(f["path"]), f["path"]
e1v_raw, jw_raw = show(E1V), show(JW)
assert sha(e1v_raw) == "80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70"
assert sha(jw_raw) == "1436aff5aa0165546fa591204e3eb72493163b4f9a5721b28a2d8dadb5811628"
# E1V is byte-identical to Team B's exact rational E1-at-V packing (49d4f23)
teamb = show("teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json", "49d4f23")
OUT["pins"] = {"manifest_all_match": True, "identical_at_c6746771": True,
               "e1v_sha256": sha(e1v_raw), "joint_witness_sha256": sha(jw_raw),
               "e1v_identical_to_teamB_49d4f23_e1_rational_at_V": teamb == e1v_raw}
assert teamb == e1v_raw

# ---------------------------------------------------------------- section 1: sharpness
AX = (Fr(1), Fr(0))


def rot(p, u):
    return (p[0] * u[0] - p[1] * u[1], p[0] * u[1] + p[1] * u[0])


T = [(Fr(0), Fr(0)), (Fr(1), Fr(0)), (Fr(1, 2), Fr(1))]
S = [(Fr(0), Fr(0)), (Fr(1), Fr(1, 2)), (Fr(1), Fr(-1, 2)), (Fr(-1), Fr(1, 2)),
     (Fr(-1), Fr(-1, 2)), (Fr(0), Fr(1)), (Fr(0), Fr(-1))]
sharp = []
for u in [AX, (Fr(3, 5), Fr(4, 5)), (Fr(5, 13), Fr(12, 13)), (Fr(-8, 17), Fr(15, 17))]:
    shift = (Fr(7, 3), Fr(-11, 7))
    for name, cfg in (("triangle", T), ("degree_six", S)):
        Pc = [(rot(p, u)[0] + shift[0], rot(p, u)[1] + shift[1]) for p in cfg]
        Uc = [u] * len(Pc)
        g = [sat_gap(Pc[i], Uc[i], Pc[j], Uc[j]) for i, j in combinations(range(len(Pc)), 2)]
        legal = all(x >= 0 for x in g)
        contacts = sum(1 for x in g if x == 0)
        Ew, adjw = short_graph(Pc, strict=False)
        Es, adjs = short_graph(Pc, strict=True)
        rec = {"config": name, "rotation": [str(u[0]), str(u[1])], "legal": legal,
               "zero_gap_contacts": contacts,
               "weak_graph_triangles": len(triangles(adjw)),
               "weak_graph_max_degree": max(len(a) for a in adjw),
               "strict_graph_triangles": len(triangles(adjs)),
               "strict_graph_max_degree": max(len(a) for a in adjs),
               "dist2_from_first": sorted(str(n2(sub(p, Pc[0]))) for p in Pc[1:])}
        assert legal
        if name == "triangle":
            assert rec["weak_graph_triangles"] == 1 and rec["strict_graph_triangles"] == 0
        else:
            assert rec["weak_graph_max_degree"] == 6 and rec["strict_graph_max_degree"] <= 4
            assert all(n2(sub(p, Pc[0])) <= R2 for p in Pc[1:])
            assert rec["weak_graph_triangles"] > 0 and rec["strict_graph_triangles"] == 0
        sharp.append(rec)
OUT["sharpness"] = sharp

# ---------------------------------------------------------------- section 2: rational triple


def box_dist2_range(p, q, rho):
    """Exact min/max of |Q-P|^2 over P in p+[-rho,rho]^2, Q in q+[-rho,rho]^2.

    Q-P ranges over exactly the box (q-p)+[-2rho,2rho]^2, coordinates independent."""
    lo = hi = Fr(0)
    for k in range(2):
        d = abs(q[k] - p[k])
        lo += max(Fr(0), d - 2 * rho) ** 2
        hi += (d + 2 * rho) ** 2
    return lo, hi


F3 = [(Fr(0), Fr(0)), (Fr(21, 20), Fr(0)), (Fr(21, 40), Fr(9, 10))]
D3 = [n2(sub(F3[i], F3[j])) for i, j in combinations(range(3), 2)]
assert D3 == [Fr(441, 400), Fr(1737, 1600), Fr(1737, 1600)]
assert all(1 < d < R2 for d in D3)
tri = {"squared_distances": [str(d) for d in D3]}
for rho in (Fr(1, 1000), Fr(3, 200), Fr(1, 40)):
    rng = [box_dist2_range(F3[i], F3[j], rho) for i, j in combinations(range(3), 2)]
    tri[f"rho_{rho}"] = {"min_dist2": [str(a) for a, b in rng], "max_dist2": [str(b) for a, b in rng],
                         "all_short_hence_excluded_all_angles": all(b < R2 for a, b in rng),
                         "all_gt_1_disk_condition_strict": all(a > 1 for a, b in rng)}
assert tri["rho_1/1000"]["all_short_hence_excluded_all_angles"]
assert tri["rho_1/1000"]["all_gt_1_disk_condition_strict"]
# author's claimed intermediate bounds (26/25, 53/50, 11/10) re-derived exactly
rng = [box_dist2_range(F3[i], F3[j], Fr(1, 1000)) for i, j in combinations(range(3), 2)]
assert all(Fr(26, 25) ** 2 < d < Fr(53, 50) ** 2 for d in D3)
assert all(a > 1 and b < Fr(11, 10) ** 2 for a, b in rng) and Fr(11, 10) ** 2 < R2
assert tri["rho_1/40"]["all_short_hence_excluded_all_angles"]     # auditor strengthening
assert tri["rho_3/200"]["all_short_hence_excluded_all_angles"] and tri["rho_3/200"]["all_gt_1_disk_condition_strict"]
# same orientation passes (2) (w=1: need r >= 1) on the whole rho=1/1000 box
tri["same_orientation_passes_ineq2_on_box"] = all(a >= 1 for a, b in rng)
OUT["rational_triple"] = tri

# ---------------------------------------------------------------- section 3: degree-five star
F6 = [(Fr(0), Fr(0)), (Fr(11, 10), Fr(0)), (Fr(17, 50), Fr(21, 20)), (Fr(-89, 100), Fr(13, 20)),
      (Fr(-89, 100), Fr(-13, 20)), (Fr(17, 50), Fr(-21, 20))]
E6, adj6 = short_graph(F6)
assert E6 == [(0, k) for k in range(1, 6)] and not triangles(adj6)
assert all(n2(sub(p, q)) > 1 for p, q in combinations(F6, 2))
star = {"edges": [list(e) for e in E6], "spoke_dist2": [str(n2(p)) for p in F6[1:]],
        "min_leaf_leaf_dist2": str(min(n2(sub(p, q)) for p, q in combinations(F6[1:], 2)))}
rho = Fr(1, 1000)
spk = [box_dist2_range(F6[0], F6[k], rho) for k in range(1, 6)]
ll = [box_dist2_range(F6[i], F6[j], rho) for i, j in combinations(range(1, 6), 2)]
star["rho_1/1000_spokes_short"] = all(b < R2 for a, b in spk)
star["rho_1/1000_all_pairs_gt_1"] = all(a > 1 for a, b in spk + ll)
star["rho_1/1000_leaf_pairs_not_short"] = all(a >= R2 for a, b in ll)
assert star["rho_1/1000_spokes_short"] and star["rho_1/1000_all_pairs_gt_1"] and star["rho_1/1000_leaf_pairs_not_short"]
OUT["degree_five_star"] = star

# ---------------------------------------------------------------- section 4: E1V and joint witness
P1, U1, L1, d1 = load_poses(e1v_raw)
P2, U2, L2, d2 = load_poses(jw_raw)
assert L1 == Fr(11689, 2500) and L2 == Fr(2337, 500)
r1 = lemma_checks_on_packing(P1, U1, L1, "E1V", expect_legal=True)
r2 = lemma_checks_on_packing(P2, U2, L2, "JOINT_WITNESS", expect_legal=False)
EXP_COMP = [[0, 3, 4, 5, 7, 8, 13], [1], [2, 6, 9, 15], [10], [11, 12, 16], [14]]
for r in (r1, r2):
    assert r["edge_count"] == 13 and r["components"] == EXP_COMP, r["name"]
    assert not r["triangles"] and r["lemma1_ports_valid"] and r["lemma2_ports_injective"]
    assert r["ineq2_all_pairs"] and r["delta_lt_3_10_on_edges"] and r["max_degree_le_4"]
    assert r["diameter_disks_empty"] and r["no_edge_crossings"] and r["edges_le_2N_minus_4"]
    assert r["three_degenerate"] and all(c["winding_zero"] for c in r["cycle_basis"])
    assert all(c["common_interval_lt_pi_over_6"] for c in r["component_frame_intervals"])
    assert r["all_contained"]
assert r1["edges"] == r2["edges"]
assert r1["overlaps"] == []
assert len(r2["overlaps"]) == 10 and r2["overlaps_between_components"] and r2["within_component_pairs_disjoint"]
assert r2["short_edges_disjoint"]
tilted = sorted(set(range(17)) - set(d2["near_indices"]))
OUT["E1V"] = r1
OUT["JOINT_WITNESS"] = r2
OUT["joint_witness_tilted_set_equals_big_component"] = tilted == EXP_COMP[0]

# ---------------------------------------------------------------- section 5: E1 decimals (control)
d0 = json.loads(show(E1DEC))
P0 = [(Fr(s["x"]), Fr(s["y"])) for s in d0["squares"]]
E0, adj0 = short_graph(P0)
C0 = components(17, adj0)
mr = min(abs(n2(sub(P0[i], P0[j])) - R2) for i, j in combinations(range(17), 2))
OUT["E1_decimal_control"] = {
    "note": "60-digit decimal E1 data read as exact rationals; graph facts only",
    "edges": [list(e) for e in E0], "edge_count": len(E0), "components": C0,
    "triangles": len(triangles(adj0)), "max_degree": max(len(a) for a in adj0),
    "min_abs_dist2_minus_5_4": str(mr), "min_abs_dist2_minus_5_4_float_display": float(mr),
    "same_edges_as_E1V": [list(e) for e in E0] == r1["edges"]}
assert not triangles(adj0) and max(len(a) for a in adj0) <= 4 and mr > Fr(1, 10 ** 6)

# ---------------------------------------------------------------- section 6: TeX structure
tex = show(OBJ + "SHORT_NEIGHBOURS.tex").decode()
body = tex.replace("\\{", "").replace("\\}", "")
depth, ok = 0, True
for ch in body:
    depth += (ch == "{") - (ch == "}")
    ok &= depth >= 0
import re
begins = re.findall(r"\\begin\{(\w+)\}", tex)
ends = re.findall(r"\\end\{(\w+)\}", tex)
labels = set(re.findall(r"\\label\{([^}]*)\}", tex))
refs = set(re.findall(r"\\ref\{([^}]*)\}", tex))
OUT["tex_structure"] = {"braces_balanced": ok and depth == 0,
                        "begin_end_multiset_equal": sorted(begins) == sorted(ends),
                        "refs_resolved": refs <= labels, "labels": sorted(labels),
                        "note": "structural check only; no TeX engine available"}
assert OUT["tex_structure"]["braces_balanced"] and OUT["tex_structure"]["begin_end_multiset_equal"]
assert OUT["tex_structure"]["refs_resolved"]

# ---------------------------------------------------------------- section 6b: PDF text vs TeX (structural)
import zlib
pdf = show(OBJ + "SHORT_NEIGHBOURS.pdf")
ptxt = ""
for m in re.finditer(rb"stream\r?\n", pdf):
    st = m.end()
    en = pdf.find(b"endstream", st)
    try:
        dd = zlib.decompressobj().decompress(pdf[st:en])
    except zlib.error:
        continue
    if b"TJ" in dd or b"Tj" in dd:
        ptxt += b"".join(re.findall(rb"\((.*?)(?<!\\)\)", dd)).decode("latin1")
for k, v in {"\\033": "ff", "\\034": "fi", "\\035": "fl", "\\036": "ffi", "\\037": "ffl"}.items():
    ptxt = ptxt.replace(k, v)
ptxt = ptxt.replace("-", "")
tb = tex.split("\\begin{document}")[1]
tb = re.sub(r"\$[^$]*\$", "", tb)
tb = re.sub(r"\\\[.*?\\\]", "", tb, flags=re.S)
tb = re.sub(r"\\[a-zA-Z]+(\{[^}]*\})?", "", tb)
words = re.findall(r"[A-Za-z]{7,}", tb)
consts = ["2501=2000", "4501=2000", "1737=1600", "441=400", "89=100", "21=40", "26=25", "53=50", "11=10", "1=1000"]
OUT["pdf_vs_tex"] = {"tex_prose_words_ge7": len(words), "missing_in_pdf": [w for w in words if w not in ptxt],
                     "constants_present": all(c in ptxt for c in consts),
                     "note": "structural text-stream comparison only; no TeX engine"}
assert not OUT["pdf_vs_tex"]["missing_in_pdf"] and OUT["pdf_vs_tex"]["constants_present"]

# ---------------------------------------------------------------- section 6c: scalar facts used in the proofs
t = Fr(3, 10)
sc = {
    "w(3/10) lower Taylor value == 2501/2000": 1 - t * t / 2 + t - t ** 3 / 6 == Fr(2501, 2000),
    "(4501/2000)^2 > 5 i.e. sqrt5-1 < 2501/2000": Fr(4501, 2000) ** 2 > 5,
    "2sqrt5 < 3+sqrt3 <=> 16/9 < 3": Fr(16, 9) < 3,
    "arctan(1/2) < pi/6 <=> (1/2)^2 < 1/3": Fr(1, 4) < Fr(1, 3),
    "r^2<5/4 => 1/r^2 > 4/5 = cos^2(arctan 1/2)": Fr(1) / R2 == Fr(4, 5),
    "cap: R^2<5/4 => h^2=R^2-1<1/4 => 2h<1": R2 - 1 == Fr(1, 4),
    "5 edges * 3/10 = 3/2 < pi/2 needs pi > 3": Fr(5) * t == Fr(3, 2),
}
OUT["scalar_facts"] = {k: bool(v) for k, v in sc.items()}
assert all(sc.values())

# ---------------------------------------------------------------- section 7: author CHECKS comparison (info)
ac = json.loads(show(OBJ + "CHECKS.json"))
OUT["author_checks_json_agreement"] = {
    "E1V_edges": [list(e) for e in ac["comparisons"][0]["edges"]] == r1["edges"],
    "JW_edges": [list(e) for e in ac["comparisons"][1]["edges"]] == r2["edges"],
    "JW_overlaps": [list(e) for e in ac["comparisons"][1]["overlaps"]] == r2["overlaps"],
    "components": ac["comparisons"][1]["components"] == r2["components"],
    "note": "information only; my verdict rests on my own computation above"}
assert all(v for k, v in OUT["author_checks_json_agreement"].items() if k != "note")

(HERE / "SN_AUDIT_CHECKS.json").write_text(json.dumps(OUT, indent=1, default=str) + "\n")
print("E1V edges", r1["edge_count"], "components", r1["components"])
print("JW overlaps", r2["overlaps"])
print("E1V max delta on edges (deg, display)", round(r1["max_delta_on_edges_deg_display_only"], 4))
print("E1 decimal min |r^2-5/4| (display)", float(mr))
print("SN-AUDIT EXACT CONTROLS: ALL PASS")
