"""cut3_controls.py -- worker c14-cut3 (Team A run 20260924-07): controls for the cut comparison.

(1) The 23 exact relaxation witnesses of the round-2 merge (c14r2-shards/const12, c14r2-shards/mov-coupled,
    20260923-01 c14-shards/const-0): is the witness tilt vector inside the cut domain D_N?  A witness inside
    D_N must stay unexcluded (nothing in cut3_compare excludes anything, so this is automatic; recorded).
(2) E1 (archive/legacy_workspace/candidate_data.json, 60-digit decimals read as exact rationals): number of
    unsigned tilts > 1/64 (E1 outside C14 iff != 3) and, as a consistency control of the H16W105 consequence
    on an ACTUAL packing at U < V, the number of widths > 21/20 (must be >= 3) and > 5479/5000 (>= 2).
(3) Cost estimate for the boxes that the cut REDUCES (read from cut3_result.json; nothing is run).
(4) Informative, read-only snapshot of the running si 4 continuation (runs/20260924-06/c14r3-moving/work4,
    certs/mtriples_summary.json; live file, sha256 recorded; NOT the baseline).
Own code; stdlib; Fraction arithmetic for every decision.
Usage (worktree root): /opt/homebrew/bin/python3 teams/team-a/runs/20260924-07/c14-cut3/cut3_controls.py
"""
import glob
import hashlib
import itertools
import json
import os
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F

if not __debug__:
    raise SystemExit("refusing to run under python -O")

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from cut3_compare import (R3, RR2, MMAX, MMIN, classify, in_cut_closed, in_cut_open,  # noqa: E402
                          kept_volume, vol, parse_open, width)

RUNS = os.path.join(ROOT, "teams", "team-a", "runs")
WDIRS = [os.path.join(RUNS, "20260923-03", "c14r2-shards", "const12", "witness"),
         os.path.join(RUNS, "20260923-03", "c14r2-shards", "mov-coupled", "witness"),
         os.path.join(RUNS, "20260923-01", "c14-shards", "const-0", "witness")]
WORK4 = os.path.join(RUNS, "20260924-06", "c14r3-moving", "work4", "certs", "mtriples_summary.json")
PROBLEMS = []


def need(c, msg):
    if not c:
        PROBLEMS.append(msg)
    return c


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def dec(s):
    return F(s)          # exact: Fraction parses the decimal string exactly


def witnesses():
    out = []
    for d in WDIRS:
        for f in sorted(glob.glob(os.path.join(d, "*.json"))):
            w = json.load(open(f))
            m = [F(x) for x in w["m"]]
            out.append({"file": os.path.relpath(f, ROOT), "si": w["si"], "signs": w["signs"],
                        "m": [str(x) for x in m], "m_approx": [round(float(x), 6) for x in m],
                        "in_cut_closed": in_cut_closed(m), "in_cut_open": in_cut_open(m),
                        "widths_gt_21_20": sum(1 for x in m if width(x) > F(21, 20))})
    need(len(out) == 23, f"expected 23 witnesses, found {len(out)}")
    return out


