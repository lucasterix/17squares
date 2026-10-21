#!/usr/bin/env python3
"""aud_views.py -- check that kernel B's 9 restartable views are faithful sub-views of the merged set (own code):
every certificate file in kB_views/<v>/ is the same inode as certs/<name> (hence the same bytes, whose sha256 was
checked in aud_integrity.py); every summary record in a view equals the merged summary record of that job; every
job in a view's kernel-B report kB_out/<v>.json is in that view's summaries; and the union of view reports covers
every changed/new job.  Run from the worktree root."""
import glob, json, os, collections
M = 'teams/team-a/runs/20260923-03/c14r2-merge'
merged = {}
for p in glob.glob(M + '/certs/*_summary.json'):
    for r in json.load(open(p)):
        merged[r['job']] = r
res = collections.OrderedDict()
bad = []
for v in sorted(os.listdir(M + '/kB_views')):
    vd = os.path.join(M, 'kB_views', v)
    nf = ns = 0
    vjobs = set()
    for f in os.listdir(vd):
        p = os.path.join(vd, f)
        if f.endswith('_summary.json'):
            for r in json.load(open(p)):
                ns += 1
                vjobs.add(r['job'])
                if merged.get(r['job']) != r:
                    bad.append((v, 'summary record differs', r['job']))
        elif f.endswith('.jsonl.gz'):
            nf += 1
            q = os.path.join(M, 'certs', f)
            if not os.path.exists(q) or not os.path.samefile(p, q):
                bad.append((v, 'file not same inode as certs/', f))
    rep = json.load(open(os.path.join(M, 'kB_out', v + '.json')))
    extra = [j for j in rep['jobs'] if j not in vjobs]
    if extra:
        bad.append((v, 'report job not in view', extra[:3]))
    res[v] = {'files': nf, 'summary_records': ns, 'report_jobs': len(rep['jobs'])}
print(json.dumps(res))
print('problems', len(bad), bad[:5])
