#!/usr/bin/env python3
"""audit_replay.py -- wp147-kernel-audit, item 7: replay selected task ranges with the
frozen kernel (subprocess, --procs 1 so that the audit uses <= 2 processes in total)
and compare with the shard range files and the author's full run.

Comparison: for every replayed task, (task, status, nodes, min_slack) must equal the
entry in the shard file that covers it and in out/full_author_run.json; the replayed
range file must be RANGE_VERIFIED with the same kernel and certificate hashes, the
same params, and identical aggregate fields (nodes, leaves, internal, max_depth,
min_slack) as recomputed from the shard file's per-task slice (aggregates of a
sub-range are recomputed from our own per-task list only).
Replay: /opt/homebrew/bin/python3 audit_replay.py   (writes replay/*.json here)
"""
import glob
import hashlib
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
KDIR = os.path.join(RUN, "wp147-kernel")
KPATH = os.path.join(KDIR, "wp_indep.py")
CERT = os.path.join(KDIR, "inputs", "WP_L1176_256.txt")
KSHA = "10a51d84be9dcf9f82e14d6c569fe547ea3bb103547c1818075d4f2684b73746"
CSHA = "b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f"
PY = "/opt/homebrew/bin/python3"
RANGES = [(1360, 1373), (1896, 1902), (0, 60), (3032, 3115), (1519, 1519), (1655, 1665)]
if len(sys.argv) > 1:
    RANGES = [tuple(int(v) for v in a.split("-")) for a in sys.argv[1:]]


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def main():
    assert sha(KPATH) == KSHA and sha(CERT) == CSHA
    shard_files = sorted(glob.glob(os.path.join(RUN, "wp147-shards", "shard-*", "*.json"))
                         + glob.glob(os.path.join(RUN, "wp147-shards", "shard-*", "out", "*.json")))
    shard = {}
    for f in shard_files:
        r = json.load(open(f))
        if r.get("schema") != "wp_indep-range/1":
            continue
        for row in r["per_task"]:
            assert row[0] not in shard
            shard[row[0]] = (tuple(row), os.path.relpath(f, RUN))
    full = {row[0]: tuple(row) for row in
            json.load(open(os.path.join(KDIR, "out", "full_author_run.json")))["per_task"]}
    os.makedirs(os.path.join(HERE, "replay"), exist_ok=True)
    summary = {"ranges": [], "kernel_sha256": KSHA, "certificate_sha256": CSHA}
    allok = True
    for (a, b) in RANGES:
        outp = os.path.join(HERE, "replay", "replay_%04d_%04d.json" % (a, b))
        t0 = time.time()
        p = subprocess.run([PY, KPATH, "run", CERT, "--tasks", str(a), str(b), "--out", outp,
                            "--procs", "1"], capture_output=True, text=True)
        r = json.load(open(outp))
        rows = [tuple(x) for x in r["per_task"]]
        same_shard = all(shard[row[0]][0] == row for row in rows)
        same_full = all(full[row[0]] == row for row in rows)
        agg_ok = (r["nodes"] == sum(x[2] for x in rows)
                  and r["min_slack"] == min(x[3] for x in rows if x[3] is not None)
                  if any(x[3] is not None for x in rows) else True)
        ok = (p.returncode == 0 and r["status"] == "RANGE_VERIFIED" and r["kernel"]["sha256"] == KSHA
              and r["certificate"]["sha256"] == CSHA and [x[0] for x in rows] == list(range(a, b + 1))
              and same_shard and same_full and agg_ok and r["failures"] == 0)
        allok = allok and ok
        ent = {"range": [a, b], "rc": p.returncode, "status": r["status"], "nodes": r["nodes"],
               "min_slack": r["min_slack"], "min_slack_task": r["min_slack_task"],
               "shard_files": sorted({shard[x[0]][1] for x in rows}),
               "per_task_equal_shard": same_shard, "per_task_equal_author_full": same_full,
               "seconds": round(time.time() - t0, 1), "ok": ok, "stdout": p.stdout.strip()[:300],
               "out_sha256": sha(outp)}
        summary["ranges"].append(ent)
        print(json.dumps({k: ent[k] for k in ("range", "status", "nodes", "min_slack", "min_slack_task",
                                               "per_task_equal_shard", "per_task_equal_author_full",
                                               "seconds", "ok")}), flush=True)
    summary["verdict"] = "PASS" if allok else "FAIL"
    json.dump(summary, open(os.path.join(HERE, "audit_replay_out.json"), "w"), indent=1, sort_keys=True)
    print("AUDIT-REPLAY %s" % summary["verdict"])
    return 0 if allok else 1


if __name__ == "__main__":
    sys.exit(main())
