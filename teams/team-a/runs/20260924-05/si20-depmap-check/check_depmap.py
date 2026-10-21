#!/usr/bin/env python3
"""si20-depmap-check: independent non-author check of si20-depmap/DEPMAP.md and depmap.json.

Written from scratch; imports nothing from depmap_build.py or any producer/auditor module.
Checks (all exact; sha256 via hashlib; git used read-only: show, ls-tree):
  H  every file record of depmap.json: recomputed sha256 + bytes, git-blob equality at its commit,
     every claimed pin (hash + path-suffix line in the pin file)
  J  every job row: cert/header sha256, record count, leaf count, row families, ta usage (structural
     count of the certificate trees; NO arithmetic replay of any leaf)
  T  every hex token in DEPMAP.md matches a recomputed hash of a file named on the same line
  X  cross-lineage identities (o20_verify vs f2ed548 and 20260923-03; kernel copies vs ece1cd5)
  R  rank-cut scan: SI20 directories at 431e83c / 62e782b7 / c0389a65 and the worktree
Replay (worktree root): PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 \
    teams/team-a/runs/20260924-05/si20-depmap-check/check_depmap.py
Writes check_depmap.json next to this script. Last line: CHECK DEPMAP PASS / FAIL.
"""
import gzip, hashlib, json, os, re, subprocess, sys
from collections import Counter

GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
RUNS = 'teams/team-a/runs/'
DM = os.path.join(ROOT, RUNS, '20260924-05/si20-depmap')
SI20_DIRS = [RUNS + '20260923-04/c14-orbit20-2/', RUNS + '20260923-04/xaudit-c14-orbit20-2/',
             RUNS + '20260924-04/si20-kernel-check/', RUNS + '20260924-04/si20-closure-audit/',
             RUNS + '20260924-04/resolve/si20-closure-audit-f0/', RUNS + '20260924-04/si20-release/']
