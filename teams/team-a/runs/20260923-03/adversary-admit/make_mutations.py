#!/usr/bin/env python3
"""make_mutations.py -- adversary-admit, item 4: the auditor's own mutation corpus.

Writes mut/files/*.json and mut/files/EXPECTED_BF.json.  Every expected verdict is computed by
the auditor's brute-force reference bf_indep.py (vertex containment + candidate-hull area test,
Descartes comparator); nothing is imported from admit_indep.py.  Then runs the verbatim object
copy object_copy/admit_indep.py as a SUBPROCESS on every file, with and without
--require-improvement, and compares exit codes (and, when it lists all of them, the exact
violation set) with the brute force.
Inputs: object_copy/control_packing_at_V.json (git show 00050cf:, sha256 80517f41...),
        ../../../../../archive/legacy_workspace/candidate_data.json (Team A E1 60-digit data).
Replay (from this directory):  /opt/homebrew/bin/python3 make_mutations.py
"""
import json
import math
import os
import subprocess
from fractions import Fraction as F

import bf_indep as BF

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
OUT = os.path.join(HERE, "mut", "files")
OBJ = os.path.join(HERE, "object_copy", "admit_indep.py")
PY = "/opt/homebrew/bin/python3"
EPS = F(1, 10 ** 30)
REF = BF.RefBF()
os.makedirs(OUT, exist_ok=True)
CASES = []


def fmt(q):
    return {"x": str(q[0]), "y": str(q[1]), "cos": str(q[2]), "sin": str(q[3])}


def add(name, L, sq, note, must_contain=None, raw=None, expect_invalid=False):
    path = os.path.join(OUT, name + ".json")
    if raw is None:
        raw = json.dumps({"L": str(L), "squares": [fmt(q) for q in sq]}, indent=0).encode()
    with open(path, "wb") as fh:
        fh.write(raw)
    if expect_invalid:
        exp = {"plain": 2, "req": 2, "feasible": None, "vsU": None, "walls": [], "pairs": []}
    else:
        w, p = BF.geometry(L, sq)
        feas = not w and not p
        cmpU = REF.compare(L)
        exp = {"plain": 0 if feas else 1, "req": 0 if (feas and cmpU == "less") else 1,
               "feasible": feas, "vsU": cmpU, "walls": sorted(w), "pairs": sorted(p)}
        if must_contain is not None:
            ok = all((tuple(m) in w) or (tuple(m) in p) for m in must_contain)
            exp["must_contain_ok"] = ok
    CASES.append((name, note, exp))


