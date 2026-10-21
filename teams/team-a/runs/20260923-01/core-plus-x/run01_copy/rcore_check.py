"""Exact checker for the relaxation R_core (definitions in CORE_ROW.md).

Usage:  /opt/homebrew/bin/python3 rcore_check.py candidate.json [out.json]

candidate.json:
  {"scale_s": "3937/4000", "r": 3,
   "Q1": {"z": ["x","y"], "u": ["c","sg"]}, "Q2": {...},
   "p": ["p1","p2","p3"],            # left coordinates of the three row-r cores (optional; see below)
   "b": ["b1","b2","b3"],            # optional: bottoms of the row-r cores -> R_core+ atoms (C2+)
   "joint_budgets": true}            # include family-C style joint chord budgets (default true)

Every atom is reported with an exact rational EXCESS; the atom is satisfied iff excess <= 0.
Status PASS iff every atom has excess <= 0.  If "p" is absent, only the p-free atoms are evaluated and the
complement counting of G_x(Q_1) u G_x(Q_2) is reported (how many disjoint open s-intervals fit).
All arithmetic is fractions.Fraction. Never run with python -O (assertions are part of the checks).
"""
import json
import sys
from fractions import Fraction as Fr

from core_geom import (Scale, Square, GAMMA, V, square_rect_gap, squares_gap, containment_excess,
                       sup_affine_sum, open_interval_sub, floor_div)


def fr(x):
    return Fr(x) if not isinstance(x, Fr) else x


