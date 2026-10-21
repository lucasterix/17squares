"""merge_pending.py -- (NEW) merge per-job certs/<job>.summary.json files left by a job whose
launcher was stopped into certs/<level>_summary.json (same flock protocol as sched.py/runjobs.py).
Only bookkeeping; the verifier recomputes everything from the certificate files."""
import fcntl, glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CERT = os.path.join(HERE, "certs")
for sp in sorted(glob.glob(os.path.join(CERT, "*.summary.json"))):
    r = json.load(open(sp))
    level = r["job"].split("_")[0]
    summ_path = os.path.join(CERT, f"{level}_summary.json")
    with open(summ_path + ".lock", "a") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        cur = {q["job"]: q for q in json.load(open(summ_path))} if os.path.exists(summ_path) else {}
        cur[r["job"]] = r
        tmp = summ_path + f".tmp{os.getpid()}"
        with open(tmp, "w") as fh:
            json.dump(sorted(cur.values(), key=lambda q: q["job"]), fh, indent=0)
        os.replace(tmp, summ_path)
        fcntl.flock(lk, fcntl.LOCK_UN)
    os.remove(sp)
    print("merged", r["job"], "open", len(r["open"]), r["secs"], "s")
