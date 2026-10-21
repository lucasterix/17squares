"""xk_points.py -- auditor's OWN exact check of claimed relaxation points (xaudit-c14-orbit20-2).

A point = tilts m (exact, degenerate tilt box [m,m]), signs, cells, T centres and the 14 core centres.
With a degenerate tilt box every row coefficient is an exact rational, and a Node whose variable box is the
single point z has zeta = z and hw = 0, so the centred right-hand side of each row IS its exact slack
(row holds at z  <=>  slack >= 0).  Uses only xk_core / xk_verify (auditor's code).

Reports, exactly:  box membership (B1-B3 and the core-centre boxes of the job's structure), all applicable ch
rows, every disjunction pk (interior ends), tt, tc, aa (the LISTED pairs and, separately, ALL 91 core pairs),
ta (all T-core pairs, when 'ta' is in strong, and separately even when it is not).
Usage: python3 xk_points.py POINT.json [...]"""
import json
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xk_verify as XV   # noqa: E402
from xk_core import V   # noqa: E402


def best(node, dn):
    opts = node.options(dn)
    bo, bv = None, None
    for on, rows in opts.items():
        v = min(node.row(r)[1] for r in rows)
        if bv is None or v > bv:
            bo, bv = on, v
    return bo, bv


def check_point(path):
    p = json.load(open(path))
    m = [F(x) for x in p["m"]]
    strong = list(p["strong"])
    job = XV.Job([[1, 1], [2, 2]], p["cells"], p["signs"], [(x, x) for x in m], strong)
    z = [F(c) for t in p["T"] for c in t] + [F(c) for k in job.st.keys for c in p["cores"][k]]
    assert len(z) == job.nv
    inbox = all(a <= x <= b for a, x, b in zip(job.lo0, z, job.hi0))
    node = XV.Node(job, z, z)
    rep = {"in_box": inbox}
    # ch rows
    chmin = None
    for ax in "xy":
        for a in job.st.keys:
            for b in job.st.keys:
                if a == b:
                    continue
                try:
                    v = node.row(f"ch:{ax}:{a}:{b}")[1]
                except AssertionError:
                    continue
                chmin = v if chmin is None else min(chmin, v)
    rep["ch_min"] = chmin
    worst = {}
    for i in range(job.N):
        for side in "LRBT":
            if job.end(i, side) is not None:
                o, v = best(node, f"pk:{i}:{side}")
                worst.setdefault("pk", []).append(v)
    for i in range(job.N):
        for j in range(i + 1, job.N):
            worst.setdefault("tt", []).append(best(node, f"tt:{i}:{j}")[1])
    for i in range(job.N):
        for k in job.st.keys:
            worst.setdefault("tc", []).append(best(node, f"tc:{i}:{k}")[1])
    listed = p.get("aa_pairs", [])
    if "aa" not in job.strong:
        job.strong.add("aa")          # evaluate S1 anyway (information only)
    aa_all = {}
    for a in job.st.keys:
        for b in job.st.keys:
            if a < b:
                aa_all[f"{a}:{b}"] = best(node, f"aa:{a}:{b}")[1]
    worst["aa_listed"] = [aa_all[q] for q in listed]
    had_ta = "ta" in strong
    job.strong.add("ta")
    ta_all = {}
    for i in range(job.N):
        for k in job.st.keys:
            ta_all[f"{i}:{k}"] = best(node, f"ta:{i}:{k}")[1]
    rel = ["pk", "tt", "tc", "aa_listed"] + (["ta"] if had_ta else [])
    worst["ta"] = list(ta_all.values())
    mins = {k: (min(v) if v else None) for k, v in worst.items()}
    is_point = inbox and (chmin is None or chmin >= 0) and all(mins[k] is None or mins[k] >= 0 for k in rel)
    viol_aa = sorted((q, float(v)) for q, v in aa_all.items() if v < 0)
    viol_ta = sorted((q, float(v)) for q, v in ta_all.items() if v < 0)
    print(os.path.basename(path), p["cells"], p["signs"], p["m"], "strong", strong)
    print("   in box:", inbox, " ch min slack:", None if chmin is None else float(chmin))
    for k in ("pk", "tt", "tc", "aa_listed", "ta"):
        print("   min best-option slack %-9s" % k, None if mins[k] is None else "%.6g" % float(mins[k]))
    print("   EXACT POINT OF THE CLAIMED RELAXATION:", is_point)
    print("   S1 over ALL 91 core pairs: violated on", len(viol_aa), "pairs", viol_aa[:8])
    print("   S2 over ALL T-core pairs:  violated on", len(viol_ta), "pairs", viol_ta[:8])
    return is_point, {"file": os.path.basename(path), "is_point": is_point, "mins": {k: (None if v is None else str(v)) for k, v in mins.items()},
                      "aa_all_violated": viol_aa, "ta_all_violated": viol_ta, "ch_min": None if chmin is None else str(chmin)}


if __name__ == "__main__":
    out = []
    ok = True
    for pth in sys.argv[1:]:
        r, rep = check_point(pth)
        ok = ok and r
        out.append(rep)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "xk_points.json"), "w"), indent=1)
    print("XK POINTS", "PASS (all are exact points of their claimed relaxation)" if ok else "FAIL")
