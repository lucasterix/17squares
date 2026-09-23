"""ax_controls.py -- auditor's own exact controls for the A-JX claims (no producer code imported).

1. X-kills: for PAIR-WITNESS, N1, the s' witness (at s') and NCORE_r1, the exact lengths
   |A_j cap X4| and |A'_j cap Y4| with the auditor's W3/W4/W5 implementation (ax_components.py),
   compared with the margins stated in STRUCT section 4 / JX controls.
2. R-mode LP rows at exact points (auditor's rows from ax_verify.py on point tilt boxes):
   (a) the s' R-witness in its untyped class (Q1 column 1 component [s',2s'+d'], Q2 in the gap
       [3s',3s'+d'], row 3): every always-row holds and every disjunction has a satisfied option;
   (b) PAIR-WITNESS in class SW, r = 3, b = (s+d)/2: list of violated always-rows and of
       disjunctions without a satisfied option;
   (c) the same for the X-mode rows (both witnesses), for information.
3. E1 (archive/legacy_workspace/candidate_data.json, decimals read as exact rationals, and Team B's
   exact rational packing at L = V read from git show 49d4f23 if available): number of squares with
   unsigned tilt <= 1/64, with the exact test  tan(1/64) in [x - x^3/6, x/(1-x^2/2)], x = 1/64.
Output: ax_controls.json.  Replay: /opt/homebrew/bin/python3 ax_controls.py
"""
import json, os, subprocess
from fractions import Fraction as F
import ax_components as AC
import ax_verify as AV

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", ".."))
CANDS = os.path.join(HERE, "..", "..", "20260922-01", "core-row-geometry", "cands")
V = AV.V
GAM = AV.GAM


def load(fn):
    c = json.load(open(os.path.join(CANDS, fn)))
    return c, [((F(c[k]["z"][0]), F(c[k]["z"][1])), (F(c[k]["u"][0]), F(c[k]["u"][1]))) for k in ("Q1", "Q2")]


def fat(u):
    w = abs(u[0]) + abs(u[1])
    return w - GAM * (w * w - 1)


def sig_m(u):
    c, sn = u
    assert c * c + sn * sn == 1
    if abs(sn) > abs(c):                       # rotate the frame by -90 degrees (same square)
        c, sn = sn, -c
    if c < 0:
        c, sn = -c, -sn
    sig = 1 if sn >= 0 else -1
    return sig, abs(sn) / (1 + c)


def x_kill(name, fn, s, r, pieces):
    c, sq = load(fn)
    assert F(c["scale_s"]) == s and int(c["r"]) == r
    X4, feas = AC.x4_sets(s, pieces)
    Y4 = AC.y4_sets(s, r)
    out = {"name": name, "scale": str(s), "r": r, "kappa_feasible_W4": feas}
    for j, (z, u) in enumerate(sq, 1):
        f = fat(u)
        out[f"|A{j} cap X4|"] = str(AC.meet_len((z[0] - f / 2, z[0] + f / 2), X4))
        out[f"|A'{j} cap Y4|"] = str(AC.meet_len((z[1] - f / 2, z[1] + f / 2), Y4))
    return out


class PointSys(AV.Leafsys):
    """Leafsys with custom sides and the exact point as centre (delta = 0)."""
    def __init__(self, sides, s, T, z, b=None):
        self.sides, self.d, self.s, self.T = sides, V - 4 * s, s, T
        self.hasb = b is not None
        self.nv = 5 if self.hasb else 4
        self.zc = list(z) + ([b] if self.hasb else [])
        self.db = [(F(0), F(0))] * self.nv
        self.bc = b
        self.symm = sides[0] == sides[1]
        self.cache = {}


def eval_rows(sy):
    """exact evaluation at delta = 0: a row holds iff 0 <= rho (point enclosures are exact)."""
    holds = lambda nm: sy.row(nm)[1][1] >= 0
    viol_always = sorted(nm for nm in sy.always() if not holds(nm))
    D = sy.disjunctions()
    bad_disj = sorted(dn for dn, opts in D.items() if not any(all(holds(r) for r in rows) for rows in opts))
    return viol_always, bad_disj


def point_T(u):
    sg, m = sig_m(u)
    T = AV.enclose(sg, m, m)
    for key in ("c", "a", "w", "K", "f"):
        assert T[key][0] == T[key][1]
    assert T["c"][0] == abs(u[0]) or T["c"][0] == abs(u[1])
    return T


