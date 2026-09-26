"""p2-s1-scout: failure radii of type conditions from typemargins.jsonl (FLOAT)."""
import json, collections, sys
R = [json.loads(l) for l in open("../data/typemargins.jsonl")]
by = collections.defaultdict(dict)
e1 = {}
for r in R:
    if r["min_value"] is None:
        continue
    by[r["target"]][r["delta"]] = (r["min_value"], r["dz"])
    e1[r["target"]] = r["E1_value"]
rows = []
for t, d in by.items():
    ds = sorted(d)
    prev = (0.0, e1[t])
    fail = None
    for x in ds:
        v = d[x][0]
        if v < 0:
            x0, v0 = prev
            fail = x0 + (x - x0) * v0 / (v0 - v)
            break
        prev = (x, v)
    if fail is None:
        # linear extrapolation from the last two grid points
        (xa, va), (xb, vb) = (ds[-2], d[ds[-2]][0]), (ds[-1], d[ds[-1]][0])
        slope = (vb - va) / (xb - xa)
        ext = xb - vb / slope if slope < 0 else float("inf")
        rows.append((ext, t, e1[t], d, "no failure <= %.2f; extrapolated crossing %.3f" % (ds[-1], ext)))
    else:
        rows.append((fail, t, e1[t], d, "FAILS at ~%.3f" % fail))
rows.sort()
out = []
for fr, t, v0, d, msg in rows:
    vals = " ".join("%.3g:%+.4f" % (x, d[x][0]) for x in sorted(d))
    print("%-14s E1 %.4f  %-45s | %s" % (t, v0, msg, vals))
    out.append(dict(target=t, E1=v0, failure_radius=fr, note=msg, values={str(x): d[x][0] for x in sorted(d)}))
json.dump(out, open("../data/typemargins_summary.json", "w"), indent=1)