def evaluate(cand):
    sc = Scale(fr(cand.get("scale_s", "3937/4000")))
    s, d, D = sc.s, sc.d, sc.D
    r = int(cand["r"])
    assert r in (0, 1, 2, 3)
    Q = [Square([fr(t) for t in cand[k]["z"]], [fr(t) for t in cand[k]["u"]]) for k in ("Q1", "Q2")]
    joint = bool(cand.get("joint_budgets", True))
    atoms = []

    def atom(name, excess, extra=None):
        rec = {"atom": name, "excess": str(excess), "ok": excess <= 0}
        if extra:
            rec.update(extra)
        atoms.append(rec)

    # (C0) container and disjoint interiors
    for j in range(2):
        atom("C0 container Q%d" % (j + 1), containment_excess(Q[j]))
    g, ax = squares_gap(Q[0], Q[1])
    atom("C0 disjoint interiors Q1,Q2 (SAT)", -g, {"axis": [str(ax[0]), str(ax[1])]})

    # (C4) pinned full rows: int Q_j avoids B_i x C_l for l != r
    for j in range(2):
        for l in range(4):
            if l == r:
                continue
            for i in range(4):
                g, ax = square_rect_gap(Q[j], sc.B[i], sc.C[l])
                atom("C4 Q%d avoids B%d x C%d" % (j + 1, i, l), -g)

    # shadows and fat intervals
    G = [Q[j].band_projection(0, sc.C[r]) for j in range(2)]
    info = {"G_x": [None if G[j] is None else [str(G[j][0]), str(G[j][1])] for j in range(2)],
            "A_x(fat vertical chords)": [[str(a) for a in Q[j].fat_interval(0)] for j in range(2)],
            "A_y(fat horizontal chords)": [[str(a) for a in Q[j].fat_interval(1)] for j in range(2)],
            "w": [str(Q[j].w) for j in range(2)], "f": [str(Q[j].f) for j in range(2)],
            "F=f1+f2": str(Q[0].f + Q[1].f), "D": str(D), "F<=D": Q[0].f + Q[1].f <= D}
    for j in range(2):
        atom("nonempty G_x(Q%d) (thm:anisotropic + cor:pin)" % (j + 1), Fr(0) if G[j] else Fr(1))
    comps = open_interval_sub(Fr(0), V, [g for g in G if g])
    fits = [(str(a), str(b), floor_div(b - a, s)) for a, b in comps]
    info["complement_components"] = fits
    info["max_cores_fitting"] = sum(f[2] for f in fits)
    atom("(C1)+(C2) feasibility: three open s-intervals fit in [0,V] minus (G1 u G2)",
         Fr(3 - info["max_cores_fitting"]))
    # p-free form of (C1)+(C2)+(C5): cores avoid Phi_j = G_j u (F_x(Q_j) cap J), F_x = proj_x(int Q cap (R x B))
    Fx = []
    for j in range(2):
        parts = [Q[j].band_projection(0, sc.B[i]) for i in range(4)]
        parts = [pp for pp in parts if pp]
        assert parts, "F_x nonempty by cor:connected"
        lo, hi = min(pp[0] for pp in parts), max(pp[1] for pp in parts)
        # cor:connected: the union is one open interval; verify the parts chain together
        parts.sort()
        for (a1, b1), (a2, b2) in zip(parts, parts[1:]):
            assert a2 < b1, "F_x parts must overlap (cor:connected)"
        Fx.append((lo, hi))
    forb = [g for g in G if g]
    for j in range(2):
        for k in range(4):
            a, b = max(Fx[j][0], sc.C[k][0]), min(Fx[j][1], sc.C[k][1])
            if a < b:
                forb.append((a, b))
    comps2 = open_interval_sub(Fr(0), V, forb)
    fits2 = [(str(a), str(b), floor_div(b - a, s)) for a, b in comps2]
    info["F_x"] = [[str(a), str(b)] for a, b in Fx]
    info["complement_components_C2C5"] = fits2
    info["max_cores_fitting_C2C5"] = sum(f[2] for f in fits2)
    atom("(C1)+(C2)+(C5) feasibility: three open s-intervals fit in [0,V] minus (Phi1 u Phi2)",
         Fr(3 - info["max_cores_fitting_C2C5"]))

    if "p" in cand:
        p = [fr(t) for t in cand["p"]]
        assert len(p) == 3
        cores = [(pi, pi + s) for pi in p]
        # (C1)
        atom("C1 p1 >= 0", -p[0])
        atom("C1 p2 >= p1+s", p[0] + s - p[1])
        atom("C1 p3 >= p2+s", p[1] + s - p[2])
        atom("C1 p3+s <= V", p[2] + s - V)
        # (C2)
        for j in range(2):
            for i in range(3):
                g, ax = square_rect_gap(Q[j], cores[i], sc.C[r])
                atom("C2 Q%d avoids core%d x C%d" % (j + 1, i + 1, r), -g)
        # (C2+) R_core+: full open row-r cores (p_i,p_i+s) x (b_i,b_i+s), b_i in [rs, rs+d]  (optional key "b")
        if "b" in cand:
            bb = [fr(t) for t in cand["b"]]
            assert len(bb) == 3
            for i in range(3):
                atom("C2+ b%d >= rs" % (i + 1), r * s - bb[i])
                atom("C2+ b%d <= rs+d" % (i + 1), bb[i] - r * s - d)
                for j in range(2):
                    g, ax = square_rect_gap(Q[j], cores[i], (bb[i], bb[i] + s))
                    atom("C2+ Q%d avoids full core%d (p%d,p%d+s)x(b%d,b%d+s)" % (j + 1, i + 1, i + 1, i + 1, i + 1, i + 1), -g)
        # (C5) pinned full columns over the parts of the row-r cores inside column bands
        for j in range(2):
            for i in range(3):
                for k in range(4):
                    lo = max(cores[i][0], sc.C[k][0])
                    hi = min(cores[i][1], sc.C[k][1])
                    if lo >= hi:
                        continue
                    for m in range(4):
                        g, ax = square_rect_gap(Q[j], (lo, hi), sc.B[m])
                        atom("C5 Q%d avoids (core%d cap C%d) x B%d" % (j + 1, i + 1, k, m), -g)
        if joint:
            knots_x = [v[0] for q in Q for v in q.verts] + [c for pi in p for c in (pi, pi + s)]
            knots_y = [v[1] for q in Q for v in q.verts]
            fx = [lambda t, q=q: q.chord_len(1, t) for q in Q]   # vertical chord length at x=t
            fy = [lambda t, q=q: q.chord_len(0, t) for q in Q]   # horizontal chord length at y=t
            # rows
            for l in range(4):
                budget = GAMMA + (1 if l == r else 0)
                val, where = sup_affine_sum(fy, sc.C[l][0], sc.C[l][1], knots_y)
                atom("JB row C%d chord sum <= %s" % (l, "gamma+1" if l == r else "gamma"), val - budget,
                     {"sup_at": str(where)})
            # columns: pieces of C_k inside cores are full (budget gamma), outside are missing (gamma+1)
            for k in range(4):
                lo, hi = sc.C[k]
                cuts = sorted(set([lo, hi] + [c for pi in p for c in (pi, pi + s) if lo < c < hi]))
                for a, b in zip(cuts, cuts[1:]):
                    mid = (a + b) / 2
                    full = any(ci[0] < mid < ci[1] for ci in cores)
                    budget = GAMMA if full else GAMMA + 1
                    val, where = sup_affine_sum(fx, a, b, knots_x)
                    atom("JB col C%d piece (%s,%s) %s sum <= %s" % (k, a, b, "full" if full else "missing",
                                                                   "gamma" if full else "gamma+1"),
                         val - budget, {"sup_at": str(where)})
    worst = max(Fr(a["excess"]) for a in atoms)
    n_bad = sum(1 for a in atoms if not a["ok"])
    return {"status": "PASS" if n_bad == 0 else "FAIL", "violated": n_bad, "total_atoms": len(atoms),
            "max_excess": str(worst), "scale": {"s": str(s), "d": str(d), "D": str(D), "gamma": str(GAMMA),
                                                  "V": str(V)}, "r": r, "info": info, "atoms": atoms}


def main():
    cand = json.load(open(sys.argv[1]))
    res = evaluate(cand)
    if len(sys.argv) > 2:
        json.dump(res, open(sys.argv[2], "w"), indent=1)
    print("R_core check:", res["status"], "violated %d/%d atoms, max excess %s (~%.3e)" %
          (res["violated"], res["total_atoms"], res["max_excess"], float(Fr(res["max_excess"]))))
    inf = res["info"]
    print(" F=f1+f2 =", inf["F=f1+f2"], "<= D:", inf["F<=D"], "| G_x:", inf["G_x"])
    print(" complement of G1uG2 (comp, floor):", [(round(float(Fr(a)), 4), round(float(Fr(b)), 4), n)
                                                  for a, b, n in inf["complement_components"]],
          "-> cores fitting:", inf["max_cores_fitting"])
    print(" complement of Phi1uPhi2 (C2+C5):", [(round(float(Fr(a)), 4), round(float(Fr(b)), 4), n)
                                                  for a, b, n in inf["complement_components_C2C5"]],
          "-> cores fitting:", inf["max_cores_fitting_C2C5"])
    for a in res["atoms"]:
        if not a["ok"]:
            print("  VIOLATED", a["atom"], "excess", a["excess"], "(~%.3e)" % float(Fr(a["excess"])))


if __name__ == "__main__":
    main()
