# Compare shard per_task lists with the matching slice of the kernel author's full run.
# Usage (from worktree root): /opt/homebrew/bin/python3 <this> FIRST LAST OUT_1.json [OUT_2.json ...]
import json, sys
FIRST, LAST = int(sys.argv[1]), int(sys.argv[2])
ref = json.load(open('teams/team-a/runs/20260923-02/wp147-kernel/out/full_author_run.json'))
refslice = [list(t) for t in ref['per_task'] if FIRST <= t[0] <= LAST]
mine = []
tot_nodes = 0; failures = 0; statuses = set()
for f in sys.argv[3:]:
    d = json.load(open(f))
    mine += [list(t) for t in d['per_task']]
    tot_nodes += d['nodes']; failures += d['failures']; statuses.add(d['status'])
    print(f, d['status'], d['range_inclusive'], 'completed', d['tasks_completed'], '/', d['tasks_assigned'],
          'nodes', d['nodes'], 'failures', d['failures'], 'min_slack', d['min_slack'], 'task', d['min_slack_task'],
          'elapsed', d['timing']['elapsed_seconds'], 'kernel', d['kernel']['sha256'][:12], 'cert', d['certificate']['sha256'][:12])
mine.sort(key=lambda t: t[0])
idx = [t[0] for t in mine]
print('indices exactly FIRST..LAST:', idx == list(range(FIRST, LAST + 1)))
print('per_task equals author slice:', mine == refslice, 'len', len(mine), len(refslice))
diffs = [(a, b) for a, b in zip(mine, refslice) if a != b]
print('differing entries:', len(diffs), diffs[:5])
ms = min(t[3] for t in mine if t[3] is not None); nn = sum(1 for t in mine if t[3] is None); mt = [t[0] for t in mine if t[3] == ms]
print('total nodes', tot_nodes, 'sum per_task nodes', sum(t[2] for t in mine), 'failures', failures,
      'all CLOSED', all(t[1] == 'CLOSED' for t in mine), 'min slack', ms, 'tasks with no slack value (None)', nn, 'at task(s)', mt, 'statuses', statuses)
