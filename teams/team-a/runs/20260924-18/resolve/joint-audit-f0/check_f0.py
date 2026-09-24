"""Resolver joint-audit-f0: exact checks for finding 'Registry, review and provenance
bookkeeping' (R1-R4) of the joint-audit of research/master/joint-model-20260924/.

Team A run 20260924-18.  Own code: every input is read with `git show`; nothing is
imported from the producer package, from joint-audit's checker, or from the run-17
resolver.  Exact Fraction arithmetic throughout; no floats.

Parts
  0  integrity of the package files used (MANIFEST sha256 at 7acccd2)
  A  R1: registry dependency list vs row sources; Lemma D (orientation-distance (7))
         identity g = max|n.d| - b, witness and E1V controls, sharpness, closed-bar
         refinement (E1V-contact)
  B  R2: RR-20260924-036 fields vs RESULT_REVIEW.md policy and precedent
  C  R3: WALL-ADAPTIVE-CORE registry wording: exact counterexample to the set-distance
         reading; exact controls for the centre-distance reading
  D  R4: simplification provenance; standalone reproduction byte-identical

Replay (from the worktree root, one process, about 1 s):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-18/resolve/joint-audit-f0/check_f0.py
Never run with python -O (refused).
"""
from fractions import Fraction as Fr
from itertools import combinations
from pathlib import Path
import hashlib
import json
import subprocess
import sys

if not __debug__:
    raise SystemExit("refusing to run under python -O")

GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
PIN = "7acccd2"
PKG = "research/master/joint-model-20260924/"
E1V_PIN = "49d4f23"
E1V_PATH = "teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"
HERE = Path(__file__).resolve().parent
V = Fr(11689, 2500)
L_W = Fr(2337, 500)
SIGMA = Fr(3937, 4000)
EPS = Fr(1, 64)

N_CHECKS = 0
OUT = {}


def ok(cond, msg):
    global N_CHECKS
    if not cond:
        raise SystemExit(f"CHECK FAILED: {msg}")
    N_CHECKS += 1


def show_bytes(commit, path):
    return subprocess.run([GIT, "show", f"{commit}:{path}"], check=True,
                          capture_output=True).stdout


def show(commit, path):
    return show_bytes(commit, path).decode("utf-8")


