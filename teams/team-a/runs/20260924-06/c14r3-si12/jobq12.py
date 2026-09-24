"""jobq12.py -- copy of jobq.py (c14-orbit20-2) with two disclosed changes by c14r3-si12: the structure index si
is read from the job (default 12) instead of the literal 20, and the aa pairs default to the 13 diagonal-neighbour
core pairs of si 12 (env O12_AA_PAIRS overrides).  Original docstring:
jobq.py -- NEW (c14-orbit20-2): sequential job queue over o20_tile.py (producer side).
Runs the listed jobs one after the other, each for at most SECS seconds per pass (o20_tile.py is
resumable), repeating passes until every job has had a complete run or PASSES passes are done.
Usage: python3 jobq.py JOBS.json SECS PASSES [TAG]
JOBS.json: list of {"name", "cells", "signs", "sym01"(opt)} or the jobs_cross.json orbit format
(then the orbit representatives are used).  Status: out/jobq_<TAG>.json; logs out/jobq_<TAG>.log."""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
AA12 = "00:11,02:11,02:13,10:21,11:20,11:22,13:22,20:31,21:30,21:32,22:31,22:33,23:32"
ENV = dict(os.environ, C14X_STRONG=os.environ.get("O20_STRONG", "wl,aa,ta"),
           C14X_AA_PAIRS=os.environ.get("O12_AA_PAIRS", AA12))
jobs = json.load(open(sys.argv[1]))
if jobs and "rep" in jobs[0]:
    jobs = [dict(o["rep"], init=32, depth=4) for o in jobs]
secs, passes = int(sys.argv[2]), int(sys.argv[3])
tag = sys.argv[4] if len(sys.argv) > 4 else os.path.basename(sys.argv[1]).split(".")[0]
spath = os.path.join(HERE, "out", f"jobq_{tag}.json")
status = json.load(open(spath)) if os.path.exists(spath) else {}
log = open(os.path.join(HERE, "out", f"jobq_{tag}.log"), "a")
for p in range(passes):
    todo = [j for j in jobs if not status.get(j["name"], {}).get("ran_complete")]
    if not todo:
        break
    for j in todo:
        sg = ",".join(str(s) for s in j["signs"])
        cmd = [sys.executable, "o20_tile.py", j["name"], str(j.get("si", 12)), ",".join(j["cells"]), sg, "--init", str(j.get("init", 4)), "--depth", str(j.get("depth", 10)),
               "--maxnodes", "40000", "--secs", str(secs), "--boxsecs", "150", "--box-first"]
        if j.get("sym01"):
            cmd.append("--sym01")
        if j.get("half"):
            cmd.append("--half")
        if j.get("region"):
            cmd += ["--region", ",".join(str(x) for x in j["region"])]
        if j.get("min_dep"):
            cmd += ["--min-dep", str(j["min_dep"])]
        if j.get("no_point"):
            cmd.append("--no-point")
        if j.get("seed"):
            cmd += ["--seed", ",".join(j["seed"])]
        t0 = time.time()
        r = subprocess.run(cmd, cwd=os.path.join(HERE, "c14x"), env=ENV, capture_output=True, text=True)
        last = (r.stdout.strip().splitlines() or [""])[-1]
        st = status.setdefault(j["name"], {"passes": 0, "secs": 0})
        st["passes"] += 1
        st["secs"] += round(time.time() - t0)
        st["last"] = last
        st["ran_complete"] = "PASS-COMPLETE-RUN" in last
        if r.returncode != 0:
            st["error"] = r.stderr[-2000:]
        log.write(time.strftime("%H:%M:%S") + f" pass {p} {j['name']} rc {r.returncode} {last}\n")
        log.flush()
        json.dump(status, open(spath, "w"), indent=1)
print("jobq done", tag)
