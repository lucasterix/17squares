"""boxstat.py -- information only: summary of per-box logs (certs_tile/*.boxlog.jsonl)."""
import collections
import glob
import json
import sys
for p in (sys.argv[1:] or sorted(glob.glob("certs_tile/*.boxlog.jsonl"))):
    c = collections.Counter()
    t = collections.Counter()
    for line in open(p):
        r = json.loads(line)
        k = (r["dep"], r["status"] + ("/pt:" + r["point"] if r.get("point") else ""))
        c[k] += 1
        t[k] += r["secs"]
    print(p.split("/")[-1].replace(".boxlog.jsonl", ""), "  ".join("d%d %s:%d(%.0fs)" % (k[0], k[1], c[k], t[k]) for k in sorted(c)))