# ---------------------------------------------------------------- geometry
def J(v):
    return (-v[1], v[0])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def rect(p, u, hu, hv):
    """Vertices of p + {s u + t Ju : |s|<=hu, |t|<=hv} (u exact unit)."""
    Ju = J(u)
    return [(p[0] + s * hu * u[0] + t * hv * Ju[0], p[1] + s * hu * u[1] + t * hv * Ju[1])
            for s, t in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


def gap(R, S, normals):
    """Separating-axis margin: max over normals of the projection-interval gap.
    For convex polygons whose edge normals are among `normals`:
    gap >= 0 iff interiors disjoint; gap > 0 iff closed sets disjoint."""
    best = None
    for n in normals:
        pr = [dot(n, v) for v in R]
        ps = [dot(n, v) for v in S]
        m = max(min(ps) - max(pr), min(pr) - max(ps))
        best = m if best is None else max(best, m)
    return best


def is_unit(u):
    return u[0] * u[0] + u[1] * u[1] == 1


def b_thr(ui, uj):
    return (1 + abs(dot(ui, uj)) + abs(dot(J(ui), uj))) / 2


def load_poses(d):
    P = [(Fr(q["x"]), Fr(q["y"])) for q in d["squares"]]
    U = [(Fr(q["cos"]), Fr(q["sin"])) for q in d["squares"]]
    return P, U


def pair_data(P, U):
    """For all pairs: vertex SAT gap, the support identity gap, and (7) margin."""
    res = []
    for i, j in combinations(range(len(P)), 2):
        Qi, Qj = rect(P[i], U[i], Fr(1, 2), Fr(1, 2)), rect(P[j], U[j], Fr(1, 2), Fr(1, 2))
        normals = [U[i], J(U[i]), U[j], J(U[j])]
        g = gap(Qi, Qj, normals)
        d = sub(P[j], P[i])
        b = b_thr(U[i], U[j])
        g_id = max(abs(dot(n, d)) for n in normals) - b
        r2 = d[0] ** 2 + d[1] ** 2
        res.append((i, j, g, g_id, r2 - b * b, r2, b))
    return res


def pyth_frames(limit):
    """Deterministic exact unit frames from Pythagorean triples, all sign/swap variants."""
    fr = [(Fr(1), Fr(0))]
    for m in range(2, limit):
        for n in range(1, m):
            a, b, c = m * m - n * n, 2 * m * n, m * m + n * n
            for (x, y) in ((a, b), (b, a)):
                for sx in (1, -1):
                    for sy in (1, -1):
                        fr.append((Fr(sx * x, c), Fr(sy * y, c)))
    return fr


# ---------------------------------------------------------------- part 0
def part0():
    man = json.loads(show(PIN, PKG + "MANIFEST.json"))
    want = {f["path"]: f["sha256"] for f in man["files"]}
    used = ["WITNESS.json", "WITNESS_SIMPLE.json", "JOINT_CEILING.tex", "ADAPTIVE_CORE.tex",
            "PROVENANCE.json", "REPORT.md"]
    for f in used:
        h = hashlib.sha256(show_bytes(PIN, PKG + f)).hexdigest()
        ok(want.get(PKG + f) == h, f"manifest sha256 {f}")
    files = subprocess.run([GIT, "ls-tree", "-r", "--name-only", PIN, PKG], check=True,
                           capture_output=True, text=True).stdout.split()
    OUT["0_package_files"] = [f[len(PKG):] for f in files]
    OUT["0_integrity"] = f"{len(used)} used package files match MANIFEST sha256 at {PIN}"
    return files


# ---------------------------------------------------------------- part A (R1)
def partA():
    reg = json.loads(show(PIN, "control/claims.json"))
    ids = {c["id"]: c for c in reg["claims"]}
    cc = ids["COREBAR-CEILING"]
    ok(cc["status"] == "master-proof-audit-pending", "COREBAR-CEILING status")
    ok(cc["dependencies"] == ["E1", "S2", "FC1-RANK"], "COREBAR-CEILING deps as reported")
    sources = {
        "ATC": ["3937/4000", "1/64"],          # M2 owned core bars
        "C14-FOUND": ["S1"],                   # M4 (S1 lemma in MASTER_LEMMAS.tex)
        "S2": ["1/64", "K=(1+W)/2"],           # M5
        "CM9": ["2289/2000"],                  # M6 w(1)
        "H16-R3": ["5479/5000"],               # M6 w(2)
        "H16W105": ["21/20"],                  # M6 w(3)
        "FC1-RANK": ["N>=17", "1/w_(3)"],      # M6 rank
    }
    status = {}
    for k, consts in sources.items():
        c = ids[k]
        status[k] = c["status"]
        ok(c["status"] == "accepted-master-audited", f"{k} accepted")
        for s in consts:
            ok(s in c["statement"], f"{k} statement contains {s}")
    for k in ("CM9", "H16-R3", "H16W105"):
        ok("11689/2500" in ids[k]["statement"], f"{k} scoped to L<=V")
    ok(ids["E1"]["status"] == "inherited-exact", "E1 inherited-exact")
    ok("(4.6755,4.6756)" in ids["E1"]["statement"], "E1 root enclosure in registry")
    ok(L_W < Fr(46755, 10000) and Fr(461300, 99853) < L_W and L_W < V, "EXT461 < 2337/500 < 4.6755, < V")
    ok(ids["ORIENTATION-PATH"]["status"] == "master-proof-audit-pending", "ORIENTATION-PATH pending")
    missing = sorted(set(sources) - set(cc["dependencies"]))
    ok(missing == ["ATC", "C14-FOUND", "CM9", "H16-R3", "H16W105"], "omitted row sources")
    status["E1"] = ids["E1"]["status"]
    status["ORIENTATION-PATH"] = ids["ORIENTATION-PATH"]["status"]
    # S1 lemma is a two-body statement (no count/container hypothesis)
    ml = show(PIN, "research/master/h16-c14-review-20260923/MASTER_LEMMAS.tex")
    k0 = ml.index("\\begin{lemma}[Near-axis separation]")
    lem = ml[k0:ml.index("\\end{lemma}", k0)]
    ok("If two unit squares of unsigned tilt at most $\\eps$" in lem and "\\tag{S1}" in lem,
       "S1 lemma two-body")
    ok("V" not in lem.replace("\\eps", "") and "fourteen" not in lem, "S1 lemma has no count/L hypothesis")
    # the TeX names no registry id as the source of (7) (or of any row)
    tex = show(PIN, PKG + "JOINT_CEILING.tex")
    named = [k for k in ids if len(k) > 2 and k in tex]
    OUT["A_tex_names_registry_ids"] = named
    ok("orientation propagation" in tex, "TeX links (7) to orientation propagation only in prose")
    for s in ("3937/4000", "1/64", "2289/2000", "5479/5000", "21/20", "8191/8192"):
        ok(s in tex, f"TeX uses {s}")

    # Lemma D identity on the witness and E1V: vertex-SAT gap == max|n.d| - b
    W = json.loads(show(PIN, PKG + "WITNESS_SIMPLE.json"))
    PW, UW = load_poses(W)
    ok(all(is_unit(u) for u in UW), "witness frames exact unit")
    pdW = pair_data(PW, UW)
    ok(len(pdW) == 136, "136 pairs")
    ok(all(g == gid for (_, _, g, gid, _, _, _) in pdW), "witness: vertex SAT == support identity")
    m7 = min(x[4] for x in pdW)
    ok(m7 == Fr(84250113569, 15625000000000000), "witness min (7) squared margin == TeX")
    arg = [(x[0], x[1]) for x in pdW if x[4] == m7]
    overl = sorted((x[0], x[1]) for x in pdW if x[2] < 0)
    ok(len(overl) == 10 and (0, 10) in overl, "witness has the 10 overlaps")
    # (7) holds even at overlapping pairs: (7) is necessary, not sufficient
    ok(all(x[4] > 0 for x in pdW), "witness satisfies all 136 (7)")

    E = json.loads(show(E1V_PIN, E1V_PATH))
    ok(Fr(E["L"]) == V, "E1V at V")
    PE, UE = load_poses(E)
    ok(all(is_unit(u) for u in UE), "E1V frames exact unit")
    for p, u in zip(PE, UE):
        for v in rect(p, u, Fr(1, 2), Fr(1, 2)):
            ok(0 <= v[0] <= V and 0 <= v[1] <= V, "E1V containment")
    pdE = pair_data(PE, UE)
    ok(all(g == gid for (_, _, g, gid, _, _, _) in pdE), "E1V: vertex SAT == support identity")
    ok(all(x[2] >= 0 for x in pdE), "E1V admissible (all gaps >= 0)")
    ok(all(x[4] >= 0 for x in pdE), "E1V satisfies all 136 (7)")
    e1v_min7 = min(x[4] for x in pdE)
    # frames of the witness equal E1V frames index by index (same typing)
    ok(UW == UE, "witness frames == E1V frames")

    # Lemma D algebra on a deterministic family of exact frames:
    # for every edge normal n of either square, h_i(n)+h_j(n) == b(u_i,u_j)
    frames = pyth_frames(7)
    cnt = 0
    for ui in frames[:40]:
        for uj in frames:
            b = b_thr(ui, uj)
            for n in (ui, J(ui), uj, J(uj)):
                for sgn in (1, -1):
                    nn = (sgn * n[0], sgn * n[1])
                    h = (abs(dot(nn, ui)) + abs(dot(nn, J(ui))) + abs(dot(nn, uj)) + abs(dot(nn, J(uj)))) / 2
                    ok(h == b, "support sum == b")
                    cnt += 1
            ok(b_thr(ui, uj) == b_thr(uj, ui), "b symmetric")
    # sharpness at a nonzero relative angle: axis square at 0, frame (3/5,4/5) at (6/5,0)
    ua, ut = (Fr(1), Fr(0)), (Fr(3, 5), Fr(4, 5))
    p0, p1 = (Fr(0), Fr(0)), (Fr(6, 5), Fr(0))
    A0, A1 = rect(p0, ua, Fr(1, 2), Fr(1, 2)), rect(p1, ut, Fr(1, 2), Fr(1, 2))
    nrm = [ua, J(ua), ut, J(ut)]
    ok(gap(A0, A1, nrm) == 0, "sharpness: contact (gap 0)")
    ok(b_thr(ua, ut) == Fr(6, 5), "sharpness: r == b == 6/5")
    p1m = (Fr(6, 5) - Fr(1, 10 ** 9), Fr(0))
    ok(gap(A0, rect(p1m, ut, Fr(1, 2), Fr(1, 2)), nrm) == -Fr(1, 10 ** 9), "sharpness: shift -> overlap")

    # closed-bar refinement (carried from run-17 resolver, recomputed here):
    # E1V with square 6 moved down by its vertical gap to square 2 is admissible,
    # and the CLOSED bar V_2 meets the closed Q_6.
    ok(UE[2] == (1, 0) and UE[6] == (1, 0), "E1V squares 2,6 axis")
    g26 = gap(rect(PE[2], UE[2], Fr(1, 2), Fr(1, 2)), rect(PE[6], UE[6], Fr(1, 2), Fr(1, 2)),
              [(Fr(1), Fr(0)), (Fr(0), Fr(1))])
    ok(g26 == Fr(299, 20000000), "E1V g(2,6) == 299/20000000")
    PC = list(PE)
    PC[6] = (PE[6][0], PE[6][1] - g26)
    for p, u in zip(PC, UE):
        for v in rect(p, u, Fr(1, 2), Fr(1, 2)):
            ok(0 <= v[0] <= V and 0 <= v[1] <= V, "E1V-contact containment")
    pdC = pair_data(PC, UE)
    ok(all(x[2] >= 0 for x in pdC), "E1V-contact admissible")
    contacts = [(x[0], x[1]) for x in pdC if x[2] == 0]
    ok(contacts == [(2, 6)], "E1V-contact: only contact (2,6)")
    bar2 = rect(PC[2], (Fr(1), Fr(0)), SIGMA / 2, Fr(1, 2))  # closed V_2
    Q6 = rect(PC[6], UE[6], Fr(1, 2), Fr(1, 2))
    ok(gap(bar2, Q6, [(Fr(1), Fr(0)), (Fr(0), Fr(1))]) == 0, "closed bar V_2 touches Q_6")
    ok(all(x[4] >= 0 for x in pdC), "E1V-contact satisfies (7)")

    OUT["A_R1"] = {
        "registry_dependencies": cc["dependencies"],
        "row_source_status": status,
        "omitted_row_sources": missing,
        "witness_min_7_squared_margin": str(m7), "witness_min_7_pair": arg,
        "witness_overlaps": overl,
        "E1V_min_7_squared_margin": str(e1v_min7),
        "lemmaD_support_identity_checks": cnt,
        "sharpness": "axis square at 0 and frame (3/5,4/5) at (6/5,0): gap 0, r=b=6/5; shift 1e-9 -> gap -1e-9",
        "E1V_contact": {"shift_square6_down": str(g26), "only_contact": contacts,
                         "closed_bar_V2_vs_Q6_gap": "0"},
    }


# ---------------------------------------------------------------- part B (R2)
def partB():
    rr = json.loads(show(PIN, "control/RESULT_REVIEWS.json"))
    recs = {r["id"]: r for r in rr["reviews"]}
    r36 = recs["RR-20260924-036"]
    ok(r36["validity_stage"] == "reported", "RR-036 reported")
    ok(r36["contribution_category"] == "method_obstruction", "RR-036 category method_obstruction")
    ok(r36.get("potential_category") is None, "RR-036 potential null")
    ok(r36.get("secondary_categories") == ["proof_ingredient"], "RR-036 secondary proof_ingredient")
    ok("Kandidat" not in r36["user_explanation_de"], "RR-036 card not conditional")
    pol = show(PIN, "control/RESULT_REVIEW.md")
    ok("For an unaccepted result, list its potential category explicitly as conditional" in pol,
       "policy sentence present")
    ok("Unaccepted candidates" in show(PIN, "AGENTS.md") and "conditional labels" in show(PIN, "AGENTS.md"),
       "AGENTS.md conditional-label rule")
    ok("Append a superseding review" in rr["scope_note"], "append-only scope note")
    r19 = recs["RR-20260924-019"]
    ok(r19["validity_stage"] == "reported" and r19["potential_category"] == "method_obstruction"
       and r19["user_explanation_de"].startswith("Kandidat"), "RR-019 compliant precedent")
    follow = [r["id"] for r in rr["reviews"]
              if r.get("supersedes") in ("RR-20260924-033", "RR-20260924-036")
              or r.get("follows_review") in ("RR-20260924-033", "RR-20260924-036")]
    ok(follow == [], "no superseding record for RR-033/036 at pin")
    r33 = recs["RR-20260924-033"]
    ok(r33["potential_category"] is None and r33["validity_stage"] == "reported", "RR-033 same pattern (open)")
    last = sorted(recs)[-1]
    OUT["B_R2"] = {"RR-036": {k: r36.get(k) for k in ("validity_stage", "contribution_category",
                                                      "secondary_categories", "potential_category")},
                   "RR-036_card": r36["user_explanation_de"],
                   "precedent": "RR-20260924-019 (reported, potential method_obstruction, card 'Kandidat ...')",
                   "superseding_records_at_pin": follow, "last_record_id": last}


# ---------------------------------------------------------------- part C (R3)
def partC():
    reg = json.loads(show(PIN, "control/claims.json"))
    w = {c["id"]: c for c in reg["claims"]}["WALL-ADAPTIVE-CORE"]
    st = w["statement"]
    ok(st.startswith("A contained unit square at distance at most H from a wall contains an axis square of side 1/(2H)."),
       "registry wording as reported")
    tex = show(PIN, PKG + "ADAPTIVE_CORE.tex")
    ok("H=L-a_y+\\rho\\ge1/2" in tex and "centre $a'$ within $\\rho$ of $a$" in tex,
       "TeX uses the centre-distance hypothesis")
    ok("Its concentric axis-parallel square of side $1/w$" in tex, "TeX: concentric square")
    # Exact counterexample to the SET-distance reading.
    L = L_W
    u = (Fr(3, 5), Fr(4, 5))
    wdt = abs(u[0]) + abs(u[1])
    ok(wdt == Fr(7, 5), "width 7/5")
    c = (Fr(1), L - wdt / 2)
    S = rect(c, u, Fr(1, 2), Fr(1, 2))
    ok(all(0 <= v[0] <= L and 0 <= v[1] <= L for v in S), "counterexample square contained")
    ok(max(v[1] for v in S) == L, "touches top wall: set distance 0")
    H = Fr(1, 2)
    side_claim = 1 / (2 * H)
    # any axis square of side s inside S has width s*w <= 1 along normal u (S has width 1 along u)
    ok(side_claim * wdt > 1, "side 1/(2H)=1 cannot fit: 1*7/5 > 1")
    # the concentric square of side 1/w fits (support equality) and slightly larger does not
    nS = [u, J(u)]
    def inside(p, s):
        A = rect(p, (Fr(1), Fr(0)), s / 2, s / 2)
        return all(abs(dot(n, sub(v, c))) <= Fr(1, 2) for v in A for n in nS)
    ok(inside(c, 1 / wdt), "concentric side 5/7 fits")
    ok(not inside(c, 1 / wdt + Fr(1, 10 ** 6)), "side 5/7+1e-6 does not fit")
    # the same square under the CENTRE reading: centre distance 7/10 to the top wall,
    # so only H >= 7/10 is admissible and 1/(2H) <= 5/7: consistent.
    ok(L - c[1] == Fr(7, 10), "centre distance 7/10")
    # Exact controls of the corrected statement (control only, not proof):
    ctl = 0
    for uu in pyth_frames(8):
        ww = abs(uu[0]) + abs(uu[1])
        for d in (ww / 2, ww / 2 + Fr(1, 7), Fr(3, 2)):
            for Hc in (d, d + Fr(1, 3)):
                cc = (Fr(2), L - d)
                Sc = rect(cc, uu, Fr(1, 2), Fr(1, 2))
                if not all(0 <= v[0] <= L and 0 <= v[1] <= L for v in Sc):
                    continue
                s = 1 / (2 * Hc)
                A = rect(cc, (Fr(1), Fr(0)), s / 2, s / 2)
                ok(all(abs(dot(n, sub(v, cc))) <= Fr(1, 2) for v in A for n in (uu, J(uu))),
                   "corrected statement control")
                ok(Hc >= Fr(1, 2), "H >= 1/2 automatically")
                ctl += 1
    OUT["C_R3"] = {"registry_statement": st,
                   "counterexample_set_distance_reading": {
                       "L": "2337/500", "frame": "(3/5,4/5)", "centre": "(1, 2337/500-7/10)",
                       "set_distance_to_top_wall": "0", "H": "1/2", "claimed_side": "1",
                       "max_axis_square_side": "5/7"},
                   "corrected_statement_controls": ctl}


# ---------------------------------------------------------------- part D (R4)
def partD(files):
    names = [f.rsplit("/", 1)[-1] for f in files]
    ok(not any("simplif" in n.lower() for n in names), "joint package ships no simplify script")
    prov = json.loads(show(PIN, PKG + "PROVENANCE.json"))
    ok("simplif" not in json.dumps(prov).lower(), "PROVENANCE silent on simplification")
    core = show(PIN, "research/master/coreline-ceiling-20260924/simplify.py")
    core_sha = hashlib.sha256(core.encode()).hexdigest()
    ok("from check import replay" in core and "here/'WITNESS.json'" in core,
       "coreline simplify.py is bound to its own directory/check")
    jc = show(PIN, PKG + "check.py")
    ok("def replay" not in jc, "joint check.py has no replay(): coreline simplify.py not runnable in place")
    # own reproduction (simplify_joint.py; imported here, it is our own file)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(HERE))
    import simplify_joint as sj
    raw = json.loads(show(PIN, PKG + "WITNESS.json"))
    out, factor, max_err = sj.simplify(raw)
    text = json.dumps(out, indent=2) + "\n"
    shipped = show_bytes(PIN, PKG + "WITNESS_SIMPLE.json")
    ok(text.encode() == shipped, "reproduction byte-identical to WITNESS_SIMPLE.json")
    ok(max_err <= Fr(1, 2 * 10 ** 9), "rounding error bound")
    # TeX table == WITNESS_SIMPLE (integers / 10^9)
    tex = show(PIN, PKG + "JOINT_CEILING.tex")
    body = tex[tex.index("Index & $10^9x_i$"):tex.index("\\end{tabular}")]
    rows = [r.strip() for r in body.split("\\\\")[1:] if "&" in r]
    rows = [r.replace("\\hline", "").strip() for r in rows]
    ok(len(rows) == 17, "17 TeX rows")
    for r in rows:
        i, x, y, fr_ = [t.strip() for t in r.split("&")]
        q = out["squares"][int(i)]
        ok(Fr(int(x), 10 ** 9) == Fr(q["x"]) and Fr(int(y), 10 ** 9) == Fr(q["y"]), "TeX table row")
    OUT["D_R4"] = {"package_has_simplify_script": False,
                   "coreline_simplify_sha256": core_sha,
                   "reproduction_sha256": hashlib.sha256(text.encode()).hexdigest(),
                   "shipped_sha256": hashlib.sha256(shipped).hexdigest(),
                   "max_rounding_error": str(max_err),
                   "tex_table_equals_simplified": True}


def main():
    files = part0()
    partA()
    partB()
    partC()
    partD(files)
    OUT["n_checks"] = N_CHECKS
    (HERE / "CHECK_RESULT.json").write_text(json.dumps(OUT, indent=1, sort_keys=True) + "\n")
    print(f"F0 RESOLVER PASS: {N_CHECKS} exact checks; registry omits {OUT['A_R1']['omitted_row_sources']}; "
          f"Lemma D identity g=max|n.d|-b on witness+E1V; RR-036 potential null; "
          f"R3 set-distance reading refuted (side 1 vs 5/7); WITNESS_SIMPLE reproduced byte-identically")


if __name__ == "__main__":
    main()