# ------------------------------------------------------------- builders --
def grid5():
    return [(F(2 * (k % 5) + 1, 2), F(2 * (k // 5) + 1, 2), F(1), F(0)) for k in range(17)]


def checker17():
    cells = [(i, j) for j in range(6) for i in range(6) if (i + j) % 2 == 0][:17]
    return [(F(2 * i + 1, 2), F(2 * j + 1, 2), F(1), F(0)) for i, j in cells]


def contact_t(qa, rb, w):
    """First separation time of B = A + t*w (auditor's SAT-profile derivation)."""
    c1, s1 = qa[2], qa[3]
    c2, s2 = rb
    best = None
    for n in ((c1, s1), (-s1, c1), (c2, s2), (-s2, c2)):
        wn = abs(w[0] * n[0] + w[1] * n[1])
        if wn == 0:
            continue
        h = (abs(c1 * n[0] + s1 * n[1]) + abs(-s1 * n[0] + c1 * n[1]) +
             abs(c2 * n[0] + s2 * n[1]) + abs(-s2 * n[0] + c2 * n[1])) / 2
        best = h / wn if best is None or h / wn < best else best
    return best


PYTH = [(F(3, 5), F(4, 5)), (F(5, 13), F(12, 13)), (F(8, 17), F(15, 17)), (F(20, 29), F(21, 29)),
        (F(-4, 5), F(3, 5)), (F(12, 13), F(-5, 13)), (F(-15, 17), F(-8, 17)), (F(1), F(0))]


def pyth_chain(L=F(40)):
    """17 squares, rational Pythagorean angles, each placed at exact first contact with the
    previous one along w=(1,0) (row of 6), then new rows; exact vertex-edge/edge-edge contacts."""
    sq = []
    for k in range(17):
        ang = PYTH[k % len(PYTH)]
        if k % 6 == 0:
            w0 = (ang[0] + ang[1]) / 2 if False else (abs(ang[0]) + abs(ang[1])) / 2
            sq.append((w0, F(2) + F(3) * (k // 6) + w0, ang[0], ang[1]))    # touches left wall exactly
        else:
            A = sq[-1]
            t = contact_t(A, ang, (F(1), F(0)))
            sq.append((A[0] + t, A[1], ang[0], ang[1]))
    return L, sq


def e1_rational(delta_exp=30, digits=40):
    """Auditor's own exact rationalisation of Team A's archived E1 decimals:
    quarter-turn representative with c >= |s|, t = s/(1+c) rounded to 10^-digits,
    centres and L scaled by (1+10^-delta_exp) about the origin, rounded to 10^-digits (L up)."""
    cd = json.load(open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")))
    lam = 1 + F(1, 10 ** delta_exp)
    D = 10 ** digits
    sq = []
    for r in cd["squares"]:
        x, y, c, s = F(r["x"]), F(r["y"]), F(r["cos"]), F(r["sin"])
        for _ in range(4):
            if c >= abs(s):
                break
            c, s = -s, c
        t = s / (1 + c)
        tr = F(round(t * D), D)
        cc, ss = (1 - tr * tr) / (1 + tr * tr), 2 * tr / (1 + tr * tr)
        sq.append((F(round(x * lam * D), D), F(round(y * lam * D), D), cc, ss))
    Ld = F(cd["L"]) * lam
    L = F(math.ceil(Ld * D), D)
    return L, sq


def u_bisect(steps=160):
    a, b = REF.lo, REF.hi
    for _ in range(steps):
        m = (a + b) / 2
        if REF.compare(m) == "less":
            a = m
        else:
            b = m
    return a, b


def main():
    g = grid5()
    add("M01_grid5_exact", F(5), g, "5x5 grid, exact edge/vertex/wall contacts")
    g2 = list(g); x, y, c, s = g2[7]; g2[7] = (x - EPS, y, c, s)
    add("M02_grid5_overlap_1e-30", F(5), g2, "square 7 pushed 1e-30 into square 6", [(6, 7)])
    ch = checker17()
    add("M03_checker_vertex_only", F(6), ch, "checkerboard: all contacts vertex-vertex only")
    ch2 = list(ch); x, y, c, s = ch2[4]
    idx = ch.index((x, y, c, s))
    ch2[idx] = (x - EPS, y - EPS, c, s)
    add("M04_checker_vertex_overlap_1e-30", F(6), ch2, "a checker square pushed diagonally 1e-30 into its vertex neighbour")
    ch3 = list(ch); ch3[idx] = (x - EPS, y, c, s)
    add("M05_checker_1d_shift_1e-30", F(6), ch3, "pushed 1e-30 along x only: segment overlap, no area (feasible)")
    L, pc = pyth_chain()
    add("M06_pythagorean_chain_contacts", L, pc, "17 Pythagorean-angle squares, each at exact first contact")
    pc2 = list(pc); x, y, c, s = pc2[3]; pc2[3] = (x - EPS, y, c, s)
    add("M07_pythagorean_chain_overlap_1e-30", L, pc2, "one chain square pushed 1e-30 back", [(2, 3)])
    pc3 = list(pc); x, y, c, s = pc3[0]; pc3[0] = (x - EPS, y, c, s)
    add("M08_rotated_vertex_through_wall_1e-30", L, pc3, "rotated square with vertex exactly on x=0, pushed 1e-30 out",
        [(0, "left")])
    # rotated square exactly on the top wall and the right wall of a small box
    rot = (F(8, 17), F(15, 17))
    w0 = (rot[0] + rot[1]) / 2
    sq = [(F(9, 1) - w0, F(9, 1) - w0) + rot] + [(F(2 * (k % 4) + 1, 2), F(2 * (k // 4) + 1, 2), F(0), F(1)) for k in range(16)]
    add("M09_rotated_corner_walls_exact", F(9), sq, "rotated (8/17,15/17) square touching right and top walls exactly")
    V_L, V = BF.load(os.path.join(HERE, "object_copy", "control_packing_at_V.json"))
    add("M10_control_L_exactly_V", V_L, V, "master control at L = V = 11689/2500 (bracket end)")
    V2 = [(x, y, -s, c) for (x, y, c, s) in V]
    add("M11_control_quarter_turn_all", V_L, V2, "every (c,s) -> (-s,c): same squares")
    V3 = [(V_L - x, y, -c, s) for (x, y, c, s) in V]
    add("M12_control_mirror_x", V_L, V3, "mirror x -> L-x with (c,s)->(-c,s)")
    V4 = list(V); V4[5] = V[9]
    add("M13_control_duplicate_square", V_L, V4, "square 9 duplicated into slot 5", [(5, 9)])
    # the tightest non-(3,13) pair of the control (largest first-contact time t* <= 1 along the
    # centre line) moved to exact first contact, then 1e-30 further
    best = None
    for i in range(17):
        for j in range(i + 1, 17):
            A, B = V[i], V[j]
            w = (B[0] - A[0], B[1] - A[1])
            t = contact_t(A, (B[2], B[3]), w)
            if (i, j) != (3, 13) and t < 1 and (best is None or t > best[0]):
                best = (t, i, j)
    t, i, j = best
    A, B = V[i], V[j]
    w = (B[0] - A[0], B[1] - A[1])
    Vc = list(V); Vc[j] = (A[0] + t * w[0], A[1] + t * w[1], B[2], B[3])
    add("M14_control_pair%d_%d_exact_contact" % (i, j), V_L, Vc, "pair moved to exact first contact (t*=%s)" % str(float(t))[:12])
    Vo = list(V); Vo[j] = (A[0] + (t - EPS) * w[0], A[1] + (t - EPS) * w[1], B[2], B[3])
    add("M15_control_pair%d_%d_overlap_1e-30" % (i, j), V_L, Vo, "same pair 1e-30 past contact", [(i, j)])
    # E1 rationalised by the auditor: exact packing just above U; same squares just below U
    L1, E = e1_rational()
    add("M16_E1_auditor_rational_just_above_U", L1, E, "auditor's E1 rationalisation, L = U + ~5e-30")
    a, b = u_bisect()
    add("M17_E1_squares_L_just_below_U", a, E, "same squares, L = rational in (U-2^-160*1e-4, U)")
    add("M18_E1_squares_L_lo_bracket", REF.lo, E, "same squares, L = 9351/2000")
    add("M19_control_squares_L_just_below_U", a, V, "control squares at L just below U")
    add("M20_control_squares_L_just_above_U", b, V, "control squares at L just above U (b-U < 2^-160*1e-4)")
    # counts
    add("M21_16_squares", F(5), g[:16], "16 squares", raw=json.dumps({"L": "5", "squares": [fmt(q) for q in g[:16]]}).encode(),
        expect_invalid=True)
    g18 = g + [(F(7, 2), F(7, 2), F(1), F(0))]
    add("M22_18_squares", F(5), g18, "18 squares (18th fits in an empty cell)",
        raw=json.dumps({"L": "5", "squares": [fmt(q) for q in g18]}).encode(), expect_invalid=True)
    with open(os.path.join(OUT, "EXPECTED_BF.json"), "w") as fh:
        json.dump({n: dict(e, note=note) for n, note, e in CASES}, fh, indent=1, sort_keys=True,
                  default=lambda o: list(o))
    # ---- run the object ----
    bad = 0
    for name, note, exp in CASES:
        path = os.path.join(OUT, name + ".json")
        codes, st = [], None
        for extra in ([], ["--require-improvement"]):
            r = subprocess.run([PY, OBJ, path] + extra, capture_output=True, timeout=900,
                               env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
            codes.append(r.returncode)
            if not extra:
                try:
                    st = json.loads(r.stdout.decode())
                except Exception:
                    st = {"status": "NON-JSON"}
        agree = codes == [exp["plain"], exp["req"]]
        setinfo = ""
        if exp["feasible"] is False and st.get("violation_count", 0) <= 40:
            ow = sorted((v["square"], v["side"]) for v in st.get("violations", []) if v["type"] == "wall")
            op = sorted(tuple(v["pair"]) for v in st.get("violations", []) if v["type"] == "overlap")
            same = (ow == [tuple(x) for x in exp["walls"]] and op == [tuple(x) for x in exp["pairs"]])
            agree = agree and same
            setinfo = " sets=%s" % ("same" if same else "DIFFERENT")
        if exp["feasible"] is not None:
            agree = agree and st.get("L_vs_reference") == exp["vsU"]
        if exp.get("must_contain_ok") is False:
            agree = False
        bad += not agree
        print("%s %-44s obj=%s bf=%s feas=%s vsU=%s/%s nviol=%d%s | %s" % (
            "OK " if agree else "FINDING", name, codes, [exp["plain"], exp["req"]], exp["feasible"],
            st.get("L_vs_reference"), exp["vsU"], len(exp["walls"]) + len(exp["pairs"]), setinfo, note[:60]))
    print("mutations: %d files x 2 modes, %d disagreements" % (len(CASES), bad))


if __name__ == "__main__":
    main()
