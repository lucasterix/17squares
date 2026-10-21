#!/usr/bin/env python3
"""audit_merge_accounting.py -- wp147-kernel-audit, item 5 (accounting) and item 7.
Own accounting over the 13 shard range files at 31385c8; imports nothing from the
kernel, the merge worker or the producer.

Checks: schema; kernel sha256 == frozen kernel; certificate sha256 == PROVENANCE
(04b96a7); params == the recorded defaults; per-task indices == declared inclusive
range; status RANGE_VERIFIED, failures 0, tasks_completed == range length; every
per-task status CLOSED; union of indices == 0..3199 exactly, no overlap; per-task
rows identical to the author's full run; node total and minimum slack; node identity
nodes == 2*internal + tasks and nodes == closed + empty + internal per file.
Prints the sha256 of every range file (pins the evidence).
Replay: /opt/homebrew/bin/python3 audit_merge_accounting.py
"""
import glob
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
KSHA = "10a51d84be9dcf9f82e14d6c569fe547ea3bb103547c1818075d4f2684b73746"
CSHA = "b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f"
DEF = {"grid": [20, 20, 8], "extra_s": 36, "t_bits": 48, "split_kappa": [3, 4], "min_log2": 32,
       "node_budget": 2000000}


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def main():
    files = sorted(glob.glob(os.path.join(RUN, "wp147-shards", "shard-*", "*.json"))
                   + glob.glob(os.path.join(RUN, "wp147-shards", "shard-*", "out", "*.json")))
    ranges = []
    problems = []
    seen = {}
    rows = {}
    nodes = 0
    hashes = {}
    for f in files:
        r = json.load(open(f))
        if r.get("schema") != "wp_indep-range/1":
            continue
        rel = os.path.relpath(f, RUN)
        hashes[rel] = sha(f)
        a, b = r["range_inclusive"]
        ranges.append((a, b, rel))
        idx = [row[0] for row in r["per_task"]]
        if r["kernel"]["sha256"] != KSHA:
            problems.append("%s kernel hash" % rel)
        if r["certificate"]["sha256"] != CSHA or r["certificate"]["exact_checks"] != "PASS":
            problems.append("%s certificate" % rel)
        if r["params"] != DEF or r["n_top_tasks"] != 3200:
            problems.append("%s params" % rel)
        if idx != list(range(a, b + 1)):
            problems.append("%s per-task indices" % rel)
        if r["status"] != "RANGE_VERIFIED" or r["failures"] != 0 or r["tasks_completed"] != b - a + 1 \
                or r["tasks_assigned"] != b - a + 1:
            problems.append("%s status" % rel)
        if r["nodes"] != 2 * r["internal_nodes"] + (b - a + 1) or \
                r["nodes"] != r["leaves_closed"] + r["leaves_empty"] + r["internal_nodes"] or \
                r["nodes"] != sum(row[2] for row in r["per_task"]):
            problems.append("%s node identities" % rel)
        for row in r["per_task"]:
            if row[1] != "CLOSED":
                problems.append("%s task %d %s" % (rel, row[0], row[1]))
            if row[0] in seen:
                problems.append("overlap %d" % row[0])
            seen[row[0]] = rel
            rows[row[0]] = tuple(row)
            nodes += row[2]
    full = {row[0]: tuple(row) for row in
            json.load(open(os.path.join(RUN, "wp147-kernel", "out", "full_author_run.json")))["per_task"]}
    missing = [i for i in range(3200) if i not in seen]
    extra = [i for i in seen if not 0 <= i < 3200]
    differ = [i for i in rows if rows[i] != full.get(i)]
    slack = min((row[3], row[0]) for row in rows.values() if row[3] is not None)
    ok = not problems and not missing and not extra and len(ranges) == 13
    res = {"range_files": len(ranges), "ranges": sorted(ranges), "tasks": len(seen), "missing": missing[:10],
           "extra": extra[:10], "problems": problems[:20], "nodes": nodes, "min_slack": slack,
           "rows_differing_from_author_full_run": len(differ), "file_sha256": hashes,
           "verdict": "ACCOUNTING VERIFIED" if ok else "ACCOUNTING NOT VERIFIED"}
    json.dump(res, open(os.path.join(HERE, "audit_merge_accounting_out.json"), "w"), indent=1, sort_keys=True)
    print({k: res[k] for k in ("range_files", "tasks", "missing", "problems", "nodes", "min_slack",
                               "rows_differing_from_author_full_run", "verdict")})
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
