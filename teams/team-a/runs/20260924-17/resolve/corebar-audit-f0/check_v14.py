#!/usr/bin/env python3
"""Resolver check for corebar-audit finding V14 (D1 dependency list, D4 review bookkeeping).

Team A run 20260924-17, resolver corebar-audit-f0. Own code; nothing is imported
from the producer (research/master/coreline-ceiling-20260924/*.py) or from the
corebar-audit worker. All inputs are read with `git show` at pinned commits.
Exact arithmetic only (fractions.Fraction). Never run with python -O.

Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-17/resolve/corebar-audit-f0/check_v14.py

Parts
  A  registry facts at 10e8a54: COREBAR-CEILING dependency list, statuses of every row
     source, threshold/formula strings in the source statements, precedents.
  B  the COREBAR witness (parsed from the TeX table) satisfies every model row in its
     CLOSED strict form (own recomputation of the minima; control for part D).
  C  E1V-contact: an exact admissible 17-square packing at L = V with the SAME typing
     (ten squares at angle 0, six F, one H) in which a closed bar of a near square
     meets another closed full square.  Hence TeX item 2 read with closed sets is
     NOT a necessary condition; its open-chord (ATC) / interior form is.  All other
     rows hold on it (consistency control, not a proof of the lemmas).
  D  RESULT_REVIEWS.json: RR-20260924-033 fields versus RESULT_REVIEW.md and the
     analogous candidate record RR-20260924-019; append-only rule.
"""
import json
import re
import subprocess
import sys
from fractions import Fraction as Fr
from itertools import combinations
from pathlib import Path

GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
ROOT = Path(__file__).resolve().parents[6]
HERE = Path(__file__).resolve().parent
PIN = "10e8a54"
E1V_PIN = "49d4f23"
PKG = "research/master/coreline-ceiling-20260924/"

OUT = {}
NCHECK = [0]


def ok(cond, msg):
    NCHECK[0] += 1
    if not cond:
        raise AssertionError(msg)


def show(commit, path):
    return subprocess.run([GIT, "show", f"{commit}:{path}"], cwd=ROOT, check=True,
                          capture_output=True, text=True).stdout


# ---------------------------------------------------------------- geometry (exact)
def sq_vertices(p, u):
    (x, y), (c, s) = p, u
    a = (c / 2, s / 2)            # u/2
    b = (-s / 2, c / 2)           # Ju/2
    return [(x + e1 * a[0] + e2 * b[0], y + e1 * a[1] + e2 * b[1])
            for e1 in (1, -1) for e2 in (1, -1)]


def rect_vertices(p, hx, hy):
    x, y = p
    return [(x + e1 * hx, y + e2 * hy) for e1 in (1, -1) for e2 in (1, -1)]


def normals_of(u):
    c, s = u
    return [(c, s), (-s, c)]      # unit because c^2+s^2 = 1 exactly (asserted)


AX = [(Fr(1), Fr(0)), (Fr(0), Fr(1))]


def gap(R, S, nR, nS):
    """Largest separating-axis margin over the edge normals of both convex polygons.
    g >= 0 iff interiors disjoint; g > 0 iff the closed sets are disjoint."""
    best = None
    for n in nR + nS:
        pr = [n[0] * v[0] + n[1] * v[1] for v in R]
        ps = [n[0] * v[0] + n[1] * v[1] for v in S]
        m = max(min(ps) - max(pr), min(pr) - max(ps))
        best = m if best is None else max(best, m)
    return best


