"""shard_summary.py (moving-0): per-structure closure for this shard FROM THE VERIFIER OUTPUT
certs/verify.json only (jobs the verifier checked), plus counts of incomplete pair jobs."""
import collections, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
S = [0,4,12,14,21,28,34,49,51,69,110,113,121,131,134,136,141,145,150,152,156,160,162,163,170,176,179,184,185,187,188,189]
v = json.load(open(os.path.join(HERE, "certs", "verify.json")))
prod = {c["si"]: len(c["open_multisets"]) for c in json.load(open(os.path.join(HERE, "../../c14-struct-decide/certs/verify.json")))["closure_moving"]}
cm = {c["si"]: c for c in v["closure_moving"]}
jobs = v["jobs"]
print("verifier failures:", len(v["fail"]))
closed = []
for si in S:
    c = cm[si]
    js = [(n, j) for n, j in jobs.items() if j["si"] == si and n.startswith("m")]
    comp = collections.Counter(n.split("_")[0] + (":complete" if j["complete"] else ":incomplete") for n, j in js)
    leaves = sum(j["leaves"] for n, j in js)
    no = len(c["open_multisets"])
    if no == 0:
        closed.append(si)
    print(si, c["holes"], "open multisets", prod[si], "->", no, dict(comp), "leaves", leaves)
print("closed:", len(closed), closed)
print("open:", [si for si in S if si not in closed])
