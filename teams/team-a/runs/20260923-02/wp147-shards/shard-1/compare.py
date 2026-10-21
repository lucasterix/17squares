# Compare shard-1 outputs with the matching slice of the author full run (read-only).
# Replay (from worktree root): /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/wp147-shards/shard-1/compare.py
import json, os, hashlib
H = os.path.dirname(os.path.abspath(__file__))
A = json.load(open(os.path.join(H, '../../wp147-kernel/out/full_author_run.json')))['per_task']
files = sorted(f for f in os.listdir(H) if f.startswith('shard1_') and f.endswith('.json'))
allpt = []; tot_nodes = 0; ok = True
for f in files:
    d = json.load(open(os.path.join(H, f)))
    pt = d['per_task']; lo, hi = d['range_inclusive']
    same = pt == A[lo:hi+1]
    idx_ok = [t[0] for t in pt] == list(range(lo, hi+1))
    ok &= same and idx_ok and d['status'] == 'RANGE_VERIFIED' and d['failures'] == 0
    print(f, d['status'], 'range', lo, hi, 'tasks', d['tasks_completed'], '/', d['tasks_assigned'],
          'nodes', d['nodes'], 'failures', d['failures'], 'min_slack', d['min_slack'], 'task', d['min_slack_task'],
          'slice_equal', same, 'sha256', hashlib.sha256(open(os.path.join(H, f), 'rb').read()).hexdigest())
    allpt += pt; tot_nodes += d['nodes']
cover = [t[0] for t in allpt] == list(range(1374, 1598))
ms = min((t for t in allpt if t[3] is not None), key=lambda t: t[3])  # None = no CLOSED leaf with slack (e.g. all-EMPTY task)
print('COVER_1374_1597', cover, 'tasks', len(allpt), 'closed', sum(t[1] == 'CLOSED' for t in allpt),
      'nodes', tot_nodes, 'min_slack', ms[3], 'task', ms[0])
print('SHARD1', 'PASS' if ok and cover and len(allpt) == 224 else 'NOT_VERIFIED')
