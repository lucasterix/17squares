"""setup_summaries.py (mov-d shard, information only): writes certs/msingles_summary.json and
certs/mpairs_summary.json as FILTERED COPIES (records with si in {4,136}) of the merged
summaries at c14-merge/certs (commit cbdaffe), and checks every hard-linked certificate file
against c14-merge/MERGED_CERT_MANIFEST.json."""
import hashlib, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.path.join(HERE, "../../../20260923-01/c14-merge")
S = (4, 136)
man = json.load(open(os.path.join(M, "MERGED_CERT_MANIFEST.json")))
mp = man["dirs"]["certs"]["files"]
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
bad = 0; n = 0
for f in sorted(os.listdir(os.path.join(HERE, "certs"))):
    if not f.endswith(".jsonl.gz"): continue
    ent = mp[f]
    want = ent if isinstance(ent, str) else ent.get("sha256")
    got = sha(os.path.join(HERE, "certs", f))
    n += 1
    if got != want: bad += 1; print("HASH MISMATCH", f)
print("linked files checked", n, "mismatches", bad)
for lv in ("msingles", "mpairs"):
    src = os.path.join(M, "certs", lv + "_summary.json")
    d = json.load(open(src))
    sel = [r for r in d if r["si"] in S]
    out = os.path.join(HERE, "certs", lv + "_summary.json")
    if os.path.exists(out):
        print("exists, not overwritten:", out); continue
    with open(out, "w") as fh:
        json.dump(sorted(sel, key=lambda r: r["job"]), fh, indent=0)
    print(lv, "records", len(sel), "source sha256", sha(src)[:16])
