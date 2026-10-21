"""sk_points.py -- exact evaluation of the producer's two exact relaxation points with MY kernel rows
(positive / consistency controls; the points are data, the evaluation is mine).

For a job (cells, signs, strong) and a point (T centres, 14 core centres, tilts m as point boxes):
  box membership (typed T boxes, W14 / W+ core boxes), every ch row, and every disjunction
  pk (valid ends), tt, tc, aa (all 91 core pairs, or a listed subset), ta (all cores): the point satisfies a disjunction iff some
  option has all its rows with rhs >= 0 when the instance is centred AT the point (delta = 0).
Usage: python3 sk_points.py   -> prints per test the violated disjunctions (exact) and SK_POINTS PASS / FAIL.
"""
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sk_strong as SK      # noqa: E402
import sk_verify as SV      # noqa: E402

OUT = os.path.join(SV.PROD, "out")


def evaluate(pt, idx, strong, aa_pairs=None):
    """pt: producer point dict; idx: indices of its T squares forming the job; strong: my strengthening;
    aa_pairs: None = S1 on all 91 core pairs, else the listed pairs only (the producer's aa(11) relaxation)."""
    holes = [[1, 1], [2, 2]]
    st = SK.struct_for(holes, "wl" in strong)
    cells = [pt["cells"][i] for i in idx]
    signs = [pt["signs"][i] for i in idx]
    ms = [Fr(pt["m"][i]) for i in idx]
    inst = SK.SKInst(st, [SK.parse_cell(c) for c in cells], [(m, m) for m in ms], signs, strong)
    val = [None] * inst.nvar
    for q, i in enumerate(idx):
        val[2 * q], val[2 * q + 1] = Fr(pt["T"][i][0]), Fr(pt["T"][i][1])
    for k in inst.keys:
        val[inst.cv[k]], val[inst.cv[k] + 1] = Fr(pt["cores"][k][0]), Fr(pt["cores"][k][1])
    outside = [j for j in range(inst.nvar) if not (inst.lo[j] <= val[j] <= inst.hi[j])]
    inst.zeta = val
    inst.hw = [Fr(0)] * inst.nvar
    inst.cache = {}
    viol = []
    N = len(idx)
    dis = []
    for i in range(N):
        for s in "LRBT":
            if inst.end(i, s) is not None:
                dis.append(f"pk:{i}:{s}")
        dis += [f"tc:{i}:{k}" for k in inst.keys]
        if "ta" in strong:
            dis += [f"ta:{i}:{k}" for k in inst.keys]
    if N == 2:
        dis.append("tt:0:1")
    if "aa" in strong:
        if aa_pairs is None:
            dis += [f"aa:{a}:{b}" for a in inst.keys for b in inst.keys if a < b]
        else:
            dis += ["aa:" + p for p in aa_pairs]
    worst = None
    for dn in dis:
        best = None
        for o, rows in inst.options(dn).items():
            v = min(inst.row(r)[1] for r in rows)
            best = v if best is None or v > best else best
        worst = best if worst is None or best < worst else worst
        if best < 0:
            viol.append((dn, float(best)))
    nch = 0
    for ax in "xy":
        for a in inst.keys:
            for b in inst.keys:
                if a == b:
                    continue
                try:
                    r = inst.row(f"ch:{ax}:{a}:{b}")
                except AssertionError:
                    continue          # hypotheses (H1)/(H2) fail: row not available
                nch += 1
                if r[1] < 0:
                    viol.append((f"ch:{ax}:{a}:{b}", float(r[1])))
    return {"job": list(zip(cells, signs)), "m": [str(m) for m in ms], "strong": sorted(strong),
            "aa_pairs": "all 91" if aa_pairs is None else aa_pairs,
            "vars_outside_box": outside, "disjunctions": len(dis), "ch_rows": nch,
            "violated": viol[:12], "n_violated": len(viol), "min_best_option_rhs": float(worst)}


def main():
    p1 = json.load(open(os.path.join(OUT, "exact_x0102mm_wlaa.json")))        # S2-NEEDED point
    p2 = json.load(open(os.path.join(OUT, "exact_0101-0202_pp_m1-128.json")))  # PT0101x0202 point
    a11 = p1["aa_pairs"]
    tests = [
        ("S2NEEDED_single_0102m_without_ta_aa11", p1, [1], ["aa", "wl"], a11, "point"),
        ("S2NEEDED_pair_without_ta_aa11", p1, [0, 1], ["aa", "wl"], a11, "point"),
        ("S2NEEDED_single_0102m_with_ta_aa11", p1, [1], ["aa", "ta", "wl"], a11, "excluded"),
        ("S2NEEDED_single_0102m_without_ta_aa91", p1, [1], ["aa", "wl"], None, "excluded"),
        ("PT0101x0202_pair_full_aa91", p2, [0, 1], ["aa", "ta", "wl"], None, "point"),
        ("PT0101x0202_single_0101p_aa91", p2, [0], ["aa", "ta", "wl"], None, "point"),
    ]
    ok = True
    res = {}
    for name, p, idx, strong, aap, expect in tests:
        r = evaluate(p, idx, strong, aap)
        is_point = not r["vars_outside_box"] and r["n_violated"] == 0
        good = is_point if expect == "point" else not is_point
        ok &= good
        r["expected"] = expect
        r["as_expected"] = good
        res[name] = r
        print(name, "expected", expect, "->", "POINT" if is_point else "EXCLUDED",
              "outside", r["vars_outside_box"], "violated", r["violated"][:4],
              "min best rhs %.3e" % r["min_best_option_rhs"], flush=True)
    json.dump(res, open(os.path.join(HERE, "out", "points.json"), "w"), indent=1)
    print("SK_POINTS PASS" if ok else "SK_POINTS FAIL")


if __name__ == "__main__":
    main()