def rows(L, P, U, near, sigma, eps):
    """Minimal margins of TeX items 1-6 for centres P, frames U, near index set."""
    n = len(P)
    tilted = [i for i in range(n) if i not in near]
    full = [sq_vertices(P[i], U[i]) for i in range(n)]
    nf = [normals_of(U[i]) for i in range(n)]
    res = {}
    # item 1: containment (wall margin of every vertex)
    res["wall"] = min(min(v[0], v[1], L - v[0], L - v[1]) for vs in full for v in vs)
    # item 2: closed bars versus closed full squares
    bar = []
    for i in near:
        Vb = rect_vertices(P[i], sigma / 2, Fr(1, 2))
        Hb = rect_vertices(P[i], Fr(1, 2), sigma / 2)
        for j in range(n):
            if j == i:
                continue
            bar.append(((i, "V", j), gap(Vb, full[j], AX, nf[j])))
            bar.append(((i, "H", j), gap(Hb, full[j], AX, nf[j])))
    res["bar_count"] = len(bar)
    res["bar_min"] = min(g for _, g in bar)
    res["bar_nonpositive"] = [k for k, g in bar if g <= 0]
    # item 3: tilted pairs
    tt = [gap(full[i], full[j], nf[i], nf[j]) for i, j in combinations(tilted, 2)]
    res["tt_count"], res["tt_min"] = len(tt), min(tt)
    # item 4: S1
    s1 = []
    for i, j in combinations(sorted(near), 2):
        dx, dy = abs(P[j][0] - P[i][0]), abs(P[j][1] - P[i][1])
        s1.append(max(dx + eps * dy, dy + eps * dx) - 1)
    res["s1_count"], res["s1_min"] = len(s1), min(s1)
    # item 5: S2 with K = (1 + w c* - ||c|-|s|| eps)/2, c* = 1 - eps^2/2
    cstar = 1 - eps * eps / 2
    s2 = []
    for i in near:
        for j in tilted:
            c, s = U[j]
            w = abs(c) + abs(s)
            K = (1 + w * cstar - abs(abs(c) - abs(s)) * eps) / 2
            dx, dy = P[j][0] - P[i][0], P[j][1] - P[i][1]
            opts = (abs(c * dx + s * dy), abs(-s * dx + c * dy),
                    abs(dx) + eps * abs(dy), abs(dy) + eps * abs(dx))
            s2.append(max(opts) - K)
    res["s2_count"], res["s2_min"] = len(s2), min(s2)
    # item 6: widths and FC1-RANK
    ws = sorted((abs(U[i][0]) + abs(U[i][1]) for i in range(n)), reverse=True)
    res["w"] = ws[:3]
    res["cm9"] = ws[0] > Fr(2289, 2000)
    res["h16r3"] = ws[1] > Fr(5479, 5000)
    res["h16w105"] = ws[2] > Fr(21, 20)
    res["fc1rank_slack"] = L - (2 + sum(1 / w for w in ws[:3]))
    # full-square pairs (packing test)
    allg = {(i, j): gap(full[i], full[j], nf[i], nf[j]) for i, j in combinations(range(n), 2)}
    res["pair_min"] = min(allg.values())
    res["overlaps"] = sorted(k for k, g in allg.items() if g < 0)
    res["contacts"] = sorted(k for k, g in allg.items() if g == 0)
    return res


