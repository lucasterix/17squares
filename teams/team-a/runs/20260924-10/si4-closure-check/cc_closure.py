#!/opt/homebrew/bin/python3
"""si4-closure-check item 4: OWN si-4 closure recomputation (imports no kernel/producer module; cells from the
non-author audit module aud_structs.py of c14r2-coverage-audit, bytes checked against its committed blob).
Run from the worktree root:
  /opt/homebrew/bin/python3 -B teams/team-a/runs/20260924-10/si4-closure-check/cc_closure.py
Inputs are pinned: round-2 merged summaries/certs by MERGED_R2_CERT_MANIFEST.json (blob cff8876f); round-2 verdict
files by HASHES.txt / the cff8876f blobs; base kernel B report c14-merge/certs/verify.json and base summaries by the
cbdaffe MERGED_CERT_MANIFEST.json; round-3 frozen files by FROZEN_SHA256_SPAWNER.txt (blob 2c1c0c40); round-3
verdicts from si4-verify (kc_out/si4/coupled.jsonl, kB_out/*.json; bound to the frozen bytes by cc_verdicts.py).
Rule (the merge's keyed rule, restated): a T square is (cell, sign); a job keyed by the multiset {(cell_q, sign_q)}
counts iff it is COMPLETE in the chosen verdict source.  refined: multiset M of 3 cells is excluded iff for each of
its 8 sign vectors some nonempty sub-multiset has a counted job;  std: some nonempty sub-multiset S of M is closed
(every sign vector of S has a counted job for S, or |S|>=2 and a counted single of one member).
Modes: D = msingles/mpairs/mtriples only; C = D plus mcpairs/mctriples.
Output: cc_closure.json and a stdout table."""
import glob, gzip, hashlib, itertools, json, os, subprocess, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
AUD = 'teams/team-a/runs/20260924-06/c14r2-coverage-audit'
MG = 'teams/team-a/runs/20260923-03/c14r2-merge'
BM = 'teams/team-a/runs/20260923-01/c14-merge'
FZ = 'teams/team-a/runs/20260924-06/c14r3-moving/work4/certs'
SV = 'teams/team-a/runs/20260924-10/si4-verify'
def gshow(rev, p): return subprocess.run([GIT, 'show', f'{rev}:{p}'], capture_output=True, check=True).stdout
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
def shab(b): return hashlib.sha256(b).hexdigest()
assert open(os.path.join(AUD, 'aud_structs.py'), 'rb').read() == gshow('2ef5a283', AUD + '/aud_structs.py')
sys.path.insert(0, AUD)
import aud_structs as ST
LOG = {}
# ---------------- pins
for f in ('MERGED_R2_CERT_MANIFEST.json', 'HASHES.txt', 'kA_out/msingles.jsonl', 'kA_out/mpairs.jsonl', 'kc/kc_out/merged/coupled.jsonl',
          'OPEN_SET_R2.json', 'r2_closure.json'):
    assert open(os.path.join(MG, f), 'rb').read() == gshow('cff8876f', MG + '/' + f), f
hashes = dict((l.split()[1], l.split()[0]) for l in open(os.path.join(MG, 'HASHES.txt')) if l.strip())
for f, h in hashes.items():
    assert sha(os.path.join(MG, f)) == h, f
mf = json.load(open(os.path.join(MG, 'MERGED_R2_CERT_MANIFEST.json')))['certs']['files']
cb = json.loads(gshow('cbdaffe', BM + '/MERGED_CERT_MANIFEST.json'))['dirs']['certs']['files']
assert sha(os.path.join(BM, 'certs', 'verify.json')) == cb['verify.json']['sha256']
assert open('teams/team-a/runs/20260924-06/c14r3-moving/work4/FROZEN_SHA256_SPAWNER.txt', 'rb').read() == \
    gshow('2c1c0c40', 'teams/team-a/runs/20260924-06/c14r3-moving/work4/FROZEN_SHA256_SPAWNER.txt')
