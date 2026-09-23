"""xa_controls.py -- negative/consistency controls for the Route I audit (Team B, xaudit-a-fifteen).
Exact Fractions, standard library only, imports nothing from Team A.

K1  E1 (archive/legacy_workspace/candidate_data.json, 60-digit decimals read as exact rationals, an
    actual packing at U < V) and the exact rational E1-at-V packing
    (teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json): count squares with unsigned
    tilt <= 1/64.  Exact test via T = |tan(reduced angle)| = min(|s/c|, |c/s|):
    T <= 1/64 => tilt <= 1/64 (tan x >= x);  T > x/(1-x^2/2) with x = 1/64 => tilt > 1/64
    (tan x <= sin x / cos x <= x/(1 - x^2/2)).  The class needs >= 15 near-axis squares.
K2  PAIR-WITNESS (Team A run-01 file core-row-geometry/cands/PAIRW_nop.json at 70ac1e4): an exact
    pair of squares satisfying the pinned conditions and the cores' x-intervals, type SW with
    r = 3 and kappa jump b = (s+d)/2.  Evaluate every row of xa_check's R-mode and X-mode models at
    the exact point (point tilt boxes): which always-rows are violated, which disjunctions have no
    satisfied option.  Expected (Team A): R-mode rejects it only through the poke sum at y = 3s.
Usage: python xa_controls.py <review-worktree-root>
"""
import sys, os, json
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_check as X

TB_ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", ".."))


def tilt_class(c, s):
    x = F(1, 64)
    c, s = abs(c), abs(s)
    T = F(0) if s == 0 else (s / c if c >= s else c / s)
    if T <= x:
        return "near"
    if T > x / (1 - x * x / 2):
        return "far"
    return "unclear"


def k1(review):
    out = {}
    d = json.load(open(os.path.join(review, "archive", "legacy_workspace", "candidate_data.json")))
    cls = [tilt_class(F(q["cos"]), F(q["sin"])) for q in d["squares"]]
    out["E1_U"] = {"L_lt_V": F(d["L"]) < X.V, "n": len(cls), "near": cls.count("near"),
                   "far": cls.count("far"), "unclear": cls.count("unclear")}
    p = os.path.join(TB_ROOT, "teams", "team-b", "runs", "20260922-01", "lp-branch", "e1_rational_at_V.json")
    d2 = json.load(open(p))
    cls2 = [tilt_class(F(q["cos"]), F(q["sin"])) for q in d2["squares"]]
    out["E1_at_V"] = {"L_eq_V": F(d2["L"]) == X.V, "n": len(cls2), "near": cls2.count("near"),
                      "far": cls2.count("far"), "unclear": cls2.count("unclear")}
    for k, v in out.items():
        v["in_class"] = v["near"] + v["unclear"] >= 15
    return out


def frame(u):
    """reduce an edge direction u (unit, rational) to (sigma, m) with theta in [-pi/4, pi/4]."""
    c, s = F(u[0]), F(u[1])
    for cc, ss in ((c, s), (-c, -s), (s, -c), (-s, c)):     # u, -u, -v, v with v = (-s, c)
        if cc > 0 and abs(ss) <= cc:
            sigma = 1 if ss >= 0 else -1
            a = abs(ss)
            assert cc * cc + a * a == 1
            return sigma, a / (1 + cc)                  # m = tan(t/2) = sin t/(1+cos t)
    raise ValueError


def evaluate(model, T, z, b):
    box, zc, rows, disj = X.build(model, T)
    dz = [z[0] - zc[0], z[1] - zc[1], z[2] - zc[2], z[3] - zc[3]] + ([b - zc[4]] if model.hasb else [])

    def val(name):
        co, rhs = rows[name]
        lhs = sum(co[i][0] * dz[i] for i in range(model.nv))       # point boxes: lo == hi
        assert all(co[i][0] == co[i][1] for i in range(model.nv)) and rhs[0] == rhs[1]
        return lhs - rhs[0]                                        # <= 0 means satisfied

    viol = {n: val(n) for n in rows if n.split(":")[0] in ("cont", "fat", "psum") and val(n) > 0}
    dfail = [dn for dn, opts in disj.items() if not any(all(val(r) <= 0 for r in o) for o in opts)]
    inbox = all(lo <= v <= hi for v, (lo, hi) in zip(z + ([b] if model.hasb else []), box))
    return {"violated_always": {k: [str(v), float(v)] for k, v in viol.items()},
            "unsatisfied_disjunctions": dfail, "in_variable_box": inbox}


def k2(review):
    p = os.path.join(review, "teams", "team-a", "runs", "20260922-01", "core-row-geometry", "cands", "PAIRW_nop.json")
    c = json.load(open(p))
    assert F(c["scale_s"]) == F(3937, 4000) and int(c["r"]) == 3
    sq = []
    for key in ("Q1", "Q2"):
        sigma, m = frame(c[key]["u"])
        sq.append((sigma, m, [F(t) for t in c[key]["z"]]))
    res = {"tilts": [(s, str(m)) for s, m, _ in sq]}
    for mode in ("R", "X"):
        sc = X.Scale(F(3937, 4000), mode)
        model = X.Model("SW", 3, sc)
        T = [X.Tilt(sq[0][0], sq[0][1], sq[0][1]), X.Tilt(sq[1][0], sq[1][1], sq[1][1])]
        z = sq[0][2] + sq[1][2]
        b = (sc.s + sc.d) / 2
        res[mode] = evaluate(model, T, z, b)
    return res


def main():
    review = sys.argv[1]
    out = {"K1": k1(review), "K2": k2(review)}
    print(json.dumps(out, indent=1))
    ok = (not out["K1"]["E1_U"]["in_class"] and not out["K1"]["E1_at_V"]["in_class"]
          and out["K1"]["E1_U"]["L_lt_V"] and out["K1"]["E1_at_V"]["L_eq_V"])
    r = out["K2"]["R"]
    ok_pw = (list(r["violated_always"]) == ["psum:B"] and not r["unsatisfied_disjunctions"])
    print("K1 E1 outside the class:", ok, "| K2 PAIR-WITNESS R-mode rejected only by psum:B:", ok_pw)
    with open(os.path.join(HERE, "xa_controls.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
