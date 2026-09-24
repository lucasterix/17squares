"""aud_controls.py -- c14-cut3-audit (NON-AUTHOR), Team A run 20260924-07.  Own control code.

(1) E1 (archive/legacy_workspace/candidate_data.json; 60-digit decimals read as EXACT rationals):
    L < V; per square the unsigned tilt test t > 1/64 via tan t = min(|c|,|s|)/max(|c|,|s|) against the
    exact enclosure 1/64 < tan(1/64) < 1/64 + (1/64)^3/3 * 1.01 (undecided in between); widths
    w = (|c|+|s|)/sqrt(c^2+s^2) compared with 21/20 and 5479/5000 by squaring (exact).
    Consistency: #(t > 1/64) == 3 would put E1 into C14; it must not be excluded by anything here.
(2) The 23 exact relaxation witnesses (file list taken from the producer's cut3_controls.json AND
    independently re-listed by globbing the witness directories): each witness m-vector must lie strictly
    inside the true cut domain for its N (r3 < m_i < sqrt2-1, #(m_i > r2) >= N-1).
Stdlib only.  Usage (worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-07/c14-cut3-audit/aud_controls.py
"""
import glob
import json
import os
from fractions import Fraction as Q

ROOT = os.getcwd()
HERE = os.path.dirname(os.path.abspath(__file__))
V = Q(11689, 2500)
R3 = Q(110276394, 2 ** 32)
R2 = Q(54310919, 2 ** 30)
FAILS = []


def e1():
    d = json.load(open(os.path.join(ROOT, "archive/legacy_workspace/candidate_data.json")))
    L = Q(d["L"])
    out = {"L_lt_V": L < V, "n": len(d["squares"])}
    x = Q(1, 64)
    tan_lo, tan_hi = x, x + x ** 3 / 3 * Q(101, 100)   # tan x = x + x^3/3 + 2x^5/15 + ..., x = 1/64
    big = small = und = 0
    w1 = w0 = 0
    tilts = []
    for s in d["squares"]:
        c, sn = abs(Q(s["cos"])), abs(Q(s["sin"]))
        r = min(c, sn) / max(c, sn)
        if r > tan_hi:
            big += 1
        elif r < tan_lo:
            small += 1
        else:
            und += 1
        n2 = c * c + sn * sn
        if (c + sn) ** 2 > Q(21, 20) ** 2 * n2:
            w1 += 1
        if (c + sn) ** 2 > Q(5479, 5000) ** 2 * n2:
            w0 += 1
        tilts.append(float(r))
    out.update({"tilts_gt_1_64": big, "tilts_lt_1_64": small, "undecided": und,
                "widths_gt_21_20": w1, "widths_gt_5479_5000": w0, "in_C14": big == 3 and und == 0,
                "tan_t_display": sorted(round(t, 6) for t in tilts)})
    if not out["L_lt_V"] or und or out["in_C14"]:
        FAILS.append("E1 control")
    if w1 < 3 or w0 < 2:
        FAILS.append("E1 violates H16W105/H16-R3 counts (would be a contradiction)")
    return out


def in_cut_strict(m):
    n = len(m)
    return (all(v > R3 for v in m) and all(v * v + 2 * v - 1 < 0 for v in m)
            and sum(1 for v in m if v > R2) >= max(0, n - 1))


def witnesses():
    prod = json.load(open(os.path.join(ROOT, "teams/team-a/runs/20260924-07/c14-cut3/cut3_controls.json")))
    listed = sorted(w["file"] for w in prod["witnesses"])
    mine = sorted(os.path.relpath(p, ROOT) for p in
                  glob.glob(os.path.join(ROOT, "teams/team-a/runs/20260923-03/c14r2-shards/*/witness/*.json"))
                  + glob.glob(os.path.join(ROOT, "teams/team-a/runs/20260923-01/c14-shards/*/witness/*.json")))
    rows = []
    for p in mine:
        try:
            w = json.load(open(os.path.join(ROOT, p)))
        except Exception as e:            # noqa: BLE001
            rows.append({"file": p, "error": str(e)})
            continue
        if not isinstance(w, dict) or "m" not in w:
            rows.append({"file": p, "skipped": "no m field"})
            continue
        m = [Q(v) for v in w["m"]]
        ok = in_cut_strict(m)
        rows.append({"file": p, "N": len(m), "m_approx": [round(float(v), 6) for v in m],
                     "strictly_in_true_cut": ok, "listed_by_producer": p in listed})
        if not ok:
            FAILS.append("witness outside cut: " + p)
    used = [r for r in rows if "N" in r]
    return {"producer_listed": len(listed), "globbed_with_m": len(used),
            "globbed_equals_listed": sorted(r["file"] for r in used) == listed,
            "all_strictly_in_cut": all(r["strictly_in_true_cut"] for r in used), "rows": rows}


def main():
    res = {"E1": e1(), "witnesses": witnesses(), "fails": FAILS}
    json.dump(res, open(os.path.join(HERE, "aud_controls.json"), "w"), indent=1)
    print("E1:", {k: v for k, v in res["E1"].items() if k != "tan_t_display"})
    print("E1 tan t (display):", res["E1"]["tan_t_display"])
    wv = res["witnesses"]
    print("witnesses: producer listed", wv["producer_listed"], "globbed", wv["globbed_with_m"],
          "equal", wv["globbed_equals_listed"], "all strictly in cut", wv["all_strictly_in_cut"])
    for r in wv["rows"]:
        if "N" not in r:
            print("  non-witness file:", r)
    print("fails:", FAILS)
    print("AUD CONTROLS PASS" if not FAILS else "AUD CONTROLS FAIL")


if __name__ == "__main__":
    main()
