"""Audit item 8 (and NCORE_r1 as an additional control): own exact replay of
Theorem X on every known relaxation witness / near miss.

Data are read from the PRIMARY sources (not from the producer's code):
  thm:negative  archive/.../master-parallel-20260922/TOKEN_STRUCTURE.tex (centre (67/50,67/50), frame (21/29,20/29))
  PAIR-WITNESS  archive/.../reviews/master_parallel_audit_r2_20260922/REPORT.md (R2-MA4) and its reflection in x = V/2
  N1            archive/.../responses/r3_20260922/family-C/nearmiss_N1.json
  s' witness    archive/.../responses/r3_20260922/family-C/altscale_witness.json
  NCORE_r1      teams/team-a/runs/20260922-01/core-row-geometry/cands/NCORE_r1.json
For each witness: exact container/disjointness replay, fat intervals A_x, A_y
computed from the chord function (and compared with f = w - gamma(w^2-1)),
the forced missing column/row sets (pinned conditions), X_4 and Y_4 from my own
kernel, the violation lengths, and an explicit certificate point.  The
violation is re-checked for EVERY kappa on a rational breakpoint grid that is
consistent with the forced phases and admissible for Corollary K (COMPUTED;
the continuum statement is argued in AUDIT.md).

Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/adversary-struct/replay_witnesses.py
Output: replay_witnesses.json next to this file.
"""
import json, os, sys, itertools
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
sys.path.insert(0, HERE)
from kernel import (V, GAMMA, S_OFF, S_ALT, Scale, norm, inter, length, member, X3, X4, Y4, G,
                    row_r_bounds, feasible_W4, kappa_pieces, classical_full, verts, chord_len,
                    superlevel, fat_len, width, interiors_disjoint, inside_box, full_row_vertical, K_violation)

A_ARCH = os.path.join(ROOT, "archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-C")


def Fr(x):
    return F(x)


def load_witnesses():
    sc, alt = Scale(S_OFF), Scale(S_ALT)
    W = []
    W.append({"name": "thm:negative single square", "sc": sc, "r_claim": 0, "br": [sc.s] * 3,
              "squares": [((F(67, 50), F(67, 50)), (F(21, 29), F(20, 29)))]})
    z1 = (F(4556719, 3364000), F(112277907, 33640000))
    u1 = (F(21, 29), F(20, 29))
    W.append({"name": "PAIR-WITNESS (Q1 and its reflection in x=V/2)", "sc": sc, "r_claim": 3,
              "br": [sc.d, (sc.s + sc.d) / 2, sc.s],
              "squares": [(z1, u1), ((V - z1[0], z1[1]), (u1[0], -u1[1]))]})
    n1 = json.load(open(os.path.join(A_ARCH, "nearmiss_N1.json")))["config_N1"]
    W.append({"name": "family-C near miss N1", "sc": sc, "r_claim": n1["r"], "br": list(map(Fr, n1["breaks"])),
              "squares": [(tuple(map(Fr, n1["z1"])), tuple(map(Fr, n1["u1"]))),
                          (tuple(map(Fr, n1["z2"])), tuple(map(Fr, n1["u2"])))]})
    aw = json.load(open(os.path.join(A_ARCH, "altscale_witness.json")))
    assert F(aw["scale"]["s_prime"]) == S_ALT
    W.append({"name": "family-C exact R witness at s'", "sc": alt, "r_claim": aw["r"], "br": list(map(Fr, aw["breaks"])),
              "squares": [(tuple(map(Fr, aw["Q1"]["z"])), tuple(map(Fr, aw["Q1"]["u"]))),
                          (tuple(map(Fr, aw["Q2"]["z"])), tuple(map(Fr, aw["Q2"]["u"])))]})
    nc = json.load(open(os.path.join(ROOT, "teams/team-a/runs/20260922-01/core-row-geometry/cands/NCORE_r1.json")))
    assert F(nc["scale_s"]) == S_OFF
    W.append({"name": "run-01 NCORE_r1 (R_core eps near miss)", "sc": sc, "r_claim": nc["r"], "br": [sc.d] * 3,
              "squares": [(tuple(map(Fr, nc["Q1"]["z"])), tuple(map(Fr, nc["Q1"]["u"]))),
                          (tuple(map(Fr, nc["Q2"]["z"])), tuple(map(Fr, nc["Q2"]["u"])))]})
    return W