def lp_controls():
    res = {}
    # (a) s' witness, R-mode, untyped gap class
    s = F(12303, 12500)
    d = V - 4 * s
    c, sq = load("ALT_nop.json")
    sides = [{"L": ("fixed", s), "R": ("fixed", 2 * s + d), "B": ("fixed", 3 * s), "T": ("wall",)},
             {"L": ("fixed", 3 * s), "R": ("fixed", 3 * s + d), "B": ("fixed", 3 * s), "T": ("wall",)}]
    T = [point_T(u) for _, u in sq]
    sy = PointSys(sides, s, T, (sq[0][0][0], sq[0][0][1], sq[1][0][0], sq[1][0][1]))
    va, bd = eval_rows(sy)
    res["s' witness, R-mode rows (Q2 gap class)"] = {"violated_always": va, "disjunctions_unsatisfied": bd,
                                                    "accepted": not va and not bd}
    # (b) PAIR-WITNESS, SW, r=3, b=(s+d)/2, R-mode and X-mode
    s = F(3937, 4000)
    d = V - 4 * s
    c, sq = load("PAIRW_nop.json")
    T = [point_T(u) for _, u in sq]
    z = (sq[0][0][0], sq[0][0][1], sq[1][0][0], sq[1][0][1])
    for mode in ("R", "X"):
        sides, _ = AV.geometry("SW", 3, s, mode)
        sy = PointSys(sides, s, T, z, (s + d) / 2)
        va, bd = eval_rows(sy)
        res[f"PAIR-WITNESS, {mode}-mode rows (SW r3, b=(s+d)/2)"] = {
            "violated_always": va, "disjunctions_unsatisfied": bd,
            "psum_B_excess": str(-sy.row("psum:B")[1][1])}
    # (c) s' witness in X-mode typed class C1c r3 is not applicable (Q2 untyped); N1 in C1c r3 X-mode:
    c, sq = load("N1_nop.json")
    T = [point_T(u) for _, u in sq]
    z = (sq[0][0][0], sq[0][0][1], sq[1][0][0], sq[1][0][1])
    for mode in ("R", "X"):
        sides, _ = AV.geometry("C1c", 3, s, mode)
        # N1's Q2 lies in column 3's gap region; evaluate Q1 only through its own rows
        sy = PointSys(sides, s, T, z)
        va, bd = eval_rows(sy)
        res[f"N1, {mode}-mode rows of class C1c r3 (both squares forced into column 1)"] = {
            "violated_always": va[:12], "n_violated_always": len(va), "disjunctions_unsatisfied": bd}
    return res


def near_axis_count(frames):
    x = F(1, 64)
    lo, hi = x - x ** 3 / 6, x / (1 - x * x / 2)       # lo <= tan(1/64) <= hi
    near, far, unclear = 0, 0, 0
    for c, sn in frames:
        c, sn = abs(c), abs(sn)
        t = F(0) if sn == 0 else (sn / c if c >= sn else c / sn)
        if t <= lo:
            near += 1
        elif t > hi:
            far += 1
        else:
            unclear += 1
    return near, far, unclear


def e1_control():
    out = {}
    data = json.load(open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")))
    fr = [(F(q["cos"]), F(q["sin"])) for q in data["squares"]]
    n, f, u = near_axis_count(fr)
    out["legacy E1"] = {"L": data["L"][:22], "L<V": F(data["L"]) < V, "squares": len(fr),
                        "near_axis": n, "not_near": f, "unclear": u, "in_class": n + u >= 15}
    git = "/Library/Developer/CommandLineTools/usr/bin/git"
    try:
        txt = subprocess.run([git, "-C", ROOT, "show", "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"],
                             capture_output=True, text=True, check=True).stdout
        tb = json.loads(txt)
        out["teamB rational E1 at V: top-level keys"] = sorted(tb.keys())[:12]
        sqs = None
        for k in ("squares", "packing", "config"):
            if k in tb:
                sqs = tb[k]
                break
        if isinstance(sqs, list) and sqs and isinstance(sqs[0], dict):
            keys = sqs[0].keys()
            ck = next((k for k in ("cos", "c", "u0") if k in keys), None)
            sk = next((k for k in ("sin", "s", "u1") if k in keys), None)
            if ck and sk:
                fr2 = [(F(q[ck]), F(q[sk])) for q in sqs]
                n2, f2, u2 = near_axis_count(fr2)
                out["teamB rational E1 at V"] = {"squares": len(fr2), "near_axis": n2, "not_near": f2, "unclear": u2,
                                                 "in_class": n2 + u2 >= 15}
    except Exception as e:  # informational only
        out["teamB rational E1 at V"] = "not read: " + str(e)[:120]
    return out


def main():
    O, A = F(3937, 4000), F(12303, 12500)
    dO, dA = V - 4 * O, V - 4 * A
    kills = [
        x_kill("PAIR-WITNESS", "PAIRW_nop.json", O, 3, [(dO, (O + dO) / 2, 1), ((O + dO) / 2, O, 2)]),
        x_kill("N1", "N1_nop.json", O, 3, [(dO, O, 1)]),
        x_kill("s' witness", "ALT_nop.json", A, 3, [(dA, A, 1)]),
        x_kill("NCORE_r1", "NCORE_r1.json", O, 1, [(dO, O, 3)]),
    ]
    expected = {("PAIR-WITNESS", "|A1 cap X4|"): "47563/6728000", ("PAIR-WITNESS", "|A2 cap X4|"): "47563/6728000",
                ("PAIR-WITNESS", "|A'1 cap Y4|"): "122579/134560000",
                ("N1", "|A2 cap X4|"): "306160099/38809000000",
                ("s' witness", "|A2 cap X4|"): "5179048971/659181620000",
                ("NCORE_r1", "|A1 cap X4|"): "25519182071/2109381184000"}
    match = {f"{n} {k}": (next(x for x in kills if x["name"] == n)[k] == v) for (n, k), v in expected.items()}
    rejected = {x["name"]: any(F(v) > 0 for k, v in x.items() if k.startswith("|")) for x in kills}
    lp = lp_controls()
    e1 = e1_control()
    out = {"x_kills": kills, "struct_margins_reproduced": match, "rejected_by_X": rejected, "lp_rows": lp, "E1": e1}
    json.dump(out, open(os.path.join(HERE, "ax_controls.json"), "w"), indent=1, default=str)
    for x in kills:
        print(x["name"], {k: (v, float(F(v))) for k, v in x.items() if k.startswith("|") and F(v) != 0})
    print("STRUCT margins reproduced:", all(match.values()), match)
    for k, v in lp.items():
        print(k, "->", {kk: vv for kk, vv in v.items()})
    print("E1:", e1)
    ok = all(match.values()) and all(rejected.values()) and lp["s' witness, R-mode rows (Q2 gap class)"]["accepted"]
    print("AX-CONTROLS", "PASS" if ok else "FAIL")


if __name__ == "__main__":
    main()