frozen = dict((os.path.basename(l.split()[1]), l.split()[0]) for l in open('teams/team-a/runs/20260924-06/c14r3-moving/work4/FROZEN_SHA256_SPAWNER.txt') if l.strip())
for f, h in frozen.items(): assert sha(os.path.join(FZ, f)) == h, f
# ---------------- structure si 4 (own-audit derivation)
keys, _, _ = ST.moving_patterns()
SI = 4
assert keys[SI] == ((((0, 0), (0, 1)),), ((1, 2),)), keys[SI]
cells = [tuple(c) for c in ST.moving_cells(keys[SI])[0]]
LOG['n_cells'] = len(cells)
def cs(c): return ''.join(map(str, c))
# ---------------- round-2 jobs of si 4
LV = ['msingles', 'mpairs', 'mtriples', 'mcpairs', 'mctriples']
jobs = {}
for lv in LV:
    p = os.path.join(MG, 'certs', lv + '_summary.json')
    if not os.path.exists(p): continue
    assert sha(p) == mf[lv + '_summary.json']['sha256'], lv
    for r in json.load(open(p)):
        if int(r['si']) != SI: continue
        jobs[r['job']] = {'lv': lv, 'rec': r, 'regs': [tuple(x) for x in r['regions']], 'signs': list(r['signs'])}
LOG['r2_jobs'] = dict(collections.Counter(v['lv'] for v in jobs.values()))
for j, v in jobs.items():
    for c in v['regs']: assert c in cells, ('region not a cell', j, c)
    assert j.split('_')[-1] == ''.join('p' if s == 1 else 'm' for s in v['signs']), j
# every cell has both singles
assert {(v['regs'][0], v['signs'][0]) for v in jobs.values() if v['lv'] == 'msingles'} == {(c, s) for c in cells for s in (1, -1)}
# ---------------- round-2 verdicts
def jl(p):
    out = {}
    for line in open(p):
        r = json.loads(line); out[r['job']] = r      # last record wins (resume logs); see coverage audit
    return out
kA = {}; kA.update(jl(os.path.join(MG, 'kA_out', 'msingles.jsonl'))); kA.update(jl(os.path.join(MG, 'kA_out', 'mpairs.jsonl')))
kc = jl(os.path.join(MG, 'kc', 'kc_out', 'merged', 'coupled.jsonl'))
def recsha(r): return hashlib.sha256(json.dumps(r, sort_keys=True).encode()).hexdigest()
A2 = {}
for j, v in jobs.items():
    if v['lv'] in ('msingles', 'mpairs'):
        r = kA.get(j)
        A2[j] = bool(r) and bool(r.get('checked')) and bool(r.get('complete')) and 'FAIL' not in r
    else:
        r = kc.get(j)
        A2[j] = bool(r) and r['verdict'] == 'PASS' and r.get('cert_sha256') == mf.get(j + '.jsonl.gz', {}).get('sha256') \
            and r.get('summary_entry_sha256') == recsha(v['rec'])
    if A2[j] and v['rec'].get('open'): raise SystemExit(('kernel A complete but summary open', j))
vb = json.load(open(os.path.join(BM, 'certs', 'verify.json')))['jobs']
base_summ = {}
for lv in ('msingles', 'mpairs'):
    p = os.path.join(BM, 'certs', lv + '_summary.json')
    assert sha(p) == cb[lv + '_summary.json']['sha256']
    base_summ.update({r['job']: r for r in json.load(open(p))})
newB = {}
for p in sorted(glob.glob(os.path.join(MG, 'kB_out', '*.json'))):
    assert os.path.relpath(p, MG) in hashes, p
    for j, r in json.load(open(p))['jobs'].items():
        assert j not in newB or newB[j] == r, j
        newB[j] = r
B2, bsrc = {}, collections.Counter()
for j, v in jobs.items():
    if j in newB:
        r = newB[j]; bsrc['r2_kB_out'] += 1
    elif j in vb and base_summ.get(j) == v['rec'] and cb.get(j + '.jsonl.gz', {}).get('sha256') == mf.get(j + '.jsonl.gz', {}).get('sha256'):
        r = vb[j]; bsrc['base_unchanged'] += 1
    else:
        r = None; bsrc['none'] += 1
    B2[j] = bool(r) and bool(r['checked']) and bool(r['complete']) and \
        ([tuple(x) for x in r['regions']], list(r['signs'])) == (v['regs'], v['signs'])
    if B2[j] and v['rec'].get('open'): raise SystemExit(('kernel B complete but summary open', j))
