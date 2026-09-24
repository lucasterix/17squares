#!/usr/bin/env python3
"""Non-author check: certificate metadata of the ZB release (own code, nothing imported from producer/auditor).
Replay: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 teams/team-a/runs/20260924-06/zb-consolidate-check/zbc_certs.py
"""
import gzip, hashlib, json, subprocess
from fractions import Fraction as F
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'; REL = '1822393e'
P = 'teams/team-a/runs/20260923-03/rd-zone-2/'; A = 'teams/team-a/runs/20260923-04/xaudit-rd-zone-2/'
def blob(p, rev=REL): return subprocess.run([GIT, 'show', f'{rev}:{p}'], capture_output=True, check=True).stdout
sha = lambda b: hashlib.sha256(b).hexdigest()
fails = []; n = [0]
def check(c, m):
    n[0] += 1
    if not c: fails.append(m); print('FAIL', m)
spec = json.loads(blob(P + 'r04/spec_curves.json'))
specZ = json.loads(blob(P + 'r04/spec_ZB.json'))
check([w['name'] for w in spec['weights']] == [w['name'] for w in specZ['weights']], 'curves/ZB weights same')
for w in specZ['weights']:
    w2 = [x for x in spec['weights'] if x['name'] == w['name']][0]
    check(w.get('certs') == w2.get('certs') and w.get('drop_bins') == w2.get('drop_bins') and w['file'] == w2['file'], f"spec_ZB and spec_curves agree for {w['name']}")
used = {}; prod_leaves = {}
for w in spec['weights']:
    wsha = sha(blob(P + 'r04/' + w['file']))
    drops = w.get('drop_bins', [])
    bins = []
    for cf in w['certs']:
        c = json.loads(blob(P + 'r04/' + cf))
        check(c['weight_sha256'] == wsha, f'{cf} weight sha')
        check(c['bins_sha256'] == sha(blob(P + c['bins_file'])), f'{cf} bins sha')
        blist = [l.split() for l in blob(P + c['bins_file']).decode().split('\n') if l.strip()]
        check([(F(a), F(b), F(t)) for a, b, t in blist] == [(F(x['a']), F(x['b']), F(x['theta'])) for x in c['bins']], f'{cf} bins file == cert bins')
        for x in c['bins']:
            a, b, t = F(x['a']), F(x['b']), F(x['theta'])
            dropped = any((len(d) == 2 and (F(d[0]), F(d[1])) == (a, b)) or (len(d) == 3 and d[0] == cf and (F(d[1]), F(d[2])) == (a, b)) for d in drops)
            passed = x.get('status', 'PASS' if c.get('all_pass') else None)
            if dropped:
                print(f"  dropped {w['name']} {cf} [{a},{b}] theta {t} status={x.get('status')} all_pass={c.get('all_pass')}")
                continue
            check(c.get('all_pass') is True or x.get('status') == 'PASS', f'{cf} [{a},{b}] PASS')
            bins.append((a, b, t, x['leaves']))
    bins.sort()
    # contiguity from 0
    check(bins[0][0] == 0, f"{w['name']} starts at 0")
    for (a1, b1, _, _), (a2, b2, _, _) in zip(bins, bins[1:]):
        check(b1 == a2, f"{w['name']} contiguous at {b1}/{a2}")
    used[w['name']] = bins; prod_leaves[w['name']] = sum(x[3] for x in bins)
    print(w['name'], 'bins used', len(bins), f'[0,{bins[-1][1]}]', 'producer leaves', prod_leaves[w['name']])
# auditor certificates
names = subprocess.run([GIT, 'ls-tree', '-r', '--name-only', REL, A + 'certs/'], capture_output=True, text=True).stdout.split()
aud = {}
for p in sorted(x for x in names if x.endswith('.jsonl.gz')):
    R = [json.loads(l) for l in gzip.decompress(blob(p)).decode().split('\n') if l.strip()]
    wname = p.split('/')[-1][:2]
    ab = {(F(r['a']), F(r['b']), F(r['theta'])) for r in R}
    check(len(ab) == 1, f'{p} single bin'); (a, b, t), = ab
    check(all(r['status'] == 'PASS' and not r['fails'] for r in R), f'{p} all PASS')
    wsha = {r['weight_sha256'] for r in R}
    check(wsha == {sha(blob(P + 'r04/' + [w for w in spec['weights'] if w['name'] == wname][0]['file']))}, f'{p} weight sha')
    ch = {tuple(r['id']) for r in R if r['kind'] == 'chunk'}
    subs = {}
    for r in R:
        if r['kind'] == 'sub': subs.setdefault(tuple(r['id']), set()).add((tuple(r['sub']), tuple(r['nsub'])))
    ids = ch | set(subs)
    grid_ok = len(R) == len(ch) + sum(len(v) for v in subs.values()) and not (ch & set(subs))
    for cid, s in subs.items():
        ns = {x[1] for x in s}; grid_ok &= len(ns) == 1
        (nb, nu), = ns; grid_ok &= len(s) == nb * nb * nu
    aud[(wname, a, b)] = (t, sum(int(r['leaves']) for r in R), len(ids), grid_ok)
for wname, bins in used.items():
    for a, b, t, lv in bins:
        rec = aud.get((wname, a, b))
        check(rec is not None, f'auditor cert for {wname} [{a},{b}]')
        if rec: check(rec[0] == t, f'auditor theta {wname} [{a},{b}]'); check(rec[3], f'sub tiling {wname} [{a},{b}]')
check(len(aud) == sum(len(v) for v in used.values()) == 41, '41 auditor bins == used bins')
chunk_counts = sorted({v[2] for v in aud.values()})
print('auditor chunk ids per bin (distinct values):', chunk_counts)
for wname in used:
    print(wname, 'auditor leaves', sum(v[1] for k, v in aud.items() if k[0] == wname))
tab = [(w, str(a), str(b), str(t), lv, aud[(w, a, b)][1]) for w, bins in used.items() for a, b, t, lv in bins]
json.dump(tab, open('teams/team-a/runs/20260924-06/zb-consolidate-check/zbc_bins.json', 'w'))
print('checks', n[0], 'fails', len(fails)); print('CERTS: ALL PASS' if not fails else 'CERTS: FAIL')
