"""Propose K contiguous inclusive ranges of top tasks with about equal measured cost.
Cost of a task = measured seconds in a full run (timing only; nodes shown for comparison).
Usage: python3 tests/split_ranges.py out/full_author_run.json 6"""
import json, sys
r = json.load(open(sys.argv[1])); k = int(sys.argv[2])
secs = r["timing"]["per_task_seconds"]; nodes = [t[2] for t in r["per_task"]]
idx = [t[0] for t in r["per_task"]]
assert idx == list(range(r["n_top_tasks"])), "profile must cover all tasks"
N = len(secs); tot = sum(secs)
ranges = []; start = 0; acc = 0.0
for j in range(1, k):
    target = tot * j / k
    i = start
    while i < N and acc + secs[i] <= target:
        acc += secs[i]; i += 1
    # choose the cut (i or i+1) that lands closer to the target
    if i < N and abs(acc + secs[i] - target) < abs(acc - target):
        acc += secs[i]; i += 1
    ranges.append([start, i - 1]); start = i
ranges.append([start, N - 1])
print("total measured task-seconds %.1f (procs %s, elapsed %s s), nodes %d" % (
    tot, r["timing"]["procs"], r["timing"]["elapsed_seconds"], sum(nodes)))
for a, b in ranges:
    print("range [%d, %d]: %d tasks, %.1f task-s (%.1f%%), %d nodes" % (
        a, b, b - a + 1, sum(secs[a:b + 1]), 100 * sum(secs[a:b + 1]) / tot, sum(nodes[a:b + 1])))
print(json.dumps(ranges))