def e1():
    d = json.load(open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")))
    L = dec(d["L"])
    s1 = F(1, 64)
    sin_lo = s1 - s1 ** 3 / 6                      # sin(1/64) >= 1/64 - (1/64)^3/6
    n_gt, n_le, und = 0, 0, 0
    w_gt3, w_gt0 = 0, 0
    for q in d["squares"]:
        c, s = abs(dec(q["cos"])), abs(dec(q["sin"]))
        lo, hi = min(c, s), max(c, s)
        # unsigned tilt t in [0, pi/4]: sin t = lo (up to the 60-digit rounding of the data; margins are huge)
        if lo > s1:                    # sin t > 1/64  =>  t > 1/64
            n_gt += 1
        elif lo < sin_lo:              # sin t < sin(1/64)  =>  t < 1/64
            n_le += 1
        else:
            und += 1
        w = c + s                      # width cos t + sin t
        w_gt3 += int(w > F(21, 20))
        w_gt0 += int(w > F(5479, 5000))
    V = F(11689, 2500)
    res = {"L_lt_V": L < V, "n_squares": len(d["squares"]), "tilts_gt_1_64": n_gt, "tilts_le_1_64": n_le,
           "undecided": und, "in_C14": n_gt == 3, "widths_gt_21_20": w_gt3, "widths_gt_5479_5000": w_gt0}
    need(res["L_lt_V"] and res["n_squares"] == 17 and und == 0, "E1 data")
    need(not res["in_C14"], "E1 must lie outside C14")
    need(w_gt3 >= 3 and w_gt0 >= 2, "E1 contradicts the H16W105 / H16-R3 consequences (impossible if accepted)")
    return res


def cost():
    r = json.load(open(os.path.join(HERE, "cut3_result.json")))
    by = Counter()
    pieces = Counter()
    kept_frac = []
    for j, lst in r["reduced_boxes_by_job"].items():
        for b in lst:
            ivs = [(F(x[0]), F(x[1])) for x in b["box"]]
            n = len(ivs)
            by[(j.split("_", 2)[1], n, b["tag"])] += 1
            # decomposition of box cap D_n into closed boxes: {all coords >= r3} minus {>= n-(n-1)+1 below r2}
            lowcnt = sum(1 for a, bb in ivs if a < RR2)          # coordinates that reach below r2
            if n == 1 or lowcnt <= 1:
                pieces[1] += 1
            elif n == 2:
                pieces[2] += 1                                  # L-shape: two boxes
            else:
                pieces[3 if lowcnt == 3 else 2] += 1
            kept_frac.append(F(b["kept_fraction"]))
    truncated = [j for j, v in r["orbits"].items() for jj, vv in v["jobs"].items() if vv["reduced"] > 40]
    tot_red = sum(v["reduced"] for o in r["orbits"].values() for v in o["jobs"].values())
    tot_open = sum(v["n_open"] for o in r["orbits"].values() for v in o["jobs"].values())
    return {"reduced_boxes_total": tot_red, "open_boxes_total": tot_open,
            "reduced_by_orbit_dim_tag": {f"si{k[0]} N={k[1]} tag={k[2]}": v for k, v in sorted(by.items())},
            "kept_pieces_histogram(listed boxes)": dict(pieces),
            "kept_fraction_min_approx": round(float(min(kept_frac)), 4) if kept_frac else None,
            "kept_fraction_max_approx": round(float(max(kept_frac)), 4) if kept_frac else None,
            "jobs_with_truncated_reduced_list": truncated}


def work4():
    if not os.path.exists(WORK4):
        return {"present": False}
    h = sha(WORK4)
    d = json.load(open(WORK4))
    out = {"present": True, "sha256": h, "mtime": os.path.getmtime(WORK4), "jobs": {}}
    for r in d:
        if r["si"] != 4:
            continue
        cnt = Counter(classify(parse_open(e)[0]) for e in (r.get("open") or []))
        out["jobs"][r["job"]] = {"open": len(r.get("open") or []), "removed": cnt["removed"],
                                 "reduced": cnt["reduced"], "unchanged": cnt["unchanged"],
                                 "complete_relative_to_cut": (cnt["reduced"] + cnt["unchanged"]) == 0}
    return out


def main():
    res = {"witnesses": witnesses(), "E1": e1(), "cost_estimate": cost(), "work4_snapshot": work4()}
    ins = sum(1 for w in res["witnesses"] if w["in_cut_open"])
    res["witness_summary"] = {"n": len(res["witnesses"]), "inside_cut_open": ins,
                              "inside_cut_closed": sum(1 for w in res["witnesses"] if w["in_cut_closed"])}
    res["problems"] = PROBLEMS
    with open(os.path.join(HERE, "cut3_controls.json"), "w") as f:
        json.dump(res, f, indent=1, sort_keys=True)
    print("witnesses:", res["witness_summary"])
    for w in res["witnesses"]:
        if not w["in_cut_open"]:
            print("   outside:", w["file"], w["m_approx"])
    print("E1:", res["E1"])
    print("cost:", {k: v for k, v in res["cost_estimate"].items()})
    print("work4 snapshot:", {k: v for k, v in res["work4_snapshot"].items() if k != "jobs"})
    for j, v in res["work4_snapshot"].get("jobs", {}).items():
        print("   ", j, v)
    print("problems:", PROBLEMS)
    print("CUT3 CONTROLS PASS" if not PROBLEMS else "CUT3 CONTROLS FAIL")
    return 0 if not PROBLEMS else 1


if __name__ == "__main__":
    sys.exit(main())
