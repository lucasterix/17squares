"""setup_links.py -- shard mov-a (NEW helper, not producer code).
Hard-links the msingles certificates of si 30 and 138 from c14-merge/certs (commit cbdaffe),
checks every linked file's sha256 against c14-merge/MERGED_CERT_MANIFEST.json, and writes a
NEW certs/msingles_summary.json holding exactly the merged records of these two structures
(record content unchanged). Summaries are NOT hard links: the driver/verifier rewrite them."""
import hashlib, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MERGE = os.path.normpath(os.path.join(HERE, "../../../20260923-01/c14-merge"))
MINE = (30, 138)
man = json.load(open(os.path.join(MERGE, "MERGED_CERT_MANIFEST.json")))["dirs"]["certs"]["files"]
src = os.path.join(MERGE, "certs")
out = os.path.join(HERE, "certs")
os.makedirs(out, exist_ok=True)
pat = re.compile(r"^msingles_(\d+)_.*\.jsonl\.gz$")
n = 0
lines = []
for f in sorted(os.listdir(src)):
    m = pat.match(f)
    if not m or int(m.group(1)) not in MINE:
        continue
    h = hashlib.sha256(open(os.path.join(src, f), "rb").read()).hexdigest()
    assert man[f]["sha256"] == h, ("manifest mismatch", f)
    dst = os.path.join(out, f)
    if not os.path.exists(dst):
        os.link(os.path.join(src, f), dst)
    assert os.stat(dst).st_ino == os.stat(os.path.join(src, f)).st_ino
    lines.append(f"{h}  certs/{f}")
    n += 1
summ = json.load(open(os.path.join(src, "msingles_summary.json")))
h = hashlib.sha256(open(os.path.join(src, "msingles_summary.json"), "rb").read()).hexdigest()
assert man["msingles_summary.json"]["sha256"] == h
mine = [r for r in summ if r["si"] in MINE]
names = {r["job"] + ".jsonl.gz" for r in mine}
assert names == {l.split("certs/")[1] for l in lines}, "summary/file mismatch"
with open(os.path.join(out, "msingles_summary.json"), "w") as fh:
    json.dump(sorted(mine, key=lambda r: r["job"]), fh, indent=0)
with open(os.path.join(HERE, "LINKED_SHA256.txt"), "w") as fh:
    fh.write("\n".join(lines) + "\n")
print("linked", n, "files; summary records", len(mine), "; source msingles_summary sha256", h)
