"""closure_info.py -- INFORMATION ONLY (summaries, not certificates): how many of the
c14-merge open multisets of this shard are hit by a sub-pair/triple complete for all signs,
split into decoupled-only and with-coupled."""
import json, os, sys, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from openstat import code, SIS
om = json.load(open(os.path.join(HERE, "../../../20260923-01/c14-merge/OPEN_SET.json")))
def closed(si, m, levels2, levels3):
    for rs in [(m[a], m[b]) for a, b in ((0, 1), (0, 2), (1, 2))] + [tuple(m)]:
        lv = levels2 if len(rs) == 2 else levels3
        if all(any(code(l, si, rs, sg) in "Cs" for l in lv) for sg in itertools.product((1, -1), repeat=len(rs))):
            return True
    return False
for e in om["moving"]:
    si = e["si"]
    if si not in SIS:
        continue
    ms = [[tuple(r) for r in m] for m in e["open_multisets"]]
    dec = [m for m in ms if not closed(si, m, ("mpairs",), ("mtriples",))]
    cou = [m for m in ms if not closed(si, m, ("mpairs", "mcpairs"), ("mtriples", "mctriples"))]
    print(f"si {si}: open at merge {len(ms)}; still open decoupled-only {len(dec)}; with coupled {len(cou)}")
