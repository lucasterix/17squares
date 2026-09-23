"""xa_edge_extend.py -- auditor's by-product: extend the edge-weight certificate beyond 11.18 deg
with the auditor's own certificate (xa_area.certify, tighter rotation erosion (1-eps)/2, full
period domain).  Intervals [11.18 + 0.02 j, 11.20 + 0.02 j], j = 0..11, target 7501/10000; the
contiguous certified prefix starting at 11.18 is reported.  Together with xa_area_edge.json
(1/64 rad .. 11.18, all re-certified) it gives: mu_W >= 7501/10000 on (1/64 rad, theta], hence
every R-C packing has t1 > theta.
Replay: /opt/homebrew/bin/python3 xa_edge_extend.py  -> XA_EDGE_EXTEND PASS (theta printed)
"""
import json
import os
import sys
from fractions import Fraction as F
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from xa_area import certify  # noqa: E402


def job(j):
    lo = F("11.18") + F(2, 100) * j
    hi = lo + F(2, 100)
    r = certify(str(lo), str(hi), F(7501, 10000), "edge", max_depth=9)
    return j, r


def main():
    base = json.load(open(os.path.join(HERE, "xa_area_edge.json")))
    assert base["all_ok"] and F(base["results"][-1]["hi"]) == F("11.18")
    with Pool(6) as pool:
        res = dict(pool.map(job, range(12)))
    theta = F("11.18")
    out = []
    for j in range(12):
        r = res[j]
        out.append({k: r[k] for k in ("ok", "lo", "hi", "evals") if k in r} | ({"fail_lb_mu": r["fail_lb_mu"]} if not r["ok"] else {}))
        print(r["lo"], r["hi"], r["ok"], r["evals"], r.get("fail_lb_mu", ""), flush=True)
    for j in range(12):
        if res[j]["ok"]:
            theta = F(res[j]["hi"])
        else:
            break
    json.dump({"target": "7501/10000", "weight": "edge (13/10, 2/5, 13/10)", "intervals": out,
               "certified_up_to_deg": str(theta)}, open(os.path.join(HERE, "xa_edge_extend.json"), "w"), indent=0)
    print("certified contiguously up to", theta, "=", float(theta))
    print("XA_EDGE_EXTEND PASS")


if __name__ == "__main__":
    main()
