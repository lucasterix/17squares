"""Queue the GO-evidence protocol for every finished Knuth config with estimate <= 1e10 (not yet queued):
  (i)  SS at equal budget (R=3; budget = node evaluations of one Knuth repeat);
  (ii) subtree calibration: 30 random subtrees at an automatically chosen depth (mean suffix estimate <= 1e5),
       N_pred = 1000, cap 1e6 nodes, 900 s CPU per subtree; if the whole-tree estimate is <= 2e6 the whole tree is
       enumerated instead (d = 0, one 'subtree' = the tree; cap 3e6).
usage: python plan_protocol.py [prio]"""
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
prio = float(sys.argv[1]) if len(sys.argv) > 1 else 45
Q = os.path.join(BASE, 'queue', 'tasks.jsonl')
have = set()
for l in open(Q):
    if l.strip():
        t = json.loads(l)
        if t.get('kind') in ('ss', 'sub'):
            have.add((t['kind'], t['profile'], t['Ltag'], t['variant'], t.get('r')))
new = []
for f in sorted(glob.glob(os.path.join(BASE, 'results', 'est', '*.json'))):
    s = json.load(open(f))
    c = s['config']
    if c['profile'] == 'Trump11' or s['est_mean'] > 1e10:
        continue
    base = {k: v for k, v in c.items() if k not in ('kind', 'prio', 'id')}
    if s['est_mean'] <= 1.5:
        continue          # root closed: the tree is a single node, nothing to calibrate
    if ('ss',) + (c['profile'], c['Ltag'], c['variant'], c.get('r')) not in have:
        t = dict(base); t.update(kind='ss', prio=prio, R=3)
        new.append(t)
    if ('sub',) + (c['profile'], c['Ltag'], c['variant'], c.get('r')) not in have:
        t = dict(base); t.update(kind='sub', prio=prio + 0.5, N_pred=1000, time_limit_sub=900)
        if s['est_mean'] <= 2e6:
            t.update(d=0, n_sub=1, cap=3_000_000, time_limit_sub=2400)
        else:
            t.update(d='auto', n_sub=30, cap=1_000_000, target_mean=1e5)
        new.append(t)
with open(Q, 'a') as fh:
    for t in new:
        fh.write(json.dumps(t) + '\n')
print('queued', len(new), [(t['kind'], t['profile'], t['Ltag'], t['variant']) for t in new])
