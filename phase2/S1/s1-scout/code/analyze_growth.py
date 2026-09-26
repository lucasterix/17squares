"""p2-s1-scout: summarise growth runs (FLOAT). Usage: analyze_growth.py <jsonl> [topk]"""
import sys, json, collections
import numpy as np

fn = sys.argv[1]
topk = int(sys.argv[2]) if len(sys.argv) > 2 else 6
R = [json.loads(l) for l in open(fn)]
by = collections.defaultdict(list)
for r in R:
    by[r["delta"]].append(r)
core_pairs_E1 = None
print("%-6s %5s %5s %12s %9s  %-8s %s" % ("delta", "runs", "gen", "min(L-U)", "ratio", "face", "saturated coords / lost core contacts"))
summary = {}
for d in sorted(by):
    rs = by[d]
    gen = [r for r in rs if r.get("genuine") and r.get("dz", 0) >= 0.98 * d]
    if not gen:
        print(d, len(rs), 0); continue
    gen.sort(key=lambda r: r["L_minus_U"])
    m = gen[0]
    # per-face best
    face_best = {}
    for r in gen:
        f = r["face"]
        if f not in face_best or r["L_minus_U"] < face_best[f]["L_minus_U"]:
            face_best[f] = r
    fb = sorted(face_best.values(), key=lambda r: r["L_minus_U"])
    lost = [p for p in m.get("type", {}).get("lost", []) if not set(p) & {2, 4, 9, 13}]
    print("%-6g %5d %5d %12.6e %9.5f  %-8s %s | lost core contacts %s new %s" % (
        d, len(rs), len(gen), m["L_minus_U"], m["L_minus_U"] / d, m["face"], " ".join(m["sat"][:6]), lost,
        m.get("type", {}).get("new")))
    for r in fb[1:topk]:
        lost = [p for p in r.get("type", {}).get("lost", []) if not set(p) & {2, 4, 9, 13}]
        print("%-6s %5s %5s %12.6e %9.5f  %-8s %s | lost %s" % ("", "", "", r["L_minus_U"], r["L_minus_U"] / d,
                                                          r["face"], " ".join(r["sat"][:6]), lost))
    neg = [r for r in gen if r["L_minus_U"] < 0]
    summary[d] = dict(runs=len(rs), genuine=len(gen), min_LmU=m["L_minus_U"], face=m["face"], sat=m["sat"],
                      z=m["z"], faces_sorted=[(r["face"], r["L_minus_U"]) for r in fb],
                      n_negative=len(neg))
json.dump(summary, open(fn.replace(".jsonl", "_summary.json"), "w"), indent=1)
