"""prep_rerun.py LEVEL SEL.json -- remove INCOMPLETE records of the selected jobs from this
shard's own certs/<LEVEL>_summary.json and unlink their local certificate files (a hard
link is only unlinked here; the source file in c14-merge/ is untouched), so that the
driver re-runs them.  Complete records are never touched.  Appends to rerun_log.txt."""
import json, os, sys, itertools, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from c14x_run import job_name
lev, selp = sys.argv[1], sys.argv[2]
sp = os.path.join(HERE, "certs", lev + "_summary.json")
recs = {r["job"]: r for r in json.load(open(sp))} if os.path.exists(sp) else {}
sel = json.load(open(selp))
removed = []
for si, rs in sel:
    rs = tuple(tuple(r) for r in rs)
    for sg in itertools.product((1, -1), repeat=len(rs)):
        nm = job_name(lev, si, rs, sg)
        if nm in recs and recs[nm]["open"]:
            del recs[nm]
            f = os.path.join(HERE, "certs", nm + ".jsonl.gz")
            if os.path.exists(f):
                os.remove(f)
            removed.append(nm)
with open(sp, "w") as fh:
    json.dump(sorted(recs.values(), key=lambda r: r["job"]), fh, indent=0)
with open(os.path.join(HERE, "rerun_log.txt"), "a") as fh:
    fh.write(time.strftime("%Y-%m-%d %H:%M:%S") + f" {lev} removed incomplete records: {removed}\n")
print("removed", removed)
