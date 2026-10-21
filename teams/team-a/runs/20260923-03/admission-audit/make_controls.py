#!/usr/bin/env python3
"""Generate the control and mutation corpus for the admission audit (deterministic).

Team A 20260923-03 admission-audit.  Writes controls/*.json and
controls/EXPECTED.json (expected exit codes of admit_indep.py and, where the
format policies differ, of the master prototype).  Inputs:
  producer_copy/control_packing_at_V.json   (git show 00050cf:..., verbatim)
  inputs/B_e1_rational_at_V_49d4f23.json     (git show 49d4f23:..., verbatim)
  ../../../../../archive/legacy_workspace/candidate_data.json (Team A E1 data)
Run from this directory:  /opt/homebrew/bin/python3 make_controls.py
The only import is this worker's own admit_indep (used to locate exact
contact parameters of the V-control for the tiny-overlap mutation).
"""
import copy
import json
import os
from fractions import Fraction as F

import admit_indep as A

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
OUT = os.path.join(HERE, "controls")
EPS = F(1, 10 ** 30)
EXPECTED = {}


def s(x):
    return str(F(x))


def sq(x, y, c=1, sn=0):
    return {"x": s(x), "y": s(y), "cos": s(c), "sin": s(sn)}


def write(name, obj=None, raw=None, mine=None, mine_req=None, prod=None, prod_req=None, note=""):
    path = os.path.join(OUT, name)
    if raw is None:
        raw = json.dumps(obj, indent=1).encode()
    with open(path, "wb") as fh:
        fh.write(raw)
    if mine_req is None:
        mine_req = 1 if mine in (0, 1) else mine
    if prod is None:
        prod = mine
    if prod_req is None:
        prod_req = 1 if prod in (0, 1) else prod
    EXPECTED[name] = {"mine": mine, "mine_require_improvement": mine_req,
                      "producer": prod, "producer_require_improvement": prod_req, "note": note}


