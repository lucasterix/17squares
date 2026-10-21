"""Close-out replay runner (reproducibility only). Run from the worktree root:
   /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/closeout/replay-adv/run_replay.py
Runs each checker under perl alarm 1500, records exit, wall time, last lines, and sha256 of
its output files before/after and versus the blob at commit 8a8f82d. Writes replay_log.json here."""
import hashlib, json, os, subprocess, time, shutil
from concurrent.futures import ThreadPoolExecutor
ROOT = os.getcwd()
HERE = os.path.dirname(os.path.abspath(__file__))
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
RUN = "teams/team-a/runs/20260923-01/"
JOBS = [
 ("adversary-struct", "check_W.py", ["check_W.json"]),
 ("adversary-struct", "check_W4_K_G.py", ["check_W4_K_G.json"]),
 ("adversary-struct", "replay_witnesses.py", ["replay_witnesses.json"]),
 ("adversary-struct", "e1_control_audit.py", ["e1_control_audit.json"]),
 ("adversary-rp4o1", "o1_audit_certificate.py", ["o1_audit_certificate.json"]),
 ("adversary-rp4o1", "o1_exact_geometry_search.py", ["o1_exact_geometry_search.json"]),
]
def sha(p):
    try: return hashlib.sha256(open(p, "rb").read()).hexdigest()
    except FileNotFoundError: return None
def blobsha(rel):
    r = subprocess.run([GIT, "-C", ROOT, "show", "8a8f82d:" + rel], capture_output=True)
    return hashlib.sha256(r.stdout).hexdigest() if r.returncode == 0 else None
def job(j):
    d, s, outs = j
    rels = [RUN + d + "/" + o for o in outs]
    before = {r: sha(r) for r in rels}
    commit = {r: blobsha(r) for r in rels}
    script_rel = RUN + d + "/" + s
    cmd = ["perl", "-e", "alarm shift; exec @ARGV", "1500", "/opt/homebrew/bin/python3", "-B", script_rel]
    t0 = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    dt = time.time() - t0
    after = {r: sha(r) for r in rels}
    return {"directory": d, "script": s, "command": " ".join(cmd[:3]).replace("alarm shift; exec @ARGV", "'alarm shift; exec @ARGV'") + " 1500 /opt/homebrew/bin/python3 -B " + script_rel,
            "cwd": "worktree root", "exit": p.returncode, "seconds": round(dt, 1),
            "stdout_tail": p.stdout.splitlines()[-6:], "stderr_tail": p.stderr.splitlines()[-8:],
            "sha_commit": commit, "sha_before": before, "sha_after": after,
            "identical": all(after[r] == before[r] == commit[r] for r in rels)}
with ThreadPoolExecutor(6) as ex:
    res = list(ex.map(job, JOBS))
json.dump(res, open(os.path.join(HERE, "replay_log.json"), "w"), indent=1)
for r in res:
    print(r["directory"], r["script"], "exit", r["exit"], "sec", r["seconds"], "identical", r["identical"])
    for l in r["stdout_tail"][-2:]: print("   |", l)
    for l in r["stderr_tail"][-3:]: print("   !", l)
