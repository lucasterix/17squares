#!/usr/bin/env python3
"""DISCOVERY helper: cluster failing boxes reported by ../wp_verify.py --failout into a
list of extra placements [cx, cy, tau] for wpdisc.js --extra.  Not part of any proof.
usage: python fail2extra.py FAIL.json OUT.json [--res 0.002] [--max 3000]"""
import json, argparse
ap = argparse.ArgumentParser()
ap.add_argument('fail'); ap.add_argument('out')
ap.add_argument('--res', type=float, default=0.002)
ap.add_argument('--max', type=int, default=3000)
a = ap.parse_args()
f = json.load(open(a.fail))
f.sort(key=lambda r: r[3])
best = {}
for cx, cy, t, w in f:
    k = (round(cx / a.res), round(cy / a.res), round(t / a.res))
    if k not in best:
        best[k] = [cx, cy, t, w]
out = sorted(best.values(), key=lambda r: r[3])[:a.max]
json.dump([[r[0], r[1], r[2]] for r in out], open(a.out, 'w'))
print(f"{len(f)} failing boxes -> {len(best)} clusters -> {len(out)} extra placements; min weight {out[0][3] if out else None}")
