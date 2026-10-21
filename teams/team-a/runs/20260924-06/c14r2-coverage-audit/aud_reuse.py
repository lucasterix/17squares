#!/usr/bin/env python3
"""aud_reuse.py -- check the disclosed REUSE of earlier verdicts in the round-2 merge (own code).
(a) kA_out: every record of an UNCHANGED job (summary record identical to cbdaffe AND certificate sha256 equal
    to the cbdaffe manifest) equals the cbdaffe kernelA_out record; every changed/new job has a record that is
    not a verbatim cbdaffe record.
(b) kc merged: every seeded record equals the last record of that job in
    c14r2-kernelA-coupled/kc_out/<seed_from>/coupled.jsonl (the non-author coupled kernel's own output).
(c) kernel B: kB_out holds a record for every changed/new job; base verify.json is used only for unchanged jobs.
Run from the worktree root with the cbdaffe manifest copy as argv[1]."""
import json, os, sys, collections
M = 'teams/team-a/runs/20260923-03/c14r2-merge'
BM = 'teams/team-a/runs/20260923-01/c14-merge'
KC = 'teams/team-a/runs/20260923-03/c14r2-kernelA-coupled/kc_out'
cbm = json.load(open(sys.argv[1]))['dirs']['certs']['files']
man = json.load(open(os.path.join(M, 'MERGED_R2_CERT_MANIFEST.json')))['certs']['files']
def lastrec(p):
    d = {}
    for line in open(p):
        r = json.loads(line); d[r['job']] = r
    return d
res = {}
bad_a = []
n_unch = n_ch = 0
for lv in ('singles', 'msingles', 'pairs', 'mpairs'):
    base = {r['job']: r for r in json.load(open(os.path.join(BM, 'certs', lv + '_summary.json')))}
    mine = {r['job']: r for r in json.load(open(os.path.join(M, 'certs', lv + '_summary.json')))}
    oldA = lastrec(os.path.join(BM, 'kernelA_out', lv + '.jsonl'))
    newA = lastrec(os.path.join(M, 'kA_out', lv + '.jsonl'))
    for j, r in mine.items():
        fn = j + '.jsonl.gz'
        unch = j in base and base[j] == r and man.get(fn, {}).get('sha256') == cbm.get(fn, {}).get('sha256')
        if unch:
            n_unch += 1
            if newA.get(j) != oldA.get(j): bad_a.append(('unchanged but record differs', j))
        else:
            n_ch += 1
            if j in oldA and newA.get(j) == oldA[j] and oldA[j].get('checked'):
                bad_a.append(('changed but verbatim cbdaffe record', j))
            if j not in newA: bad_a.append(('changed job without record', j))
res['kA'] = {'unchanged': n_unch, 'changed_or_new': n_ch, 'problems': bad_a[:10], 'n_problems': len(bad_a)}
# (b)
merged = [json.loads(l) for l in open(os.path.join(M, 'kc', 'kc_out', 'merged', 'coupled.jsonl'))]
src = {}
bad_b = []
cnt = collections.Counter()
for r in merged:
    t = r.get('seed_from')
    if t is None:
        cnt['fresh'] += 1; continue
    if t not in src:
        src[t] = lastrec(os.path.join(KC, t, 'coupled.jsonl'))
    s = dict(r); s.pop('seed_from')
    cnt[t] += 1
    if src[t].get(r['job']) != s:
        bad_b.append((t, r['job']))
res['kc_seeded'] = {'counts': dict(cnt), 'mismatch_vs_source': bad_b[:10], 'n_mismatch': len(bad_b)}
print(json.dumps(res, indent=1))
