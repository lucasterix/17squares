#!/usr/bin/env python3
"""O2 package check (not part of the original checker code): replays the receipt cross-check of the S8 session
(ad-hoc heredoc, 26 Sep 2026 16:05 CEST): our path-A minima and cell counts for all 2048 intervals versus
Kleddamag's Python receipt (compared inside run_a.py: match_min / match_cells), the three Node receipts and the
publication receipt. Exit 0 iff everything matches and 17*Gamma > M.
Usage (cwd = phase2/S8/s8-kleddamag): receipt_crosscheck.py out/pathA_full_T464002.jsonl"""
import json, sys

rows, hdr = [], None
for line in open(sys.argv[1]):
    d = json.loads(line)
    if d.get("kind") == "header":
        hdr = d
    elif d.get("kind") == "interval":
        rows.append(d)
M, bu = hdr["M"], hdr["budget_units"]
print("n", len(rows), "M", M, "budget_units", bu)
G = min(r["min"] for r in rows)
binding = [r["idx"] for r in rows if r["min"] == G]
print("Gamma", G, "binding", binding, "17G-M", 17 * G - M)
mm = sum(1 for r in rows if r.get("match_min"))
mc = sum(1 for r in rows if r.get("match_cells"))
print("match_min", mm, "match_cells", mc)
node = {}
for f in ["data/receipt_r464002-global-js-0.json", "data/receipt_r464002-global-js-1.json", "data/receipt_r464002-global-js-2.json"]:
    for r in json.load(open(f))["rows"]:
        node[r["interval"]] = (int(r["minimum_units"]), int(r["cells"]))
nm = sum(node[r["idx"]][0] == r["min"] for r in rows)
nc = sum(node[r["idx"]][1] == r["cells"] for r in rows)
print("node rows", len(node), "match node min", nm, "match node cells", nc)
pub = {r["interval"]: (r["minimum_units"], r["cells"]) for r in json.load(open("data/receipt_publication_python.json"))["rows"]}
mp = sum(pub[r["idx"]] == (r["min"], r["cells"]) for r in rows)
print("match publication", mp)
ok = (len(rows) == 2048 and M == bu == 16978369232 and G == 998727933 and binding == [1207] and 17 * G > M
      and mm == mc == nm == nc == mp == 2048 and len(node) == 2048)
print("CROSSCHECK OK" if ok else "CROSSCHECK FAILED")
sys.exit(0 if ok else 1)
