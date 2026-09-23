"""setup_certs.py -- hard-link this shard's inputs from the merged certificate set
(c14-merge/certs at cbdaffe) and write FILTERED summaries (records copied verbatim,
restricted to this shard's structures).  Never writes into c14-merge/."""
import json, os, sys, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, "../../../20260923-01/c14-merge/certs"))
DST = os.path.join(HERE, "certs")
SIS = [8, 111, 112, 120, 123, 155, 186]
man = json.load(open(os.path.join(SRC, "..", "MERGED_CERT_MANIFEST.json")))
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()
out = []
for lev in ("msingles", "mpairs", "mcpairs", "mtriples", "mctriples"):
    sp = os.path.join(SRC, f"{lev}_summary.json")
    if not os.path.exists(sp):
        continue
    recs = [r for r in json.load(open(sp)) if r["si"] in SIS]
    for r in recs:
        f = r["job"] + ".jsonl.gz"
        s = os.path.join(SRC, f)
        if os.path.exists(s):
            d = os.path.join(DST, f)
            if not os.path.exists(d):
                os.link(s, d)
            out.append(f)
    with open(os.path.join(DST, f"{lev}_summary.json"), "w") as fh:
        json.dump(sorted(recs, key=lambda r: r["job"]), fh, indent=0)
    print(lev, "records", len(recs))
print("linked", len(out))