LOG['r2_B_sources'] = dict(bsrc)
LOG['r2_job_level_disagreements'] = [j for j in jobs if A2[j] != B2[j]]
# ---------------- round-3 jobs and verdicts
fs = {r['job']: r for r in json.load(open(os.path.join(FZ, 'mtriples_summary.json')))}
k3A = jl(os.path.join(SV, 'kernels/kc/kc_out/si4/coupled.jsonl'))
k3B = {}
for p in sorted(glob.glob(os.path.join(SV, 'kB_out', '*.json'))):
    for j, r in json.load(open(p))['jobs'].items():
        if j.startswith('mtriples'): k3B[j] = r
new_jobs = sorted(f[:-9] for f in frozen if f.startswith('mtriples_04_'))
replaced, added = [], []
jobs3 = {j: dict(v) for j, v in jobs.items()}
A3, B3 = dict(A2), dict(B2)
for j in new_jobs:
    r = fs[j]
    if j in jobs:
        assert not (A2[j] and B2[j]), ('would replace a record complete in both kernels', j)
        assert jobs[j]['rec'].get('open'), ('replacing a non-open round-2 record', j)
        replaced.append(j)
    else:
        added.append(j)
    jobs3[j] = {'lv': 'mtriples', 'rec': r, 'regs': [tuple(x) for x in r['regions']], 'signs': list(r['signs']),
                'derived': bool(r.get('derived'))}
    a = k3A.get(j); b = k3B.get(j)
    A3[j] = bool(a) and a['verdict'] == 'PASS' and a['cert_sha256'] == frozen[j + '.jsonl.gz'] and a['summary_entry_sha256'] == recsha(r)
    B3[j] = bool(b) and b['checked'] and b['complete'] and ([tuple(x) for x in b['regions']], list(b['signs'])) == (jobs3[j]['regs'], jobs3[j]['signs'])
# frozen summary records that are not continued equal the round-2 records
for j, r in fs.items():
    if j not in new_jobs: assert jobs[j]['rec'] == r, j
LOG['replaced'] = replaced; LOG['added'] = added
# ---------------- closure
def closure(J, ok, mode, exclude=()):
    comp = set()
    for j, v in J.items():
        if j in exclude or not ok.get(j): continue
        if v['lv'] in ('mcpairs', 'mctriples') and mode == 'D': continue
        comp.add(tuple(sorted(zip(v['regs'], v['signs']))))
    done = lambda el: tuple(sorted(el)) in comp
    memo = {}
    def closed(S):
        if S not in memo:
            memo[S] = all(done(list(zip(S, sg))) or (len(S) >= 2 and any(done([e]) for e in zip(S, sg)))
                          for sg in itertools.product((1, -1), repeat=len(S)))
        return memo[S]
    ref, std, signs_open = [], [], {}
    n = 0
    for ms in itertools.combinations_with_replacement(cells, 3):
        n += 1
        op = set()
        for sg in itertools.product((1, -1), repeat=3):
            el = list(zip(ms, sg))
            if not any(done([el[i] for i in I]) for k in (1, 2, 3) for I in itertools.combinations(range(3), k)):
                op.add(tuple(sorted(el)))
        sh = any(closed(tuple(sorted(ms[i] for i in I))) for k in (1, 2, 3) for I in itertools.combinations(range(3), k))
        assert not (sh and op)
        name = '-'.join(cs(c) for c in ms)
        if op:
            ref.append(name); signs_open[name] = sorted(' '.join(('p' if s == 1 else 'm') + cs(c) for c, s in e) for e in op)
        if not sh: std.append(name)
    assert n == 364
    return {'refined': ref, 'std': std, 'sign_classes_open': signs_open}
AND2 = {j: A2[j] and B2[j] for j in jobs}
AND3 = {j: A3[j] and B3[j] for j in jobs3}
res = {}
for tag, J, src in (('r2', jobs, {'A': A2, 'B': B2, 'AND': AND2}), ('r3', jobs3, {'A': A3, 'B': B3, 'AND': AND3})):
    for sn, ok in src.items():
        for mode in ('D', 'C'):
            res[f'{tag}_{sn}_{mode}'] = closure(J, ok, mode)
