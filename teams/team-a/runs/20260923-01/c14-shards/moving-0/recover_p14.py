"""recover_p14.py (moving-0, data recovery, disclosed): two queue runners ran concurrently
13:55-14:16 and the p13 driver's rewrites of certs/mpairs_summary.json dropped the index
records of the p14 jobs.  For every p14 job that the p14 log reports COMPLETE (open 0) and
whose certificate file exists, rebuild its index record exactly as c14x_run.run_job would:
regions/signs from the job name, init 4, depth 12, init_boxes = product of the single jobs'
open leaves (c14x_run.fleaves), boxes and farkas_leaves counted from the file, secs from the log.
The verifier re-derives and checks every one of these facts; the record is only an index."""
import gzip, itertools, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_run as R
import c14x_tile as TT
sts = TT.load_patterns()
summ_path = os.path.join(R.CERT, "mpairs_summary.json")
summ = json.load(open(summ_path))
have = {r["job"] for r in summ}
code = {}
for si in (136, 185):
    for c in R.elabeled_regions(sts[si]):
        code[(si, R.reg_code(c))] = c
def cnt(t):
    if "f" in t or "e" in t:
        return 1
    if "z" in t:
        return cnt(t["lo"]) + cnt(t["hi"])
    return sum(cnt(c) for c in t["c"].values())
added = []
for line in open(os.path.join(HERE, "run_p14_cover.log")):
    w = line.split()
    if not w or not w[0].startswith("mpairs_") or w[6] != "0":
        continue
    name = w[0]
    if name in have:
        continue
    _, sis, regs, sg = name.split("_")
    si = int(sis)
    rs = tuple(code[(si, x)] for x in regs.split("-"))
    signs = tuple(1 if ch == "p" else -1 for ch in sg)
    assert R.job_name("mpairs", si, rs, signs) == name
    fl = [R.fleaves("m", si, rs[q], signs[q]) for q in range(2)]
    ib = [list(p) for p in itertools.product(*fl)]
    boxes = leaves = 0
    with gzip.open(os.path.join(R.CERT, name + ".jsonl.gz"), "rt") as fh:
        for l in fh:
            rec = json.loads(l)
            boxes += 1
            leaves += cnt(rec["tree"])
    assert boxes == int(w[2]) and leaves == int(w[4]), (name, boxes, leaves)
    added.append({"job": name, "si": si, "regions": [list(r) for r in rs], "signs": list(signs),
                  "init": 4, "depth": 12, "boxes": boxes, "farkas_leaves": leaves, "open": [],
                  "secs": float(w[7]), "init_boxes": ib, "labels": True, "recovered": True})
summ = sorted(summ + added, key=lambda r: r["job"])
with open(summ_path, "w") as fh:
    json.dump(summ, fh, indent=0)
print("recovered", len(added), "records; summary now", len(summ))
