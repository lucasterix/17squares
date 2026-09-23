"""Summarise xsearch.py runs (floats; HEURISTIC). Usage: /opt/homebrew/bin/python3 xsumm.py runs/*.jsonl"""
import json, sys
V = 11689 / 2500
H = 4 + 2 ** -0.5
tot = {"starts": 0, "feasible": 0, "leV": 0, "below4h": 0}
best_all = None
print("%-26s %6s %8s %12s %12s %6s %6s  %s" % ("family", "starts", "feasible", "best L", "L-(4+1/r2)", "L<=V", "L<4+h", "exc tilts at best (deg)"))
for f in sys.argv[1:]:
    R = [json.loads(l) for l in open(f)]
    F = [r for r in R if r.get("L") is not None]
    b = min(F, key=lambda r: r["L"]) if F else None
    leV = sum(1 for r in F if r["L"] <= V)
    b4 = sum(1 for r in F if r["L"] < H - 1e-7)
    name = f.split("/")[-1].replace(".jsonl", "")
    print("%-26s %6d %8d %12s %12s %6d %6d  %s" % (name, len(R), len(F), "%.7f" % b["L"] if b else "-",
          "%+.2e" % (b["L"] - H) if b else "-", leV, b4, b["exc_tilts_deg"] if b else "-"))
    tot["starts"] += len(R); tot["feasible"] += len(F); tot["leV"] += leV; tot["below4h"] += b4
    if b and (best_all is None or b["L"] < best_all["L"]):
        best_all = b
print("TOTAL", tot, "best", None if best_all is None else (best_all["fam"], best_all["seed"], "%.8f" % best_all["L"], best_all["exc_tilts_deg"]))