derived = [j for j in new_jobs if jobs3[j].get('derived')]
for mode in ('D', 'C'):
    res[f'r3_AND_{mode}_noderived'] = closure(jobs3, AND3, mode, exclude=set(derived))
# drop each non-derived new job in turn (load-bearing test, AND, mode D and C)
lb = {}
for j in new_jobs:
    if j in derived: continue
    lb[j] = {m: len(closure(jobs3, AND3, m, exclude={j})['refined']) for m in ('D', 'C')}
# compare round-2 reproduction with the committed OPEN_SET_R2.json / r2_closure.json
osr = json.load(open(os.path.join(MG, 'OPEN_SET_R2.json')))['open']
r2c = json.load(open(os.path.join(MG, 'r2_closure.json')))['results']
cmp = {}
for mode in ('D', 'C'):
    mine = sorted(res[f'r2_AND_{mode}']['refined'])
    theirs = osr.get(f'A{mode}_refined', {}).get('moving', {}).get(str(SI), [])
    cmp[f'OPEN_SET_R2 A{mode}_refined'] = (sorted(theirs) == mine, sorted(theirs))
    for kern in ('A', 'B'):
        for rule in ('std', 'refined'):
            th = sorted(r2c[f'{kern}{mode}_{rule}']['moving_open_lists'].get(str(SI), []))
            cmp[f'r2_closure {kern}{mode}_{rule}'] = th == sorted(res[f'r2_{kern}_{mode}'][rule])
# explicit cover of the former residual sign classes
cover = {}
comp3 = {}
for j, v in jobs3.items():
    if AND3.get(j) and v['lv'] in ('msingles', 'mpairs', 'mtriples'):
        comp3.setdefault(tuple(sorted(zip(v['regs'], v['signs']))), []).append(j)
for mode in ('D',):
    for name, cls in res['r2_AND_D']['sign_classes_open'].items():
        for c in cls:
            el = [((int(t[1]), t[2:5], int(t[5]), t[6:9]), 1 if t[0] == 'p' else -1) for t in c.split()]
            hits = [comp3[k] for k in (tuple(sorted(el[i] for i in I)) for kk in (1, 2, 3) for I in itertools.combinations(range(3), kk)) if k in comp3]
            cover[c] = sorted(set(x for h in hits for x in h))
out = {'log': LOG, 'compare_r2_reproduction': cmp,
       'counts': {k: {'refined': len(v['refined']), 'std': len(v['std']),
                      'sign_classes': sum(len(x) for x in v['sign_classes_open'].values())} for k, v in res.items()},
       'r2_open_AND': {m: res[f'r2_AND_{m}']['sign_classes_open'] for m in ('D', 'C')},
       'r3_open_AND': {m: res[f'r3_AND_{m}']['sign_classes_open'] for m in ('D', 'C')},
       'drop_one_new_job_open_refined': lb, 'cover_of_former_residual_D': cover}
json.dump(out, open(os.path.join(HERE, 'cc_closure.json'), 'w'), indent=1)
print('log', LOG)
print('r2 reproduction', {k: (v if isinstance(v, bool) else v[0]) for k, v in cmp.items()})
for k, v in out['counts'].items(): print(f'{k:22s}', v)
print('drop-one (open refined multisets D/C):', {j.split('_', 2)[2]: v for j, v in lb.items()})
print('cover of former residual:', {k: [x.split('_', 2)[2] for x in v] for k, v in cover.items()})
ok = all((v if isinstance(v, bool) else v[0]) for v in cmp.values()) and all(
    out['counts'][f'r3_{s}_{m}'][r] == 0 for s in ('A', 'B', 'AND') for m in ('D', 'C') for r in ('refined', 'std')) and all(
    out['counts'][f'r3_AND_{m}_noderived'][r] == 0 for m in ('D', 'C') for r in ('refined', 'std'))
print('CC CLOSURE', 'EMPTY (all variants)' if ok else 'NOT EMPTY / MISMATCH')
