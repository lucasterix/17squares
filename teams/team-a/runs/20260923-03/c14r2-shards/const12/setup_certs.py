"""setup_certs.py (shard c14r2 const12, NEW): check the hard-linked si-12 singles against
MERGED_CERT_MANIFEST.json (cbdaffe) and write certs/singles_summary.json restricted to si 12
(a NEW file built from the merged singles_summary.json records, unchanged)."""
import hashlib, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.path.join(HERE, "../../../20260923-01/c14-merge")
man = json.load(open(os.path.join(M, "MERGED_CERT_MANIFEST.json")))["dirs"]["certs"]["files"]
out = []
for f in sorted(os.listdir(os.path.join(HERE, "certs"))):
    if not f.startswith("singles_12_"):
        continue
    p = os.path.join(HERE, "certs", f)
    h = hashlib.sha256(open(p, "rb").read()).hexdigest()
    ok = h == man[f]["sha256"] and os.stat(p).st_nlink > 1
    out.append((f, h, os.stat(p).st_nlink, ok))
    assert ok, f
ss = json.load(open(os.path.join(M, "certs", "singles_summary.json")))
mine = [r for r in ss if r["si"] == 12 and r["job"].startswith("singles_12_")]
assert len(mine) == 18
dst = os.path.join(HERE, "certs", "singles_summary.json")
if not os.path.exists(dst):
    with open(dst, "w") as fh:
        json.dump(mine, fh, indent=0)
with open(os.path.join(HERE, "HARDLINKS_SHA256.txt"), "w") as fh:
    for f, h, n, ok in out:
        fh.write(f"{h}  {f}  links={n}  manifest_match={ok}\n")
print("hard links", len(out), "all match manifest; singles_summary si12 records", len(mine))
