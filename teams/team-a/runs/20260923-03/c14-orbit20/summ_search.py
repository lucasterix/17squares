"""summ_search.py -- summary of the float discovery runs (HEURISTIC). Usage: python3 summ_search.py runs/*.jsonl"""
import json
import sys
V = 11689 / 2500
allrec = []
for p in sys.argv[1:]:
    recs = [json.loads(l) for l in open(p)]
    if recs and "feasible_float" not in recs[0]:
        continue          # pair-level files (search16t) have their own format
    ok = [r for r in recs if r["feasible_float"] and r["maxviol"] < 1e-9]
    best = min(ok, key=lambda r: r["L"]) if ok else None
    inpat = [r for r in ok if r["grid_holes"] == [[1, 1], [2, 2]] and not r["dup_cells"]]
    bp = min(inpat, key=lambda r: r["L"]) if inpat else None
    print("%-32s runs %3d  float-feasible %3d  best L %.7f  best L in pattern {(1,1),(2,2)} %s  (T tilts %s)" % (
        p.split("/")[-1], len(recs), len(ok), best["L"] if best else float("nan"),
        "%.7f" % bp["L"] if bp else "-", bp["T_tilts_deg"] if bp else "-"))
    for r in ok:
        r["_file"] = p
    allrec += ok
b = min(allrec, key=lambda r: r["L"])
print("OVERALL best L %.9f (%s run %d) T tilts %s holes %s; L - V = %.6f; any L <= V: %s" % (
    b["L"], b["_file"].split("/")[-1], b["run"], b["T_tilts_deg"], b["grid_holes"], b["L"] - V,
    any(r["L"] <= V for r in allrec)))