def main():
    # ============================================================ A: registry facts
    reg = json.loads(show(PIN, "control/claims.json"))
    C = {c["id"]: c for c in reg["claims"]}
    cb = C["COREBAR-CEILING"]
    ok(cb["status"] == "master-proof-audit-pending", "COREBAR status")
    ok(cb["dependencies"] == ["E1", "S2", "FC1-RANK"], "COREBAR dependency list as reported")
    st = cb["statement"]
    for word in ("owned-core-bar", "S1/S2", "width-rank screens", "containment", "T-T"):
        ok(word in st, f"COREBAR statement names row family {word}")
    ok("contained-pair" in cb["domain"], "COREBAR domain asserts contained-pair failure")

    # row -> (registry source, string that the source statement must contain)
    row_sources = {
        "M2 owned core bars (open-chord form)": ("ATC", ["3937/4000", "1/64", "disjoint from all other square chords"]),
        "M4 S1": ("C14-FOUND", ["S1"]),
        "M5 S2": ("S2", ["epsilon=1/64", "W=w_lo*(1-epsilon^2/2)-b*epsilon", "K=(1+W)/2"]),
        "M6a CM9": ("CM9", ["L<=11689/2500", "2289/2000"]),
        "M6b H16-R3": ("H16-R3", ["L<=11689/2500", "5479/5000"]),
        "M6c H16W105": ("H16W105", ["L<=11689/2500", "21/20"]),
        "M6d FC1-RANK": ("FC1-RANK", ["N>=17", "L>=2+1/w_(1)+1/w_(2)+1/w_(3)"]),
    }
    truth_sources = {"L < U": ("E1", ["(4.6755,4.6756)"])}
    status = {}
    for row, (cid, needles) in {**row_sources, **truth_sources}.items():
        c = C[cid]
        status[cid] = c["status"]
        for nd in needles:
            ok(nd in c["statement"], f"{cid} statement contains {nd!r}")
    ok(status["E1"] == "inherited-exact", "E1 status")
    for cid in ("ATC", "C14-FOUND", "S2", "CM9", "H16-R3", "H16W105", "FC1-RANK"):
        ok(status[cid] == "accepted-master-audited", f"{cid} accepted")
    listed = set(cb["dependencies"])
    omitted = sorted({cid for cid, _ in row_sources.values()} - listed)
    ok(omitted == ["ATC", "C14-FOUND", "CM9", "H16-R3", "H16W105"], f"omitted row sources {omitted}")
    # S1 lemma is a two-body statement without count or container hypothesis
    ml = show(PIN, "research/master/h16-c14-review-20260923/MASTER_LEMMAS.tex")
    ok("If two unit squares of unsigned tilt at most $\\eps$ have centre difference" in ml, "S1 hypothesis text")
    ok("|\\Delta y|+\\eps|\\Delta x|\\}\\ge1." in ml, "S1 inequality text")
    # ATC admitted statement: open chords, no count hypothesis
    atc = show(PIN, "research/master/watchdog-review-20260924-05/ATC_ADMISSION.md")
    ok("disjoint from every other square's open chord" in atc, "ATC open-chord wording")
    ok("No hypothesis on the total number of squares" in atc, "ATC count-free")
    ok("lines through core edges are not assumed" in atc, "ATC excludes core-edge lines")
    # precedents for listing row sources of a model/relaxation claim
    ok(C["ATC-CROSS"]["dependencies"] == ["ATC", "SHARED-ANGLE"], "ATC-CROSS precedent")
    ok(C["C14-SI20-FULL"]["dependencies"] == ["C14-FOUND", "S2"], "SI20 precedent")
    # limitation-side evidence source (D2 cross reference)
    scope = show(PIN, PKG + "check_scope.py")
    ok("from exact_rotation import" in scope, "scope checker uses exact_rotation")
    tree = subprocess.run([GIT, "ls-tree", "-r", "--name-only", PIN], cwd=ROOT, check=True,
                          capture_output=True, text=True).stdout.split()
    ok("research/master/spatial-structure-20260924/exact_rotation.py" in tree, "exact_rotation location")
    ok(C["ROTATION-ARC"]["status"] == "master-proof-audit-pending", "ROTATION-ARC pending")
    ok(any("spatial-structure-20260924" in e for e in C["ROTATION-ARC"]["evidence"]), "ROTATION-ARC evidence dir")
    L = Fr(2337, 500)
    V = Fr(11689, 2500)
    ok(L < V, "L <= V so the width theorems apply")
    ok(L < Fr(46755, 10000), "L < 4.6755 < U (E1 enclosure)")
    OUT["A_registry"] = {
        "pin": PIN,
        "corebar_dependencies": cb["dependencies"],
        "row_sources": {r: s for r, (s, _) in row_sources.items()},
        "statuses": status,
        "omitted_row_sources": omitted,
        "limitation_tool_source": "ROTATION-ARC (master-proof-audit-pending) via exact_rotation.py",
    }

    # ============================================================ B: witness rows
    tex = show(PIN, PKG + "CORELINE_CEILING.tex")
    fr = re.findall(r"\\frac\{(\d+)\}\{(\d+)\}", tex)
    F = (Fr(int(fr[0][0]), int(fr[0][1])), Fr(int(fr[1][0]), int(fr[1][1])))
    H = (Fr(int(fr[2][0]), int(fr[2][1])), Fr(int(fr[3][0]), int(fr[3][1])))
    frames = {"A": (Fr(1), Fr(0)), "F": F, "H": H}
    for u in frames.values():
        ok(u[0] ** 2 + u[1] ** 2 == 1, "frame unit")
    ok("L=2337/500" in tex and "\\sigma=3937/4000" in tex and "\\varepsilon=1/64" in tex, "TeX constants")
    ok("c_*=8191/8192" in tex, "TeX c*")
    tab = re.findall(r"^(\d+) & (\d+) & (\d+) & ([AFH]) \\\\", tex, re.M)
    ok(len(tab) == 17 and [int(t[0]) for t in tab] == list(range(17)), "17 table rows")
    P = [(Fr(int(t[1]), 10 ** 9), Fr(int(t[2]), 10 ** 9)) for t in tab]
    U = [frames[t[3]] for t in tab]
    near = [int(t[0]) for t in tab if t[3] == "A"]
    ws = json.loads(show(PIN, PKG + "WITNESS_SIMPLE.json"))
    ok(sorted(ws["near_indices"]) == near, "near set equals WITNESS_SIMPLE")
    for i, q in enumerate(ws["squares"]):
        ok((Fr(q["x"]), Fr(q["y"])) == P[i] and (Fr(q["cos"]), Fr(q["sin"])) == U[i], f"square {i} TeX = JSON")
    sigma, eps = Fr(3937, 4000), Fr(1, 64)
    ok(1 - eps * eps / 2 == Fr(8191, 8192), "c* = 1 - eps^2/2")
    rw = rows(L, P, U, near, sigma, eps)
    ok(rw["wall"] == Fr(337, 250000000), "wall min")
    ok(rw["bar_count"] == 320 and rw["bar_min"] == Fr(337, 125000000) and not rw["bar_nonpositive"], "bars strict")
    ok(rw["tt_count"] == 21 and rw["tt_min"] > 0, "T pairs strict")
    ok(rw["s1_count"] == 45 and rw["s1_min"] > 0, "S1 strict")
    ok(rw["s2_count"] == 70 and rw["s2_min"] > 0, "S2 strict")
    ok(rw["cm9"] and rw["h16r3"] and rw["h16w105"] and rw["fc1rank_slack"] > 0, "width screens")
    ok(len(rw["overlaps"]) == 10 and (0, 10) in rw["overlaps"], "ten overlaps")
    OUT["B_witness"] = {
        "wall_min": str(rw["wall"]), "bar_min_closed": str(rw["bar_min"]),
        "tt_min": str(rw["tt_min"]), "s1_min": str(rw["s1_min"]), "s2_min": str(rw["s2_min"]),
        "fc1rank_slack": str(rw["fc1rank_slack"]), "overlaps": rw["overlaps"],
        "note": "Every row holds in the CLOSED strict form; closed strict implies the open/interior forms N1-N6.",
    }

    # ============================================================ C: E1V-contact packing
    e1v = json.loads(show(E1V_PIN, "teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"))
    ok(Fr(e1v["L"]) == V and len(e1v["squares"]) == 17, "E1V at V")
    PE = [(Fr(q["x"]), Fr(q["y"])) for q in e1v["squares"]]
    UE = [(Fr(q["cos"]), Fr(q["sin"])) for q in e1v["squares"]]
    ok(UE == U, "E1V has exactly the witness frames/typing index by index")
    base = rows(V, PE, UE, near, sigma, eps)
    ok(base["pair_min"] >= 0 and base["wall"] >= 0, "E1V is admissible")
    # move square 6 straight down until it touches square 2 (same column, both angle 0)
    ok(PE[6][0] == PE[2][0], "squares 2 and 6 share x")
    PM = list(PE)
    PM[6] = (PE[2][0], PE[2][1] + 1)
    shift = PE[6][1] - PM[6][1]
    ok(shift > 0, "downward move")
    mod = rows(V, PM, UE, near, sigma, eps)
    ok(mod["wall"] >= 0 and mod["pair_min"] >= 0 and not mod["overlaps"], "E1V-contact is admissible")
    ok(mod["contacts"] == [(2, 6)], "exactly one contact, (2,6)")
    z = (PE[2][0], PE[2][1] + Fr(1, 2))
    in_V2 = abs(z[0] - PE[2][0]) <= sigma / 2 and abs(z[1] - PE[2][1]) <= Fr(1, 2)
    in_Q6 = abs(z[0] - PM[6][0]) <= Fr(1, 2) and abs(z[1] - PM[6][1]) <= Fr(1, 2)
    ok(in_V2 and in_Q6, "explicit common point of closed V_2 and closed Q_6")
    ok(mod["bar_min"] == 0, "closed item 2 fails with margin exactly 0")
    ok(sorted(mod["bar_nonpositive"]) == [(2, "V", 6), (6, "V", 2)], "only the two vertical bars touch")
    ok(mod["s1_min"] >= 0 and mod["s2_min"] >= 0, "S1/S2 hold (non-strict) on the packing")
    ok(mod["tt_min"] >= 0 and mod["cm9"] and mod["h16r3"] and mod["h16w105"] and mod["fc1rank_slack"] >= 0,
       "other rows hold on the packing")
    # sign control: one more 1/10^9 downward creates an interior overlap of (2,6)
    PX = list(PM)
    PX[6] = (PM[6][0], PM[6][1] - Fr(1, 10 ** 9))
    ctl = rows(V, PX, UE, near, sigma, eps)
    ok(ctl["overlaps"] == [(2, 6)] and ctl["pair_min"] == -Fr(1, 10 ** 9), "sign control detects overlap")
    OUT["C_e1v_contact"] = {
        "source": f"{E1V_PIN}:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json",
        "modification": f"square 6 moved down by {shift} to centre {PM[6][0]},{PM[6][1]}",
        "pair_min": str(mod["pair_min"]), "contacts": mod["contacts"], "wall_min": str(mod["wall"]),
        "closed_bar_min": str(mod["bar_min"]), "closed_bar_nonpositive": [list(k) for k in mod["bar_nonpositive"]],
        "common_point": [str(z[0]), str(z[1])],
        "s1_min": str(mod["s1_min"]), "s2_min": str(mod["s2_min"]), "tt_min": str(mod["tt_min"]),
        "unmodified_E1V_closed_bar_min": str(base["bar_min"]),
    }

    # ============================================================ D: review bookkeeping
    rr = json.loads(show(PIN, "control/RESULT_REVIEWS.json"))
    R = {r["id"]: r for r in rr["reviews"]}
    r33, r19 = R["RR-20260924-033"], R["RR-20260924-019"]
    ok(r33["validity_stage"] == "reported", "RR-033 validity reported")
    ok(r33["contribution_category"] == "method_obstruction", "RR-033 contribution")
    ok(r33["potential_category"] is None, "RR-033 potential null")
    ok("Kandidat" not in r33["user_explanation_de"], "RR-033 German card lacks conditional label")
    ok("Gegenpr" in r33["user_explanation_de"], "RR-033 German card mentions pending check")
    ok(r19["validity_stage"] == "reported" and r19["potential_category"] == "method_obstruction"
       and "Kandidat" in r19["user_explanation_de"], "RR-019 compliant precedent")
    pol = show(PIN, "control/RESULT_REVIEW.md")
    ok("list its potential category explicitly as conditional" in pol, "policy sentence")
    ok("Append a superseding review" in rr["scope_note"], "append-only rule")
    rep = show(PIN, PKG + "REPORT.md")
    ok("candidate method" in rep and "obstruction" in rep, "package REPORT itself says candidate")
    OUT["D_review"] = {
        "RR-20260924-033": {k: r33[k] for k in ("validity_stage", "contribution_category", "potential_category",
                                                 "user_explanation_de")},
        "RR-20260924-019": {k: r19[k] for k in ("validity_stage", "contribution_category", "potential_category")},
        "append_only": True,
    }
    OUT["checks"] = NCHECK[0]
    (HERE / "CHECK_RESULT.json").write_text(json.dumps(OUT, indent=1, sort_keys=True) + "\n")
    print(f"V14 RESOLVER PASS: {NCHECK[0]} exact checks; registry omits {omitted}; "
          f"E1V-contact closed-bar margin {mod['bar_min']} with pair min {mod['pair_min']}; RR-033 potential null")


if __name__ == "__main__":
    if sys.flags.optimize:
        raise SystemExit("never run with python -O")
    main()
