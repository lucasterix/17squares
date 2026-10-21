"""Per-file (sharded) replay driver for the Route III certificates (core-plus-x/cert2), written by
closeout/pin-route3 (DISCLOSED: this driver is new; the kernel is NOT).

Kernel: kernel_copy/xk.py and kernel_copy/xverify.py are byte-identical copies of the NON-AUTHOR adversary's files
xaudit-core-plus-x/xk.py and xaudit-core-plus-x/xverify.py at 7bac6d4 (sha256 checked at start against the pins
in xaudit-core-plus-x/out/checker_hashes.txt).  Every leaf decision is xverify.replay -> xk.kill, unchanged.
No producer (core-plus-x) code is imported or executed.

What this driver adds: it restricts the replay to the tasks stored in ONE task file (a shard), while loading all
task files of the directory for the U -> child-task link check (as xverify.main does), and it records, per task,
the adversary kernel's leaf count next to the producer's stored per-task kill count (sum of the producer's
'stats' dict, which counts the K leaves of that task's trace).  Global checks (domain, root boxes, tree
completeness over all shards) are done by pin_aggregate.py.

Usage (run from this directory):
  /opt/homebrew/bin/python3 pin_replay.py CERTDIR TASKFILE CKPT.jsonl [--procs P] [--alarm SEC]
Exit codes: 0 = shard complete and every task of the shard replayed without failure (for a JB certificate);
            3 = shard complete, control directory (jb false), see record; 2 = paused (re-run to resume);
            1 = some failure.
"""
import hashlib
import json
import os
import sys
import time
from multiprocessing import Pool

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "kernel_copy"))
PINS = {"xk.py": "baf007a297cfc7005ff4fd16564cb0a4fc9b88df0065f8262224213946bb0044",
        "xverify.py": "2af19f8878cfbf407b7e691ba8a9363cd57666536967bf2e2abb6f96b45c9a5d"}
for f, h in PINS.items():
    got = hashlib.sha256(open(os.path.join(HERE, "kernel_copy", f), "rb").read()).hexdigest()
    assert got == h, "kernel copy %s differs from the adversary pin" % f

import xk        # noqa: E402
import xverify   # noqa: E402


def sha256(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def main():
    cdir, tfile, ck = sys.argv[1], sys.argv[2], sys.argv[3]
    arg = lambda k, dflt: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else dflt
    procs = int(arg("--procs", "5"))
    start = time.time()
    stop_at = start + float(arg("--alarm", "1400"))
    dom = json.load(open(os.path.join(cdir, "domain.json")))
    r, jb = dom["r"], dom["jb"]
    xk.roots()
    tasks, owner = {}, {}
    for fn in sorted(os.listdir(cdir)):
        if fn.startswith("tasks_"):
            for line in open(os.path.join(cdir, fn)):
                line = line.strip()
                if line:
                    t = json.loads(line)
                    assert t["id"] not in tasks, "duplicate task id"
                    tasks[t["id"]] = t
                    owner[t["id"]] = fn
    fhash = sha256(os.path.join(cdir, tfile))
    mine = sorted(i for i in tasks if owner[i] == tfile)
    done = {}
    if os.path.exists(ck):
        for line in open(ck):
            try:
                o = json.loads(line)
            except ValueError:
                continue
            done[o["id"]] = o
    todo = []
    for i in mine:
        if i in done:
            continue
        t = tasks[i]
        links = [((tasks[c]["box1"], tasks[c]["box2"]) if c in tasks else None) for c in t["child_ids"]]
        todo.append((t, links))
    todo.sort(key=lambda z: -z[0].get("nodes", 0))
    paused = False
    with open(ck, "a") as fh, Pool(procs) as pool:
        for out in pool.imap_unordered(xverify.replay, [z for z in todo], chunksize=1):
            t = tasks[out["id"]]
            out["file"] = tfile
            out["producer_kills"] = sum(t["stats"].values())
            out["kills_match"] = out["kills"] == out["producer_kills"]
            out["missing_child_tasks"] = sum(1 for c in t["child_ids"] if c not in tasks)
            done[out["id"]] = out
            fh.write(json.dumps(out) + "\n")
            fh.flush()
            if time.time() > stop_at:
                pool.terminate()
                paused = True
                break
    missing = [i for i in mine if i not in done]
    rec = {"certdir": cdir, "file": tfile, "sha256": fhash, "r": r, "jb": jb, "tasks_in_file": len(mine),
           "replayed": len(mine) - len(missing), "wall_s_this_invocation": round(time.time() - start, 1),
           "procs": procs}
    if missing:
        rec["status"] = "PAUSED"
        print(json.dumps(rec))
        sys.exit(2)
    rs = [done[i] for i in mine]
    rec.update({"leaves": sum(o["kills"] for o in rs), "producer_leaves": sum(o["producer_kills"] for o in rs),
                "kill_count_mismatches": [o["id"] for o in rs if not o["kills_match"]][:10],
                "repairs": sum(o["repairs"] for o in rs), "failures": sum(o["nfails"] for o in rs),
                "incomplete": [o["id"] for o in rs if not o["complete"]][:10],
                "missing_child_tasks": sum(o["missing_child_tasks"] for o in rs),
                "kernel_cpu_s": round(sum(o["sec"] for o in rs), 1)})
    if jb:
        ok = (rec["failures"] == 0 and not rec["incomplete"] and rec["repairs"] == 0
              and not rec["kill_count_mismatches"] and rec["missing_child_tasks"] == 0)
        rec["status"] = "SHARD OK" if ok else "SHARD FAILED"
        code = 0 if ok else 1
    else:
        # control: every stored K leaf must be re-proved with JB off; the only failures allowed are the
        # U leaves whose child task was never produced (the producer's search paused), one failure each.
        ok = (rec["repairs"] == 0 and not rec["kill_count_mismatches"]
              and rec["failures"] == rec["missing_child_tasks"]
              and all(set(f for f in o["fails"]) <= {"U mismatch with child task record"} for o in rs))
        rec["status"] = "CONTROL SHARD: kills re-proved, open leaves %d" % rec["missing_child_tasks"] if ok \
            else "CONTROL SHARD UNEXPECTED"
        code = 3 if ok else 1
    print(json.dumps(rec))
    sys.exit(code)


if __name__ == "__main__":
    main()
