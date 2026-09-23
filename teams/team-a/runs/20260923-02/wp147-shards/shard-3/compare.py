# Compare shard-3 range outputs with the matching slice of the kernel's full_author_run.json.
# Replay: cd <worktree> && /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/wp147-shards/shard-3/compare.py
import json, sys
B='teams/team-a/runs/20260923-02/'
full=json.load(open(B+'wp147-kernel/out/full_author_run.json'))
ref={t[0]:t for t in full['per_task']}
files=[B+'wp147-shards/shard-3/out/shard3_a_1758_1830.json', B+'wp147-shards/shard-3/out/shard3_b_1831_1902.json']
allt=[];ok=True
for f in files:
    d=json.load(open(f))
    print(f.split('/')[-1], d['status'], d['range_inclusive'], 'completed', d['tasks_completed'],'/',d['tasks_assigned'],
          'nodes', d['nodes'], 'failures', d['failures'], 'min_slack', d['min_slack'], 'task', d['min_slack_task'],
          'elapsed', d['timing']['elapsed_seconds'], 'kernel', d['kernel']['sha256'][:12], 'cert', d['certificate']['sha256'][:12],
          'params_equal_full', d['params']==full['params'])
    for t in d['per_task']:
        if list(t)!=list(ref[t[0]]): ok=False; print('MISMATCH', t, ref[t[0]])
    allt+=d['per_task']
idx=[t[0] for t in allt]
print('cover exact 1758..1902:', idx==list(range(1758,1903)))
print('all CLOSED:', all(t[1]=='CLOSED' for t in allt))
nul=[t for t in allt if t[3] is None]
print('tasks with null slack (no CLOSED leaf):', len(nul), 'their node counts:', sorted(set(t[2] for t in nul)))
print('total nodes', sum(t[2] for t in allt), 'min slack', min((t[3],t[0]) for t in allt if t[3] is not None))
print('slice equal to full_author_run:', ok)
