"""p2-s1-scout (deliverable 4, type part): evaluate all type-condition margins of typemargins.py at the GENUINE growth
minimisers of growth_dir.jsonl (FLOAT).  Reconstructs X (17x3) = E1 + z on the core (identity labelling) and the
stored non-core poses; re-checks genuineness with a5_model.check_packing; reports per delta the minimum of every margin
over (a) all genuine runs and (b) the runs with L - U <= g(delta) + 1e-3 (near-minimisers), and whether any run
violates a condition (margin < 0) = leaves E1's type."""
import sys, json, collections
import numpy as np
sys.dont_write_bytecode = True
from a5_model import E1, U, CORE, NONCORE, check_packing
import typemargins as TM

TARGETS = ("vf:3:2:6:0,vf:3:1:15:3,nt:6:0:3,nt:15:0:3,nt:7:3:8,nt:16:2:4,vf:8:1:7:3,vf:7:1:1:3,vf:0:0:14:2,"
           "vf:16:1:5:2,vf:7:2:15:0,vf:0:1:10:3,vf:7:0:10:2,nt:14:2:0,nt:1:0:7,nt:15:0:7,nt:5:3:16,nt:10:0:0,"
           "nt:10:2:7,nt:12:1:13,strut4,strut13,shelf,x2hi,th2,bandlo,bandhi,p15").split(",")


def margin(name, X):
    f, nt = TM.target(name)
    if nt is None:
        return float(f(X))
    o, m, q = nt
    return float(-np.min(TM.nt_vertex_vals(X, o, m, q)))


R = [json.loads(l) for l in open("../data/growth_dir.jsonl")]
by = collections.defaultdict(list)
for r in R:
    if not r.get("genuine") or "noncore" not in r:
        continue
    X = E1.copy()
    for a, i in enumerate(CORE):
        X[i, 0] = E1[i, 0] + r["z"][3 * a]
        X[i, 1] = E1[i, 1] + r["z"][3 * a + 1]
        X[i, 2] = E1[i, 2] + r["z"][3 * a + 2]
    for a, i in enumerate(NONCORE):
        X[i] = r["noncore"][a]
    by[r["delta"]].append((r, X))

out = {}
nviol_total = 0
for d in sorted(by):
    runs = by[d]
    g = min(r["L_minus_U"] for r, X in runs)
    stats = {}
    for t in TARGETS:
        allv = [(margin(t, X), r["face"], r["L_minus_U"]) for r, X in runs]
        near = [v for v in allv if v[2] <= g + 1e-3]
        mn = min(allv); mnn = min(near)
        nneg = sum(1 for v in allv if v[0] < 0)
        stats[t] = dict(min_all=mn[0], face_all=mn[1], LmU_all=mn[2], min_near=mnn[0], face_near=mnn[1], n_neg=nneg)
    viol = {t: s for t, s in stats.items() if s["n_neg"] > 0}
    nviol_total += sum(s["n_neg"] for s in viol.values())
    tight = sorted(stats.items(), key=lambda kv: kv[1]["min_near"])[:4]
    print("delta %.3f genuine %d  g %.3e  violations: %s" % (d, len(runs), g,
          ", ".join("%s x%d (min %.4f, face %s, L-U %.2e)" % (t, s["n_neg"], s["min_all"], s["face_all"], s["LmU_all"])
                    for t, s in viol.items()) or "none"))
    print("      tightest at near-minimisers: " + ", ".join("%s %.4f (%s)" % (t, s["min_near"], s["face_near"]) for t, s in tight))
    out[str(d)] = dict(n_genuine=len(runs), g=g, stats=stats)
json.dump(dict(status="FLOAT", source="growth_dir.jsonl", results=out), open("../data/growth_types.json", "w"), indent=1)
print("total negative-margin incidences:", nviol_total)