def forced_sets(sc, A, axis_bands):
    """pinned conditions: at generic phase a, if the (vertical) chord at a+ks
    exceeds gamma, then k is the missing index at a.  Returns {k: (lo,hi)}
    phase intervals where index k is forced (open)."""
    out = {}
    for k in range(4):
        Ck = sc.C(k)
        lo, hi = max(A[0], Ck[0]), min(A[1], Ck[1])
        if lo < hi:
            out[k] = (lo - k * sc.s, hi - k * sc.s)
    return out


def consistent(sc, br, forced):
    """kappa (breakpoints br) takes value k on every forced phase interval."""
    for k0, lo, hi in kappa_pieces(sc, br):
        for k, (a, b) in forced.items():
            if k != k0 and max(a, lo) < min(b, hi):
                return False
    # every forced interval must be covered by pieces of value k (up to finitely many points)
    for k, (a, b) in forced.items():
        cov = norm([(lo, hi) for k0, lo, hi in kappa_pieces(sc, br) if k0 == k])
        if length(inter(cov, [(a, b)])) != b - a:
            return False
    return True


def analyse(wt, br):
    sc = wt["sc"]
    r = wt["r"]
    X = X4(sc, br)
    Y = Y4(sc, r)
    _, _, Lb, Ub = row_r_bounds(sc, br)
    res = []
    for (z, u) in wt["squares"]:
        P = verts(z, u)
        Ax, Ay = superlevel(P, 0, GAMMA), superlevel(P, 1, GAMMA)
        vx = inter([Ax], X)
        vy = inter([Ay], Y)
        cert = None
        if vx:
            J = max(vx, key=lambda I: I[1] - I[0])
            x = (J[0] + J[1]) / 2
            ks = [k for k in range(4) if member([G(sc, k)], x)]
            cores = [i for i in (1, 2, 3) if Ub[i] < x < Lb[i] + sc.s]
            excess = chord_len(P, 0, x) - GAMMA
            # sup of chord - gamma over the closure of J: concave piecewise
            # affine, so the max is at an endpoint or a vertex coordinate in J
            cand = [J[0], J[1]] + [p[0] for p in P if J[0] < p[0] < J[1]]
            supx = max(chord_len(P, 0, t) for t in cand) - GAMMA
            cert = {"x": str(x), "x_float": float(x), "full_columns_k": ks, "row_r_cores_i": cores,
                    "chord_minus_gamma": str(excess), "chord_minus_gamma_float": float(excess),
                    "sup_chord_minus_gamma_on_closure": str(supx),
                    "contradiction": bool(ks) and bool(cores) and excess > 0}
        res.append({"z": [str(c) for c in z], "Ax": [str(c) for c in Ax], "Ay": [str(c) for c in Ay],
                    "viol_x": str(length(vx)), "viol_x_float": float(length(vx)),
                    "viol_y": str(length(vy)), "viol_y_float": float(length(vy)), "cert_x": cert})
    return {"X4": [[str(a), str(b)] for a, b in X], "Y4": [[str(a), str(b)] for a, b in Y],
            "squares": res,
            "violated": any(F(q["viol_x"]) > 0 or F(q["viol_y"]) > 0 for q in res)}


