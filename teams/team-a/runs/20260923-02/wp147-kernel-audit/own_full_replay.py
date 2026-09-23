#!/usr/bin/env python3
"""own_full_replay.py -- the auditor's OWN full continuum replay of the frozen 147/32
certificate with audit_traversal.run (own clip, own exact sure test, own traversal;
nothing imported from wp_indep.py or the producer).  Checkpointed JSON lines, resumable.
  run:    own_full_replay.py run FIRST LAST OUT.jsonl      (FIRST..LAST inclusive)
  merge:  own_full_replay.py merge OUT1.jsonl [OUT2.jsonl ...]
merge accepts only if every task 0..3199 appears exactly once with status CLOSED, and
reports the agreement of (nodes, min slack) with the author's full kernel run.
"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import audit_traversal as AT


def run(a, b, path):
    done = set()
    if os.path.exists(path):
        for line in open(path):
            line = line.strip()
            if line:
                done.add(json.loads(line)["task"])
    with open(path, "a") as f:
        for t in range(a, b + 1):
            if t in done:
                continue
            t0 = time.time()
            r = AT.run(t)
            r["task"] = t
            r["seconds"] = round(time.time() - t0, 2)
            f.write(json.dumps(r, sort_keys=True) + "\n")
            f.flush()
    print("done", a, b)


def merge(paths):
    ref = {r[0]: r for r in json.load(open(AT.FULL))["per_task"]}
    seen = {}
    problems = []
    for p in paths:
        for line in open(p):
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            t = r["task"]
            if t in seen:
                problems.append("duplicate %d" % t)
            seen[t] = r
    missing = [t for t in range(3200) if t not in seen]
    notclosed = [t for t, r in seen.items() if r["status"] != "CLOSED"]
    differ = [t for t, r in seen.items()
              if (r["status"], r.get("nodes"), r.get("min_slack")) != tuple(ref[t][1:])]
    nodes = sum(r.get("nodes", 0) for r in seen.values())
    slacks = [(r["min_slack"], t) for t, r in seen.items() if r.get("min_slack") is not None]
    res = {"tasks_seen": len(seen), "missing": missing[:20], "n_missing": len(missing),
           "not_closed": notclosed[:20], "n_not_closed": len(notclosed), "problems": problems[:20],
           "nodes": nodes, "min_slack": min(slacks) if slacks else None,
           "n_differ_from_author_run": len(differ), "differ": differ[:20],
           "closed_leaves": sum(r.get("closed", 0) for r in seen.values()),
           "empty_leaves": sum(r.get("empty", 0) for r in seen.values()),
           "cpu_seconds": round(sum(r.get("seconds", 0) for r in seen.values()), 1)}
    ok = not missing and not notclosed and not problems
    res["verdict"] = "OWN-REPLAY VERIFIED" if ok else "OWN-REPLAY NOT VERIFIED"
    json.dump(res, open(os.path.join(HERE, "own_full_replay_merge.json"), "w"), indent=1, sort_keys=True)
    print(res)
    return 0 if ok else 1


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    else:
        sys.exit(merge(sys.argv[2:]))
