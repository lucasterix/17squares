#!/opt/homebrew/bin/python3
"""si4-closure-check items 2 and 3 (own code; imports no kernel or producer module).
Run from the worktree root:  /opt/homebrew/bin/python3 -B teams/team-a/runs/20260924-10/si4-closure-check/cc_verdicts.py
Checks, for the 10 frozen si-4 triple certificates:
 - the kernel files used by si4-verify equal c14r2-merge/CODE_SHA256.txt (blob at cff8876f) and kernel B = 930223c9..;
 - kernel A verdict file kc_out/si4/coupled.jsonl: one PASS record per job, bound to the frozen bytes
   (cert_sha256) and to the frozen summary record (summary_entry_sha256 = sha256(json.dumps(rec, sort_keys=True)));
 - kernel A msingles.jsonl: 24 si-4 singles, ok, open lists equal the merged summary's F-domains;
 - kernel B reports kB_out/kB_<job>.json: fail == [], the triple record checked+complete+fdomain, regions/signs;
   the report's complete count equals its run log header (views/<view>/verify.json was removed after copying); the view's triple file is the SAME INODE as the frozen file;
   the view's summaries contain the frozen records; the view's 24 msingles files match the merged manifest;
 - job-by-job agreement: complete flags, leaves (A = B = summary farkas_leaves), records (A = B = summary boxes);
 - derived jobs: kernel verdicts exist in BOTH kernels for each derived file (item 3, the verdict part).
Output: cc_verdicts.json (small)."""
import hashlib, json, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
FZ = 'teams/team-a/runs/20260924-06/c14r3-moving/work4/certs'
SV = 'teams/team-a/runs/20260924-10/si4-verify'
MG = 'teams/team-a/runs/20260923-03/c14r2-merge'
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
def gshow(rev, p):
    return subprocess.run([GIT, 'show', f'{rev}:{p}'], capture_output=True, check=True).stdout
prob = []
def need(c, *m):
    if not c: prob.append(m)
# --- kernels pinned
code = {}
for line in gshow('cff8876f', MG + '/CODE_SHA256.txt').decode().splitlines():
    if line.strip():
        h, p = line.split(None, 1); code[p.strip()] = h
for p, h in code.items():
    q = os.path.join(SV, 'kernels', p)
    need(os.path.exists(q) and sha(q) == h, 'kernel file hash', p)
need(code.get('kernelB/c14x_verify.py', '').startswith('930223c9'), 'kernel B pin')
for p in ('kc_coupled.py', 'kc_replay.py', 'xa_lib.py', 'xa_math.py'):
    q = os.path.join(SV, 'kernels', 'kc', p)
    ref = code.get('kc/' + p) or code.get('kernelA/' + p)
    need(ref is not None and sha(q) == ref, 'kc file hash', p)
# --- frozen summary records
summ = {r['job']: r for r in json.load(open(os.path.join(FZ, 'mtriples_summary.json')))}
frozen_sha = {}
for line in open('teams/team-a/runs/20260924-06/c14r3-moving/work4/FROZEN_SHA256_SPAWNER.txt'):
    if line.strip():
        h, p = line.split(None, 1); frozen_sha[os.path.basename(p.strip())] = h
jobs = sorted(f[:-9] for f in frozen_sha if f.startswith('mtriples_04_') and f.endswith('.jsonl.gz'))
need(len(jobs) == 10, 'ten jobs', len(jobs))
# merged (cff8876f-pinned) state for comparison
man = json.load(open(os.path.join(MG, 'MERGED_R2_CERT_MANIFEST.json')))
need(hashlib.sha256(open(os.path.join(MG, 'MERGED_R2_CERT_MANIFEST.json'), 'rb').read()).digest() ==
     hashlib.sha256(gshow('cff8876f', MG + '/MERGED_R2_CERT_MANIFEST.json')).digest(), 'manifest != cff8876f blob')
mf = man['certs']['files']
for f in ('msingles_summary.json', 'mtriples_summary.json'):
    need(sha(os.path.join(MG, 'certs', f)) == mf[f]['sha256'], 'merged summary vs manifest', f)
need(frozen_sha['msingles_summary.json'] == mf['msingles_summary.json']['sha256'], 'frozen msingles summary != merged')
msing = {r['job']: r for r in json.load(open(os.path.join(MG, 'certs', 'msingles_summary.json'))) if int(r['si']) == 4}
mtrip_merged = {r['job']: r for r in json.load(open(os.path.join(MG, 'certs', 'mtriples_summary.json'))) if int(r['si']) == 4}
# unchanged si-4 triple records (not continued) must equal merged records
for j, r in summ.items():
    if j not in jobs:
        need(mtrip_merged.get(j) == r, 'non-continued record differs from merged', j)
# --- kernel A
kA = {}
for line in open(os.path.join(SV, 'kernels/kc/kc_out/si4/coupled.jsonl')):
    r = json.loads(line); need(r['job'] not in kA, 'duplicate kA record', r['job']); kA[r['job']] = r
