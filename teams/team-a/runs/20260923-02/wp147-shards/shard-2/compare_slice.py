"""Compare shard-2 range outputs with the matching slice of the kernel author's full run.

Usage (from worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/wp147-shards/shard-2/compare_slice.py OUT_1.json [OUT_2.json ...]
Checks: each file RANGE_VERIFIED, per_task == author slice (index, status, nodes, min slack),
sub-ranges contiguous and exactly cover [1598, 1757]; prints totals (nodes, min slack, failures).
Uses only exact integers from the JSON; no floats enter a decision.
"""
import json, sys
FIRST, LAST = 1598, 1757
AUTH = "teams/team-a/runs/20260923-02/wp147-kernel/out/full_author_run.json"
auth = json.load(open(AUTH))["per_task"]
files = sys.argv[1:]
rows, ok, nodes, fails = [], True, 0, 0
for f in files:
    d = json.load(open(f))
    a, b = d["range_inclusive"]
    print(f, "status", d["status"], "range", a, b, "tasks", d["tasks_completed"], "/", d["tasks_assigned"],
          "nodes", d["nodes"], "failures", d["failures"], "min_slack", d["min_slack"], "task", d["min_slack_task"],
          "wall", d["timing"]["elapsed_seconds"], "kernel", d["kernel"]["sha256"][:16], "cert", d["certificate"]["sha256"][:16])
    if d["status"] != "RANGE_VERIFIED":
        ok = False
    pt = d["per_task"]
    if [r[0] for r in pt] != list(range(a, b + 1)):
        ok = False; print("  per_task indices do not equal declared range")
    for r in pt:
        if list(r) != list(auth[r[0]]):
            ok = False; print("  MISMATCH vs author", r, auth[r[0]])
    rows += pt; nodes += d["nodes"]; fails += d["failures"]
idx = sorted(r[0] for r in rows)
if idx != list(range(FIRST, LAST + 1)):
    ok = False; print("sub-ranges do not exactly cover", FIRST, LAST)
closed = sum(1 for r in rows if r[1] == "CLOSED")
ms = min((r for r in rows if r[3] is not None), key=lambda r: r[3])
print("tasks with slack None (no CLOSED leaf, e.g. all EMPTY):", [r[0] for r in rows if r[3] is None])
an = sum(auth[i][2] for i in range(FIRST, LAST + 1))
print("tasks", len(rows), "closed", closed, "nodes", nodes, "(author slice", an, ")", "failures", fails,
      "min_slack", ms[3], "at task", ms[0])
print("SLICE MATCH" if ok and nodes == an and closed == LAST - FIRST + 1 else "SLICE MISMATCH")
