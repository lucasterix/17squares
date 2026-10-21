"""cost_profile.py -- INFORMATION ONLY: Farkas leaves per F-domain initial box of a job
(where the certification cost concentrates). Usage: cost_profile.py JOBNAME"""
import gzip, json, sys
from fractions import Fraction as F
job = sys.argv[1]; lv = job.split("_")[0]
r = {x["job"]: x for x in json.load(open(f"certs/{lv}_summary.json"))}[job]
ib = [[(F(a), F(b)) for a, b in x] for x in r["init_boxes"]]
N = len(ib[0])
def inside(l, b): return all(b[i][0] <= l[i][0] and l[i][1] <= b[i][1] for i in range(N))
def c(t):
    if "f" in t or "e" in t: return 1
    if "z" in t: return c(t["lo"]) + c(t["hi"])
    return sum(c(v) for v in t["c"].values())
cnt = [0] * len(ib); nb = [0] * len(ib)
for line in gzip.open(f"certs/{job}.jsonl.gz", "rt"):
    d = json.loads(line); box = [(F(a), F(b)) for a, b in d["box"]]
    for k, b in enumerate(ib):
        if inside(box, b): cnt[k] += c(d["tree"]); nb[k] += 1; break
op = [0] * len(ib)
for o in r["open"]:
    box = [(F(a), F(b)) for a, b in o[:N]]
    for k, b in enumerate(ib):
        if inside(box, b): op[k] += 1; break
for k in sorted(range(len(ib)), key=lambda k: -cnt[k])[:12]:
    print([f"[{float(a):.4f},{float(b):.4f}]" for a, b in ib[k]], "leaves", cnt[k], "boxes", nb[k], "open", op[k])
print("total", sum(cnt), "open leaves", sum(op))