PROD = RUNS + '20260923-04/c14-orbit20-2/'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def gshow(spec):
    r = subprocess.run([GIT, '-C', ROOT, 'show', spec], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def gls(commit, path):
    r = subprocess.run([GIT, '-C', ROOT, 'ls-tree', '-r', '--name-only', commit, path], capture_output=True, text=True)
    return r.stdout.split()


def wt(path):
    p = os.path.join(ROOT, path)
    return open(p, 'rb').read() if os.path.isfile(p) else None


fail = []
res = {}


def check(tag, cond, msg):
    if not cond:
        fail.append(f'{tag}: {msg}')


# ---------------- H: file records
dj_bytes = open(os.path.join(DM, 'depmap.json'), 'rb').read()
res['depmap_json_sha256'] = sha(dj_bytes)
D = json.loads(dj_bytes)
pin_cache = {}


def pin_files(key):
    if key not in pin_cache:
        hits = []
        for d in SI20_DIRS:
            for root, _, fs in os.walk(os.path.join(ROOT, d)):
                for f in fs:
                    rel = os.path.relpath(os.path.join(root, f), ROOT)
                    if rel.endswith('/' + key) or rel.endswith(key) and ('/' + key) in '/' + rel:
                        hits.append(rel)
        pin_cache[key] = sorted(set(hits))
    return pin_cache[key]


def pinned(pinrel, path, h):
    for line in open(os.path.join(ROOT, pinrel), encoding='utf-8', errors='replace'):
        parts = line.split()
        if len(parts) >= 2 and parts[0] == h:
            rel = parts[-1].lstrip('./')
            if path.endswith('/' + rel) or path == rel:
                return True
    return False


hashes = {}  # path -> sha256 (recomputed)
nfiles = 0
for f in D['files']:
    nfiles += 1
    p = f['path']
    if 'commit' not in f:
        b = gshow(p)
        check('H', b is not None, f'git show failed {p}')
    else:
        b = wt(p)
        check('H', b is not None, f'missing worktree file {p}')
        gb = gshow(f"{f['commit']}:{p}")
        check('H', (gb == b) == f['git_blob_equal'] and gb == b, f'git blob mismatch {p}')
    if b is None:
        continue
    h = sha(b)
    hashes[p] = h
    check('H', h == f['sha256'], f'sha256 mismatch {p}')
    check('H', len(b) == f['bytes'], f'bytes mismatch {p}')
    for key, claimed in f.get('pins', {}).items():
        pfs = pin_files(key)
        ok = any(pinned(pf, p, h) for pf in pfs)
        check('H', pfs and ok == claimed, f'pin {key} for {p}: found={ok} claimed={claimed} files={pfs}')
res['files_checked'] = nfiles

# ---------------- J: jobs
tot_rec = tot_leaf = 0
fam_tot = Counter()
by_base = {}
for j in D['jobs']:
    name = j['job']
    sub = 'certs_derived/' if '__' in name else 'certs_tile/'
    cp, hp = PROD + sub + name + '.jsonl.gz', PROD + sub + name + '.header.json'
    cb, hb = wt(cp), wt(hp)
    check('J', cb is not None and hb is not None, f'missing cert/header {name}')
    if cb is None or hb is None:
        continue
    check('J', sha(cb) == j['cert_sha256'], f'cert sha {name}')
    check('J', sha(hb) == j['header_sha256'], f'header sha {name}')
    check('J', gshow('431e83c:' + cp) == cb, f'cert not equal to 431e83c blob {name}')
    hdr = json.loads(hb)
    check('J', sorted(hdr['strong']) == sorted(j['strong']) and hdr['cells'] == j['cells']
          and hdr['signs'] == j['signs'] and hdr['si'] == 20 and hdr['holes'] == [[1, 1], [2, 2]],
          f'header fields {name}')
    check('J', 'rank_cut' not in hdr and 's1_reduced' not in hdr, f'rank-cut field in header {name}')
    recs = leaves = ta_rows = 0
    fams = Counter()
    with gzip.open(os.path.join(ROOT, cp), 'rt') as fh:
        for line in fh:
            if not line.strip():
                continue
            recs += 1
            stack = [json.loads(line)['tree']]
            while stack:
                n = stack.pop()
                if 'f' in n:
                    leaves += 1
                    for row, _ in n['f']:
                        fam = row.split(':')[0]
                        fams[fam] += 1
                    for k in ('rk', 'rkclip'):
                        check('J', k not in n, f'rank-cut key in leaf {name}')
                for k in ('lo', 'hi'):
                    if k in n:
                        stack.append(n[k])
                if 'c' in n:
                    stack.extend(n['c'].values())
    check('J', recs == j['records'], f'records {name}: {recs} vs {j["records"]}')
    check('J', leaves == j['leaves'], f'leaves {name}: {leaves} vs {j["leaves"]}')
    check('J', sorted(fams) == sorted(j['row_families']), f'families {name}: {sorted(fams)} vs {j["row_families"]}')
    check('J', (fams['ta'] > 0) == (j['ta_rows'] > 0), f'ta usage {name}')
    tot_rec += recs
    tot_leaf += leaves
    fam_tot.update(fams)
    by_base.setdefault(name.split('__')[0], []).append((recs, leaves))
res['jobs'] = len(D['jobs'])
res['records'] = tot_rec
res['leaves'] = tot_leaf
res['leaf_row_uses'] = dict(fam_tot)
check('J', len(D['jobs']) == 34 and tot_rec == 4854 and tot_leaf == 7732624, 'totals')
check('J', all(len(set(v)) == 1 for v in by_base.values()), 'images differ in record/leaf count')
res['image_groups'] = {k: [len(v), v[0]] for k, v in sorted(by_base.items())}

# ---------------- X: cross identities
X = {}
o20 = wt(PROD + 'o20_verify.py')
X['o20_verify==f2ed548'] = o20 == gshow('f2ed548:research/master/h16-c14-review-20260923/inputs/c14/orbit20/o20_verify.py')
X['o20_verify==20260923-03 worktree'] = o20 == wt(RUNS + '20260923-03/c14-orbit20/o20_verify.py')
X['o20_verify sha'] = sha(o20)
for f in ['xa_lib.py', 'kc_coupled.py', 'kc_strong.py', 'DERIVATION.md', 'DERIVATION_STRONG.md']:
    X['kernel/' + f + '==ece1cd5'] = wt(RUNS + '20260924-04/si20-kernel-check/kernel/' + f) == \
        gshow(f'ece1cd5:{RUNS}20260923-03/c14r2-kernelA-coupled/{f}')
X['kernel/DERIVATION.md==f2ed548 DV'] = wt(RUNS + '20260924-04/si20-kernel-check/kernel/DERIVATION.md') == \
    gshow('f2ed548:research/master/h16-c14-review-20260923/inputs/c14/coupled/DERIVATION.md')
res['cross'] = X
check('X', all(v for k, v in X.items() if k != 'o20_verify sha'), f'cross identity {X}')

# ---------------- T: hex tokens of DEPMAP.md
md = open(os.path.join(DM, 'DEPMAP.md'), encoding='utf-8').read().splitlines()
pool = dict(hashes)
for j in D['jobs']:
    sub = 'certs_derived/' if '__' in j['job'] else 'certs_tile/'
    pool[PROD + sub + j['job'] + '.jsonl.gz'] = j['cert_sha256']
pool['depmap.json'] = res['depmap_json_sha256']
# extra files named in DEPMAP but possibly absent from depmap.json
tok_re = re.compile(r'\b([0-9a-f]{64}|[0-9a-f]{6,16}\.\.\.[0-9a-f]{4}|[0-9a-f]{8,16}(?=\.\.\.|\b))')
UNMATCHED, UNASSOC, ntok = [], [], 0
SKIP = {'0652e0f6ff7512cace939dcab288549be9f27628512eccb7654d5729236593cf'}  # tar sha (not readable here)
for ln, line in enumerate(md, 1):
    for m in tok_re.finditer(line):
        t = m.group(1)
        if t in SKIP or not re.search(r'[a-f]', t) or re.fullmatch(r'[0-9a-f]{8}', t) and t in ('c0389a65', '62e782b7'):
            continue
        if t in ('c0389a65', '62e782b7', '431e83c', 'f2ed548', 'e4cc84d', 'ece1cd5', 'e07cb9d'):
            continue
        ntok += 1
        if '...' in t:
            pre, suf = t.split('...')
            hit = [p for p, h in pool.items() if h.startswith(pre) and h.endswith(suf)]
        else:
            hit = [p for p, h in pool.items() if h.startswith(t)]
        if not hit:
            UNMATCHED.append((ln, t))
            continue
        base = [os.path.basename(p) for p in hit]
        stems = [b.split('.')[0] for b in base]
        if not any(b in line or s in line for b, s in zip(base, stems)):
            UNASSOC.append((ln, t, base[:3]))
res['hex_tokens_checked'] = ntok
res['hex_unmatched'] = UNMATCHED
res['hex_unassociated'] = UNASSOC

# ---------------- R: rank-cut scan
pat = re.compile(r'rankcut|rank_cut|s1_reduced|s1red')
occ = []
imports = []
for commit, dirs in (('431e83c', SI20_DIRS[:2]), ('62e782b7', SI20_DIRS[2:5]), ('c0389a65', SI20_DIRS)):
    for d in dirs:
        for p in gls(commit, d):
            if p.endswith(('.gz', '.jsonl')):
                continue
            b = gshow(f'{commit}:{p}')
            if b is None:
                continue
            for i, line in enumerate(b.decode('utf-8', 'replace').splitlines(), 1):
                if pat.search(line):
                    occ.append((commit, p, i, line.strip()[:120]))
                    if p.endswith('.py') and re.match(r'\s*(import|from)\s', line) or 'importlib' in line or '__import__' in line:
                        imports.append((commit, p, i))
res['rankcut_occurrences_py'] = sorted({(c, p, i, l) for c, p, i, l in occ if p.endswith('.py')})
res['rankcut_occurrences_other_count'] = len([o for o in occ if not o[1].endswith('.py')])
res['rankcut_imports_in_si20'] = imports
check('R', not imports, f'rank-cut import in SI20: {imports}')
# whole teams/team-a worktree: which .py files import/contain the adapter module name
adapter_files = []
for root, _, fs in os.walk(os.path.join(ROOT, 'teams/team-a')):
    for f in fs:
        if f.endswith('.py'):
            rel = os.path.relpath(os.path.join(root, f), ROOT)
            txt = open(os.path.join(root, f), encoding='utf-8', errors='replace').read()
            if 'c14_rankcut' in txt:
                adapter_files.append(rel)
res['py_files_naming_c14_rankcut'] = sorted(adapter_files)
check('R', not any(any(rel.startswith(d) for d in SI20_DIRS) for rel in adapter_files), 'adapter named in SI20 dir')

for k in ('hex_unmatched', 'hex_unassociated'):
    check('T', not res[k], f'{k}: {res[k][:10]}')
res['fail'] = fail
json.dump(res, open(os.path.join(HERE, 'check_depmap.json'), 'w'), indent=1, sort_keys=True, default=list)
print('files', nfiles, 'jobs', res['jobs'], 'records', tot_rec, 'leaves', tot_leaf)
print('leaf row uses', dict(sorted(fam_tot.items())))
print('cross', {k: v for k, v in X.items()})
print('hex tokens', ntok, 'unmatched', UNMATCHED[:8], 'unassociated', UNASSOC[:8])
print('rank-cut .py occurrences in SI20 trees:')
for o in res['rankcut_occurrences_py']:
    print('  ', o[0], o[1].replace(RUNS, ''), o[2], '|', o[3][:80])
print('rank-cut imports in SI20:', imports)
print('teams/team-a .py naming c14_rankcut:', [p.replace(RUNS, '') for p in adapter_files])
print('depmap.json sha256', res['depmap_json_sha256'])
for f_ in fail[:30]:
    print('FAIL', f_)
print('CHECK DEPMAP', 'PASS' if not fail else f'FAIL ({len(fail)})')
sys.exit(0 if not fail else 1)