def grid(L=5):
    return {"L": s(L), "squares": [sq(F(2 * (k % 5) + 1, 2), F(2 * (k // 5) + 1, 2)) for k in range(17)]}


def rotated_contact():
    """L=5: 14 axis squares in rows 0-2 (cell (3,2) left empty) + 3 squares at
    rational angles with exact vertex-edge, edge-edge and wall contacts."""
    cells = [(cx, cy) for cy in range(3) for cx in range(5) if (cx, cy) != (3, 2)]
    rows = [sq(F(2 * cx + 1, 2), F(2 * cy + 1, 2)) for cx, cy in cells]
    c, sn = F(4, 5), F(3, 5)                       # u=(4/5,3/5), w=|c|+|s|=7/5
    a1 = (F(7, 10), 3 + F(7, 10))                  # left vertex on x=0, bottom vertex on y=3
    a2 = (a1[0] + c, a1[1] + sn)                   # a1+u: shares an edge; top vertex on y=5
    rows.append(sq(a1[0], a1[1], c, sn))
    rows.append(sq(a2[0], a2[1], c, sn))
    rows.append(sq(5 - F(7, 10), 3 + F(7, 10), c, -sn))   # right vertex on x=5, bottom on y=3
    return {"L": "5", "squares": rows}


def d4_images(data):
    """The 8 container symmetries, with exact rotation bookkeeping."""
    L = F(data["L"])
    out = {}
    maps = {
        "rot90": lambda x, y, c, t: (L - y, x, -t, c),
        "rot180": lambda x, y, c, t: (L - x, L - y, -c, -t),
        "rot270": lambda x, y, c, t: (y, L - x, t, -c),
        "reflx": lambda x, y, c, t: (L - x, y, c, -t),      # (x,y)->(L-x,y): R_th Q -> R_-th Q
        "refly": lambda x, y, c, t: (x, L - y, c, -t),
        "diag": lambda x, y, c, t: (y, x, c, -t),
        "antidiag": lambda x, y, c, t: (L - y, L - x, c, -t),
    }
    for name, f in maps.items():
        d = copy.deepcopy(data)
        for q in d["squares"]:
            x, y, c, t = f(F(q["x"]), F(q["y"]), F(q["cos"]), F(q["sin"]))
            q.update(x=s(x), y=s(y), cos=s(c), sin=s(t))
        out[name] = d
    return out


def quarter_turn_relabel(data, k):
    """Replace (cos,sin) by the k-fold quarter turn: the same square set."""
    d = copy.deepcopy(data)
    for q in d["squares"]:
        c, t = F(q["cos"]), F(q["sin"])
        for _ in range(k):
            c, t = -t, c
        q.update(cos=s(c), sin=s(t))
    return d


def contact_push(data, i, j, extra):
    """Move square j along d=a_j-a_i to t*=first exact contact (+extra in t)."""
    qs = [(F(q["x"]), F(q["y"]), F(q["cos"]), F(q["sin"])) for q in data["squares"]]
    qi, qj = qs[i], qs[j]
    d = (qj[0] - qi[0], qj[1] - qi[1])
    tn = []
    for n in (A.frames(qi)[1], A.frames(qi)[2], A.frames(qj)[1], A.frames(qj)[2]):
        H = A.half_width(qi, n) + A.half_width(qj, n)
        dn = abs(A.dot(d, n))
        if dn > 0:
            tn.append(1 - H / dn)
    tstar = max(tn)
    t = tstar + extra
    newj = (qj[0] - t * d[0], qj[1] - t * d[1])
    out = copy.deepcopy(data)
    out["squares"][j].update(x=s(newj[0]), y=s(newj[1]))
    return out, tstar


def e1_rational(L_target, digits=16):
    """Own rationalization of Team A's archived E1 data (independent of Team B's)."""
    src = json.load(open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")))
    Udec = F(src["L"])
    lam = F(L_target) / Udec
    den = 10 ** digits
    rows = []
    for q in src["squares"]:
        c, sn = F(q["cos"]), F(q["sin"])
        t = sn / (1 + c)                          # tan(theta/2), exact from decimals
        t = F(round(t * den), den)
        cc, ss = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
        x = F(round(F(q["x"]) * lam * den), den)
        y = F(round(F(q["y"]) * lam * den), den)
        rows.append({"x": s(x), "y": s(y), "cos": s(cc), "sin": s(ss)})
    return {"note": "Team A own rationalization of archive E1 (t=tan(theta/2) and centres x lambda rounded to 1e-%d)" % digits,
            "L": s(L_target), "squares": rows}


def main():
    os.makedirs(OUT, exist_ok=True)
    control = json.load(open(os.path.join(HERE, "producer_copy", "control_packing_at_V.json")))
    raw_control = open(os.path.join(HERE, "producer_copy", "control_packing_at_V.json"), "rb").read()
    raw_b = open(os.path.join(HERE, "inputs", "B_e1_rational_at_V_49d4f23.json"), "rb").read()
    # ---------------- positive controls (feasible, above U) ----------------
    write("P01_control_V_verbatim.json", raw=raw_control, mine=0, note="master control = Team B E1 at V (532630f)")
    write("P02_teamB_e1_at_V_49d4f23.json", raw=raw_b, mine=0, note="Team B exact E1 at V, commit 49d4f23 (identical bytes)")
    write("P03_grid5_exact_contacts.json", grid(), mine=0, note="axis grid, exact wall and pair contacts")
    for k in (1, 2, 3):
        write("P04_grid5_quarter_turn_%d.json" % k, quarter_turn_relabel(grid(), k), mine=0,
              note="same squares, (cos,sin) quarter-turned %d times" % k)
    rc = rotated_contact()
    write("P05_rotated_exact_contacts.json", rc, mine=0, note="rational angles 3/5,4/5; vertex-edge, edge-edge, wall contacts")
    for name, d in d4_images(control).items():
        write("P06_control_V_%s.json" % name, d, mine=0, note="container symmetry image of the V-control")
    for name, d in d4_images(rc).items():
        write("P07_rotated_%s.json" % name, d, mine=0, note="container symmetry image of P05")
    write("P08_control_V_quarter_turn.json", quarter_turn_relabel(control, 1), mine=0, note="quarter-turn relabelling")
    L1 = F(46755301, 10 ** 7)
    e1 = e1_rational(L1)
    write("P09_teamA_e1_rational_L_4.6755301.json", e1, mine=0,
          note="own E1 rationalization at L=46755301/10^7 (U+6.4e-9); feasible expected, NOT an improvement")
    # exact contact on the tightest non-axis pair of the V-control
    exact, tstar = contact_push(control, 3, 13, F(0))
    write("P10_control_V_pair3_13_exact_contact.json", exact, mine=0,
          note="square 13 moved to exact first contact with square 3 (t*=%s)" % tstar)
    # ---------------- geometric violations (exit 1) ----------------
    b = grid(); b["squares"][1]["x"] = s(F(3, 2) - EPS)
    write("V01_grid_overlap_1e-30.json", b, mine=1, note="square 1 shifted 1e-30 into square 0")
    b = grid(); b["squares"][0]["x"] = s(F(1, 2) - EPS)
    write("V02_grid_left_wall_1e-30.json", b, mine=1, note="square 0 pushed 1e-30 through x=0")
    b = grid(); b["squares"][16]["y"] = s(F(9, 2) + EPS)       # row 4 is empty in the grid
    write("V03_grid_top_wall_1e-30.json", b, mine=1, note="square 16 moved to row 4 and pushed 1e-30 through y=L")
    b = grid(); b["squares"][1] = copy.deepcopy(b["squares"][0])
    write("V04_grid_duplicate_square.json", b, mine=1, note="square 1 equal to square 0")
    bad, _ = contact_push(control, 3, 13, EPS)
    write("V05_control_V_pair3_13_overlap_1e-30.json", bad, mine=1, note="1e-30 (in t) beyond exact contact of pair (3,13)")
    b = copy.deepcopy(rc); q = b["squares"][15]
    q["x"] = s(F(q["x"]) - EPS * F(4, 5)); q["y"] = s(F(q["y"]) - EPS * F(3, 5))
    write("V06_rotated_edge_edge_overlap.json", b, mine=1, note="square 15 moved 1e-30 along -u into square 14 (edge-edge)")
    b = copy.deepcopy(rc); b["squares"][16]["y"] = s(F(b["squares"][16]["y"]) - EPS)
    write("V07_rotated_vertex_edge_overlap.json", b, mine=1, note="square 16 vertex pushed 1e-30 into an axis square")
    b = copy.deepcopy(rc); b["squares"][16]["x"] = s(F(b["squares"][16]["x"]) + EPS)
    write("V08_rotated_vertex_through_wall.json", b, mine=1, note="rotated square vertex pushed 1e-30 through x=L")
    b = copy.deepcopy(control)
    q = b["squares"][2]; q["x"] = s(F(q["x"]) - F(187, 25000000) - EPS)
    write("V09_control_V_through_wall.json", b, mine=1, note="V-control square 2 pushed margin+1e-30 through x=0")
    b = copy.deepcopy(control); b["L"] = "9351/2000"
    write("V10_control_squares_L_lo_bracket.json", b, mine=1, note="V-control squares with L=9351/2000<U: infeasible")
    L0 = F(467553, 10 ** 5)
    b = copy.deepcopy(e1); b["L"] = s(L0)
    write("V11_teamA_e1_squares_L_4.67553.json", b, mine=1, note="P09 squares with L=4.67553<U: walls violated")
    write("V12_teamA_e1_scaled_to_4.67553.json", e1_rational(L0), mine=1,
          note="E1 scaled into L=4.67553<U: overlaps expected (must not pass)")
    b = copy.deepcopy(control)
    for q in b["squares"]:
        q.update(x=control["squares"][0]["x"], y=control["squares"][0]["y"])
    write("V13_all_centres_equal.json", b, mine=1, note="all 17 centres equal")
    # ---------------- invalid inputs (exit 2) ----------------
    def mut(name, f, note, prod=2, base=None):
        d = copy.deepcopy(base if base is not None else grid())
        f(d)
        write(name, d, mine=2, prod=prod, note=note)
    mut("I01_16_squares.json", lambda d: d.update(squares=d["squares"][:16]), "16 squares")
    mut("I02_18_squares.json", lambda d: d["squares"].append(sq(F(9, 2), F(9, 2))), "18 squares")
    mut("I03_float_x.json", lambda d: d["squares"][0].update(x=0.5), "JSON float coordinate")
    mut("I04_float_L.json", lambda d: d.update(L=5.0), "JSON float L")
    mut("I05_decimal_string.json", lambda d: d["squares"][0].update(x="0.5"), "decimal string")
    mut("I06_bool_L.json", lambda d: d.update(L=True), "boolean L")
    mut("I07_null_value.json", lambda d: d["squares"][0].update(sin=None), "null sin")
    mut("I08_nonunit_999_1000.json", lambda d: d["squares"][0].update(cos="999/1000"), "cos=999/1000, sin=0")
    mut("I09_nonunit_tiny.json", lambda d: d["squares"][16].update(cos="3/5", sin=s(F(4, 5) + EPS)),
        "(3/5, 4/5+1e-30)")
    mut("I10_zero_denominator.json", lambda d: d["squares"][0].update(x="1/0"), "denominator 0")
    mut("I11_negative_denominator.json", lambda d: d["squares"][0].update(x="1/-2"), "negative denominator")
    mut("I12_plus_sign.json", lambda d: d["squares"][0].update(cos="+1"), "leading plus")
    mut("I13_space.json", lambda d: d["squares"][0].update(cos=" 1"), "leading space")
    mut("I14_missing_sin.json", lambda d: d["squares"][3].pop("sin"), "missing key")
    mut("I15_missing_L.json", lambda d: d.pop("L"), "missing L")
    mut("I16_L_zero.json", lambda d: d.update(L="0"), "L=0")
    mut("I17_L_negative.json", lambda d: d.update(L="-5"), "L<0")
    write("I18_top_list.json", [grid()], mine=2, note="top level is a list")
    mut("I19_squares_dict.json", lambda d: d.update(squares={"a": 1}), "squares not a list")
    mut("I20_square_as_list.json", lambda d: d["squares"].__setitem__(0, ["1/2", "1/2", "1", "0"]), "square entry is a list")
    mut("I21_L_object.json", lambda d: d.update(L={"num": 5}), "L is an object")
    mut("I22_double_slash.json", lambda d: d["squares"][0].update(x="1/2/3"), "1/2/3")
    mut("I23_exponent_string.json", lambda d: d["squares"][0].update(x="5e-1"), "exponent string")
    write("I24_malformed_brace.json", raw=b"{", mine=2, note="truncated JSON")
    write("I25_empty_file.json", raw=b"", mine=2, note="empty file")
    write("I26_invalid_utf8.json", raw=b'{"L": "5\xff"}', mine=2, note="invalid UTF-8")
    g = json.dumps(grid()).encode()
    write("I27_json_exponent_number.json", raw=g.replace(b'"L": "5"', b'"L": 5e0'), mine=2, note="JSON 5e0")
    write("I28_json_nan.json", raw=g.replace(b'"L": "5"', b'"L": NaN'), mine=2, note="JSON NaN")
    write("I29_json_infinity.json", raw=g.replace(b'"L": "5"', b'"L": Infinity'), mine=2, note="JSON Infinity")
    # --- format-policy differences (producer accepts; this checker rejects) ---
    write("I30_duplicate_L_key.json", raw=g.replace(b'"L": "5"', b'"L": "4", "L": "5"'), mine=2, prod=0,
          note="duplicate L keys: first says 4 (<U), Python keeps the last (5)")
    write("I31_duplicate_square_key.json",
          raw=g.replace(b'"x": "1/2", "y": "1/2"', b'"x": "9/2", "x": "1/2", "y": "1/2"', 1), mine=2, prod=0,
          note="duplicate x in square 0")
    write("I32_deep_nesting.json", raw=b"[" * 200000, mine=2, prod=1,
          note="200000 nested arrays: RecursionError (producer: uncaught -> exit 1)")
    mut("I33_extra_theta_key.json", lambda d: d["squares"][0].update(theta="0.5"),
        "per-square theta contradicting cos/sin (producer ignores)", prod=0)
    mut("I34_unicode_digit.json", lambda d: d["squares"][0].update(x="١/2"),
        "Arabic-Indic digit one in numerator (producer accepts as 1/2)", prod=0)
    mut("I35_leading_zero.json", lambda d: d["squares"][0].update(x="01/2"), "leading zero (producer accepts)", prod=0)
    mut("I36_huge_numerator.json", lambda d: d["squares"][0].update(x="1" * 5000 + "/" + "2" + "0" * 4999),
        "5000-digit numerator", prod=2)
    # --- Team A E1 archive data as given (decimal strings) and as exact decimals ---
    src_raw = open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json"), "rb").read()
    write("I37_teamA_e1_archive_verbatim.json", raw=src_raw, mine=2, note="60-digit decimal strings: not admission format")
    src = json.loads(src_raw)
    ex = {"L": s(F(src["L"])), "squares": [{k: s(F(q[k])) for k in ("x", "y", "cos", "sin")} for q in src["squares"]]}
    write("I38_teamA_e1_exact_decimals.json", ex, mine=2, note="decimals read exactly: cos^2+sin^2 != 1 for tilted squares")
    with open(os.path.join(OUT, "EXPECTED.json"), "w") as fh:
        json.dump(EXPECTED, fh, indent=1, sort_keys=True)
    print("wrote %d control files; t* for pair (3,13) = %s" % (len(EXPECTED), tstar))


if __name__ == "__main__":
    main()