need(sorted(kA) == jobs, 'kA job set', sorted(set(kA) ^ set(jobs)))
kAs = {}
for line in open(os.path.join(SV, 'kernels/kc/kc_out/si4/msingles.jsonl')):
    r = json.loads(line); kAs[r['job']] = r
need(sorted(kAs) == sorted(msing), 'kA singles set')
for j, r in kAs.items():
    need(r['ok'] is True, 'kA single not ok', j)
    fd = sorted((a, b) for (a, b), _ in json.loads(json.dumps(msing[j]['open']))) if msing[j]['open'] else []
    need(sorted(tuple(x) for x in r['open']) == fd, 'kA single F-domain differs from merged summary', j)
# --- kernel B
table = {}
for j in jobs:
    s = summ[j]; a = kA[j]; tag = j.split('_', 2)[2]
    need(a['verdict'] == 'PASS', 'kA verdict', j)
    need(a['cert_sha256'] == frozen_sha[j + '.jsonl.gz'], 'kA cert sha', j)
    need(a['summary_entry_sha256'] == hashlib.sha256(json.dumps(s, sort_keys=True).encode()).hexdigest(), 'kA summary sha', j)
    need((a['regions'], a['signs']) == (s['regions'], s['signs']), 'kA regions/signs', j)
    need(a['targets'] == len(s['init_boxes']), 'kA targets = #init boxes', j)
    view = 'kB_' + tag
    rep_p = os.path.join(SV, 'kB_out', view + '.json')
    rep = json.load(open(rep_p))
    # views/<view>/verify.json is no longer present (removed after copying); the report is bound to the run by the log
    need(rep['fail'] == [], 'kB fail', j)
    b = rep['jobs'].get(j)
    need(b is not None, 'kB record missing', j)
    b = b or {}
    need(b.get('checked') is True and b.get('complete') is True and b.get('fdomain') is True, 'kB not checked/complete/fdomain', j)
    need((b.get('regions'), b.get('signs')) == (s['regions'], s['signs']), 'kB regions/signs', j)
    # other jobs in the view: exactly the 24 si-4 singles
    others = sorted(k for k in rep['jobs'] if k != j)
    need(others == sorted(msing), 'kB view other jobs', j, len(others))
    for k in others:
        rb = rep['jobs'][k]
        need(rb['checked'] and bool(rb['complete']) == (not msing[k]['open']), 'kB single complete flag', k)
    vf = os.path.join(SV, 'views', view, j + '.jsonl.gz')
    need(os.path.samefile(vf, os.path.join(FZ, j + '.jsonl.gz')), 'view file not the frozen inode', j)
    vs = {r['job']: r for r in json.load(open(os.path.join(SV, 'views', view, 'mtriples_summary.json')))}
    need(vs.get(j) == s and set(vs) == {j}, 'view mtriples summary', j)
    vms = {r['job']: r for r in json.load(open(os.path.join(SV, 'views', view, 'msingles_summary.json')))}
    need(all(vms.get(k) == msing[k] for k in msing), 'view msingles summary', j)
    for k in msing:
        need(sha(os.path.join(SV, 'views', view, k + '.jsonl.gz')) == mf[k + '.jsonl.gz']['sha256'], 'view msingle bytes', j, k)
    log = open(os.path.join(SV, 'logs', view + '.log')).read()
    need('VERIFY PASS' in log and log.startswith('jobs verified: 25, complete tilings: 7, failures: 0'), 'kB log header', j)
    need(sum(1 for k in rep['jobs'] if rep['jobs'][k]['complete']) == 7, 'kB report complete count != log', j)
    fl, bx = int(s['farkas_leaves']), int(s['boxes'])
    need(a['leaves'] == b.get('leaves') == fl, 'leaf counts disagree', j, a['leaves'], b.get('leaves'), fl)
    need(a['records'] == b.get('boxes') == bx, 'record counts disagree', j, a['records'], b.get('boxes'), bx)
    need(s['open'] == [], 'summary open nonempty', j)
    table[j] = {'A': a['verdict'], 'B_complete': b.get('complete'), 'leaves': fl, 'records': bx,
                'init_boxes': len(s['init_boxes']), 'derived_from': (s.get('derived') or {}).get('from'),
                'perm': (s.get('derived') or {}).get('perm')}
out = {'problems': [list(map(str, p)) for p in prob], 'jobs': table,
       'total_leaves': sum(v['leaves'] for v in table.values())}
json.dump(out, open(os.path.join(HERE, 'cc_verdicts.json'), 'w'), indent=1)
for j, v in table.items():
    print(j.split('_', 2)[2], v)
print('total leaves', out['total_leaves'])
print('VERDICTS CHECK', 'PASS' if not prob else 'FAIL', prob[:10])
