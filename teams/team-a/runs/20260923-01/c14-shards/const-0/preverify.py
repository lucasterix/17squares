"""preverify.py -- early check (information only; the final evidence is the full
c14x_verify.py run): verify listed jobs of certs/ with the byte-identical verifier's
verify_job, reading each job's record from certs/<job>.summary.json, symm_staged/ or the
merged <level>_summary.json.  Usage: python3 preverify.py JOB [JOB ...]"""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_verify as VV
C = os.path.join(HERE, "certs")
VV._winit("")
ss = json.load(open(os.path.join(C, "singles_summary.json")))
recs = {}
for f in glob.glob(os.path.join(C, "*_summary.json")):
    for r in json.load(open(f)):
        recs[r["job"]] = r
for f in glob.glob(os.path.join(C, "*.summary.json")) + glob.glob(os.path.join(HERE, "symm_staged", "*.summary.json")):
    r = json.load(open(f)); recs[r["job"]] = r
for job in sys.argv[1:]:
    js = recs[job]
    need = {}
    for q, rg in enumerate(js["regions"]):
        for x in ss:
            if x["si"] == js["si"] and x["regions"][0] == rg and x["signs"][0] == js["signs"][q]:
                need[(js["si"], tuple(rg), js["signs"][q])] = sorted(tuple((VV.Q(b[0][0]), VV.Q(b[0][1]))) for b in x["open"])
    base = job.split("_")[0]
    name, rec, err, _ = VV.verify_job((C, base, js, need))
    print(name, "FAIL " + err if err else f"OK complete={rec['complete']} leaves={rec['leaves']} boxes={rec['boxes']}", flush=True)