out = {"witnesses": []}
for wt in load_witnesses():
    sc = wt["sc"]
    rec = {"name": wt["name"], "s": str(sc.s)}
    # validity replay: frames, container, disjointness
    Ps = [verts(z, u) for z, u in wt["squares"]]
    rec["inside_container"] = all(inside_box(P) for P in Ps)
    if len(Ps) == 2:
        rec["pair_interiors_disjoint"] = interiors_disjoint(Ps[0], Ps[1])
    # fat intervals vs formula
    fchk = True
    for (z, u), P in zip(wt["squares"], Ps):
        Ax = superlevel(P, 0, GAMMA)
        f = fat_len(u)
        fchk &= (Ax[1] - Ax[0] == f and (Ax[0] + Ax[1]) / 2 == z[0])
        Ay = superlevel(P, 1, GAMMA)
        fchk &= (Ay[1] - Ay[0] == f and (Ay[0] + Ay[1]) / 2 == z[1])
    rec["fat_interval_formula_ok"] = fchk
    # forced columns / rows from the pinned conditions (union over squares)
    fx, fy = {}, {}
    for P in Ps:
        for k, I in forced_sets(sc, superlevel(P, 0, GAMMA), None).items():
            fx.setdefault(k, []).append(I)
        for l, I in forced_sets(sc, superlevel(P, 1, GAMMA), None).items():
            fy.setdefault(l, []).append(I)
    rec["forced_missing_columns"] = {k: [[str(a), str(b)] for a, b in v] for k, v in fx.items()}
    rec["forced_missing_rows"] = {l: [[str(a), str(b)] for a, b in v] for l, v in fy.items()}
    rows = sorted(fy)
    rec["forced_rows_list"] = rows
    assert wt["r_claim"] in rows, (wt["name"], rows)
    wt["r"] = wt["r_claim"]
    rec["r"] = wt["r"]
    # pinned-phase consistency of the declared kappa (a near miss may be inconsistent)
    decl = wt["br"]
    rec["declared_kappa_breaks"] = [str(b) for b in decl]
    rec["declared_kappa_K_admissible"] = K_violation(sc, decl) is None
    rec["declared_kappa_consistent_with_forced_phases"] = all(
        consistent(sc, decl, {k: I}) for k, v in fx.items() for I in v)
    a = analyse(wt, decl)
    rec["declared"] = a
    # every K-admissible kappa on a rational grid (no consistency filter):
    pts = set([sc.d + (sc.s - sc.d) * F(i, 24) for i in range(25)])
    for v in fx.values():
        for lo, hi in v:
            pts |= {lo, hi}
    pts = sorted(p for p in pts if sc.d <= p <= sc.s)
    n_all, n_viol, min_any, n_cons, n_cons_viol = 0, 0, None, 0, 0
    for br in itertools.combinations_with_replacement(pts, 3):
        br = list(br)
        if K_violation(sc, br) is not None:
            continue
        n_all += 1
        b = analyse(wt, br)
        n_viol += b["violated"]
        tot = max(max(F(q["viol_x"]), F(q["viol_y"])) for q in b["squares"])
        min_any = tot if min_any is None or tot < min_any else min_any
        if all(consistent(sc, br, {k: I}) for k, v in fx.items() for I in v):
            n_cons += 1
            n_cons_viol += b["violated"]
    rec["grid_all_admissible_kappa"] = {"n": n_all, "violated": n_viol, "min_max_violation_length": str(min_any),
                                        "min_float": float(min_any)}
    rec["grid_consistent_kappa"] = {"n": n_cons, "violated": n_cons_viol}
    out["witnesses"].append(rec)
    sq = a["squares"]
    print("%-45s s=%s r=%d inside=%s disjoint=%s f-ok=%s declared-kappa consistent=%s" % (
        wt["name"], sc.s, wt["r"], rec["inside_container"], rec.get("pair_interiors_disjoint"), fchk,
        rec["declared_kappa_consistent_with_forced_phases"]))
    print("     declared kappa: " + "; ".join("Q%d vx=%s (%.3e) vy=%s (%.3e)" % (
        j + 1, q["viol_x"], q["viol_x_float"], q["viol_y"], q["viol_y_float"]) for j, q in enumerate(sq)))
    for j, q in enumerate(sq):
        if q["cert_x"]:
            c = q["cert_x"]
            print("     Q%d cert x=%s (%.5f) cols=%s cores=%s chord-gamma=%s (%.3e) contradiction=%s" % (
                j + 1, c["x"], c["x_float"], c["full_columns_k"], c["row_r_cores_i"], c["chord_minus_gamma"],
                c["chord_minus_gamma_float"], c["contradiction"]))
    print("     all K-admissible grid kappas: %d, violated %d, min over kappa of max violation length %.3e; consistent kappas %d (violated %d)" % (
        n_all, n_viol, float(min_any), n_cons, n_cons_viol))
    assert a["violated"] and all(q["cert_x"] is None or q["cert_x"]["contradiction"] for q in sq)
    assert n_cons_viol == n_cons

with open(os.path.join(HERE, "replay_witnesses.json"), "w") as fh:
    json.dump(out, fh, indent=1, default=str)
print("ALL_PASS replay_witnesses")
