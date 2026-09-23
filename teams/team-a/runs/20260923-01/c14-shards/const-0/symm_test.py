"""symm_test.py -- shard const-0 test harness (information only): derive a job with
c14x_symm.py into a scratch directory and check it with the byte-identical verifier's
verify_job (the same function c14x_verify.py main uses)."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_verify as VV
out = sys.argv[1]
level, src, mp, perm = sys.argv[2:6]
env = dict(os.environ, C14X_SYMM_OUTDIR=out)
r = subprocess.run([sys.executable, os.path.join(HERE, "c14x_symm.py"), level, src, mp, perm], env=env,
                   capture_output=True, text=True)
print(r.stdout.strip(), r.stderr.strip()[-500:])
dst = r.stdout.split()[1]
js = json.load(open(os.path.join(out, dst + ".summary.json")))
# F-domains from the (hard-linked) singles summary, recomputed by the verifier's own rules
VV._winit("")
ss = {x["job"]: x for x in json.load(open(os.path.join(HERE, "certs", "singles_summary.json")))}
need = {}
for q, rg in enumerate(js["regions"]):
    for x in ss.values():
        if x["si"] == js["si"] and x["regions"][0] == rg and x["signs"][0] == js["signs"][q]:
            need[(js["si"], tuple(rg), js["signs"][q])] = sorted(tuple((VV.Q(b[0][0]), VV.Q(b[0][1]))) for b in x["open"])
# copy the job into a scratch cert dir view: verify_job reads cdir/<job>.jsonl.gz
name, rec, err, _ = VV.verify_job((out, "pairs" if level == "pairs" else level, js, need))
print(name, "ERR" if err else "OK", err or {k: rec[k] for k in ("boxes", "leaves", "complete", "checked")})
