#!/usr/bin/env python3
"""Resolver checks for h16w-release-diff presentation notes R2-R4 (Team A, run 20260924-04).

Own code (resolver h16w-release-diff-f1). Reads Git objects with READ-ONLY
commands only (git ls-tree, git show, git log). Imports no producer code: the
producer verifier is parsed with `ast` (never executed) to list the files and
certificate keys it can read. Exact arithmetic (Fraction / integers) only.

Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-04/resolve/h16w-release-diff-f1/r2r4_checks.py
Expected last line: R2R4 RESOLVER CHECKS PASS
Writes refs_table.json (small) next to this file. The run output is kept as
r2r4_checks_output.txt (NOT .log: the root .gitignore ignores *.log, which is R2).
"""
import ast
import fnmatch
import gzip
import hashlib
import json
import os
import re
import subprocess
import sys
from fractions import Fraction as Fr

GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
REL = 'cfe8ee49b15e93d5b482805b389dea335dea3c2f'   # Team B formal release (HANDOFF d7cda02)
PRE = 'b80738a23fd4fdd0af763ee730b789c2cbc9fa22'   # WIP preview audited by xaudit-b-h16w
H = 'teams/team-b/runs/20260923-01/h16w'
HERE = os.path.dirname(os.path.abspath(__file__))
FAILS = []


def git(*args, binary=False):
    assert args[0] in ('ls-tree', 'show', 'log'), args  # read-only whitelist
    out = subprocess.run([GIT] + list(args), check=True, capture_output=True).stdout
    return out if binary else out.decode('utf-8')


def need(cond, msg):
    print(('  ok   ' if cond else '  FAIL ') + msg)
    if not cond:
        FAILS.append(msg)


def tree_paths(commit, prefix=''):
    out = git('ls-tree', '-r', '--name-only', commit, *( [prefix] if prefix else [] ))
    return [p for p in out.splitlines() if p]


def blob_ids(commit, path):
    out = git('ls-tree', commit, path)
    return {l.split('\t', 1)[1]: l.split()[2] for l in out.splitlines() if l}


# ---------------------------------------------------------------- 0. objects
print('[0] objects')
rel_full = git('log', '-1', '--format=%H', REL).strip()
need(rel_full == REL, 'release commit resolves to %s' % REL)
h_all = tree_paths(REL, H + '/')
h_rel = sorted(p[len(H) + 1:] for p in h_all)
committed = set(h_rel)
repo_all = tree_paths(REL)
repo_set = set(repo_all)
man = json.loads(git('show', '%s:%s/EXCLUDED_FILES_MANIFEST.json' % (REL, H)))
man_paths = {f['path'] for f in man['files']}
need(sum(int(f['bytes']) for f in man['files']) == int(man['total_bytes']),
     'manifest total_bytes = exact sum of %d entries (%d)' % (len(man['files']), man['total_bytes']))
need(not (man_paths & committed), 'manifest paths and committed paths are disjoint')
print('  h16w files committed at release: %d; manifest entries: %d' % (len(committed), len(man_paths)))

# ------------------------------------------------ 1. R2: the verify.log file
print('[1] R2: cert/cert_w1050.verify.log')
claim = json.loads(git('show', '%s:%s/claim.json' % (REL, H)))
VLOG = H + '/cert/cert_w1050.verify.log'
need(VLOG in claim['evidence'], 'claim.json evidence cites %s' % VLOG)
need('cert/cert_w1050.verify.log' not in committed, 'verify.log NOT committed at release')
need('cert/cert_w1050.verify.log' not in man_paths, 'verify.log NOT in EXCLUDED_FILES_MANIFEST.json')
hist = git('log', '--all', '--format=%H', '--', VLOG).split()
need(len(hist) == 0, 'verify.log path occurs in no commit of any ref (git log --all: %d)' % len(hist))
root_ignore = git('show', '%s:.gitignore' % REL).splitlines()
need('*.log' in root_ignore, "root .gitignore at release contains the rule '*.log'")
need(fnmatch.fnmatch('cert_w1050.verify.log', '*.log'), "basename matches '*.log' (never staged by default)")
nlog = {r: sum(1 for p in tree_paths(r) if p.endswith('.log'))
        for r in (REL, 'HEAD', 'origin/main', 'origin/codex/team-b-wip')}
need(all(v == 0 for v in nlog.values()), 'no *.log file is committed in any inspected ref: %s' % nlog)
rep0 = claim['replay'][0]
need('h16w_certificate.py' in rep0 and 'cert/cert_w1050.json.gz' in rep0 and 'H16W CERTIFICATE PASS' in rep0
     and '113923' in rep0, 'claim.json replay[0] = command + expected output that the log would record')

# ------------------------------- 2. every path reference in the release text
print('[2] every file reference in the release text files')
TEXTS = ['H16W.tex', 'H16W_lemmas.tex', 'H16W_rules.tex', 'H16W_cert.tex', 'H16W_results.tex',
         'H16W_limits.tex', 'REPORT.md', 'claim.json', 'checkpoint.json']
EXT = ('.log', '.json', '.gz', '.py', '.sh', '.txt', '.out', '.js', '.tex', '.md', '.output', '.*')
DIRS = ('cert', 'controls', 'discovery', 'campaign', 'teams', 'archive', 'tasks', '..', 'research',
        'control', '$H')
TOK = re.compile(r'[A-Za-z0-9_*.$\-]+(?:/[A-Za-z0-9_*.\-]*)*')
basename_index = {}
for p in repo_all:
    basename_index.setdefault(p.rsplit('/', 1)[-1], []).append(p)


def norm(tok, src_dir):
    t = tok.rstrip('.,;:)')
    if t.startswith('$H/'):
        t = t[3:]
    if t.startswith(H + '/'):
        t = t[len(H) + 1:]
    if t.startswith('../'):
        parts = (src_dir + '/' + t).split('/')
        stack = []
        for q in parts:
            if q == '..':
                stack.pop()
            elif q:
                stack.append(q)
        return 'REPO:' + '/'.join(stack)
    if t.split('/')[0] in ('teams', 'archive', 'research', 'control'):
        return 'REPO:' + t
    return t


def classify(t):
    if t.startswith('REPO:'):
        p = t[5:]
        if '*' in p:
            n = len(fnmatch.filter(repo_all, p))
            return ('REPO-GLOB(%d)' % n) if n else 'DANGLING'
        if p in repo_set or any(q.startswith(p.rstrip('/') + '/') for q in repo_all):
            return 'REPO'
        return 'DANGLING'
    if '/' not in t:                                   # bare file name or bare glob
        if '*' in t:
            c = [p for p in committed if fnmatch.fnmatch(p.rsplit('/', 1)[-1], t)]
            m = [p for p in man_paths if fnmatch.fnmatch(p.rsplit('/', 1)[-1], t)]
            return 'BARE-GLOB(c%d,m%d)' % (len(c), len(m))
        c = [p for p in committed if p.rsplit('/', 1)[-1] == t]
        if c:
            return 'COMMITTED'
        if [p for p in man_paths if p.rsplit('/', 1)[-1] == t]:
            return 'MANIFEST'
        if t in basename_index:
            return 'REPO'
        return 'DANGLING'
    if t.endswith('/'):
        c = [p for p in committed if p.startswith(t)]
        m = [p for p in man_paths if p.startswith(t)]
        return 'DIR(c%d,m%d)' % (len(c), len(m)) if (c or m) else 'DANGLING'
    if '*' in t:
        c = fnmatch.filter(committed, t)
        m = fnmatch.filter(man_paths, t)
        if c and not m:
            return 'GLOB-COMMITTED(%d)' % len(c)
        if m and not c:
            return 'GLOB-MANIFEST(%d)' % len(m)
        if c and m:
            return 'GLOB-MIXED(c%d,m%d)' % (len(c), len(m))
        return 'DANGLING'
    if t in committed:
        return 'COMMITTED'
    if t in man_paths:
        return 'MANIFEST'
    return 'DANGLING'


def is_ref(tok):
    t = tok.rstrip('.,;:)')
    if not re.search(r'[A-Za-z]', t) or t in ('.', '..'):
        return False
    if t.startswith('.') and '/' not in t and t.count('.') == 1:   # a bare extension such as '.md'
        return False
    first = t.split('/')[0]
    if '/' in t and first in DIRS:
        return True
    return t.lower().endswith(EXT) and not re.fullmatch(r'[0-9.]+', t)


refs = {}
proof_lines = {}
for f in TEXTS:
    raw = git('show', '%s:%s/%s' % (REL, H, f))
    lines = raw.splitlines()
    inproof = False
    pl = set()
    ENVS = ('proof', 'theorem', 'lemma', 'proposition', 'corollary', 'definition', 'claim')
    for i, line in enumerate(lines, 1):
        if f.endswith('.tex'):
            if any(r'\begin{%s}' % e in line for e in ENVS):
                inproof = True
            if inproof:
                pl.add(i)
            if any(r'\end{%s}' % e in line for e in ENVS):
                inproof = False
            text = line.split('%', 1)[0] if not line.lstrip().startswith('python') else line
            text = text.replace('\\_', '_').replace('\\texttt{', ' ').replace('}', ' ').replace('{', ' ')
        else:
            text = line
        for tok in TOK.findall(text):
            if not is_ref(tok):
                continue
            t = norm(tok, H)
            key = (f, t)
            refs.setdefault(key, {'file': f, 'ref': t, 'lines': [], 'class': classify(t)})
            refs[key]['lines'].append(i)
    proof_lines[f] = pl

counts = {}
for r in refs.values():
    k = r['class'].split('(')[0]
    counts[k] = counts.get(k, 0) + 1
print('  distinct (file, reference) pairs: %d; by class: %s' % (len(refs), dict(sorted(counts.items()))))
bad_class = [r for r in refs.values() if r['class'] == 'DANGLING' or r['class'].startswith(('MANIFEST', 'GLOB-MANIFEST', 'GLOB-MIXED', 'DIR', 'BARE-GLOB'))]
for r in sorted(bad_class, key=lambda r: (r['file'], r['lines'][0])):
    print('    %-17s l.%-12s %-26s %s' % (r['file'], ','.join(map(str, r['lines'][:4])), r['class'], r['ref']))

# R3 specifics: every cert/sub reference that names a path is hash-pinned in the manifest
sub_refs = [r for r in refs.values() if r['ref'].startswith('cert/sub/')]
sub_ok = all(r['class'] in ('MANIFEST',) or r['class'].startswith(('GLOB-MANIFEST', 'DIR(c0')) for r in sub_refs)
need(sub_ok, 'R3: every cert/sub/ reference (%d pairs) resolves to manifest-pinned files only' % len(sub_refs))
need(len(fnmatch.filter(man_paths, 'cert/sub/w1050_*')) >= 50,
     'R3: glob cert/sub/w1050_* matches %d manifest entries (>= 37 merged + 13 grafted pieces)'
     % len(fnmatch.filter(man_paths, 'cert/sub/w1050_*')))

# Cross-commit reference named in H16W_limits.tex l.52-58 (Team A rd-zone-2 read at 92c4878).
XREF = {'claim_*.json': ('92c4878', 'teams/team-a/runs/20260923-03/rd-zone-2/claim_*.json')}
for pat, (cm, full) in XREF.items():
    n = len(fnmatch.filter(tree_paths(cm, 'teams/team-a/runs/20260923-03/rd-zone-2/'), full))
    need(n > 0, 'cross-commit reference %s resolves to %d files at %s' % (pat, n, cm))
    for r in refs.values():
        if r['ref'] == pat:
            r['class'] = 'XREF(%s,%d)' % (cm, n)


def status(r):
    c, t = r['class'], r['ref']
    if t.endswith('.log'):
        return 'LOG-UNCOMMITTED' if not c.startswith(('COMMITTED', 'GLOB-COMMITTED')) else 'OK-COMMITTED'
    if c in ('COMMITTED', 'REPO') or c.startswith(('GLOB-COMMITTED', 'REPO-GLOB', 'XREF')):
        return 'OK-COMMITTED'
    m = re.fullmatch(r'(DIR|BARE-GLOB)\(c(\d+),m(\d+)\)', c)
    if m and int(m.group(2)) > 0 and int(m.group(3)) == 0:
        return 'OK-COMMITTED'
    if c == 'MANIFEST' or c.startswith('GLOB-MANIFEST') or (m and int(m.group(2)) == 0 and int(m.group(3)) > 0):
        return 'EXCLUDED-PINNED'
    if t.startswith('tasks/'):
        return 'TRANSCRIPT'
    return 'OTHER'


st = {}
for r in refs.values():
    r['status'] = status(r)
    st.setdefault(r['status'], []).append(r)
print('  final status: %s' % {k: len(v) for k, v in sorted(st.items())})
need('OTHER' not in st, 'every reference is committed, excluded-and-pinned, an uncommitted *.log, or a transcript')
# every uncommitted log names the output of a COMMITTED producing command (my mapping, from the TeX context)
PRODUCERS = [
    (r'verify\.log$', ['h16w_certificate.py', 'cert/cert_w1050.json.gz', 'cert/probe_1035.json.gz', 'cert/probe_1042.json.gz']),
    (r'residual\.log$', ['h16w_residual.py', 'cert/partial_w1050.json.gz']),
    (r'soundness_targets|_21_20\.log$|rev4\.log$', ['controls/soundness_targets.py', 'discovery/cover_search_v2.js']),
    (r'mutation_test|_1050\.log$|_1042\.log$', ['controls/mutation_test.py']),
    (r'zdisk_control', ['controls/zdisk_control.py']),
    (r'_521_500\.log$', ['controls/random_control.py', 'controls/soundness_targets.py']),
    (r'^\*\.log$', ['discovery/h16w_search.js', 'campaign/CAMPAIGNS.json']),
]
unmapped = []
for r in st.get('LOG-UNCOMMITTED', []):
    hit = [prods for pat, prods in PRODUCERS if re.search(pat, r['ref'])]
    if not hit or not all(p in committed for p in hit[0]):
        unmapped.append(r['ref'])
    else:
        r['producer'] = hit[0][0]
need(not unmapped, 'every uncommitted log is the output of a committed replay/discovery command (unmapped: %s)' % unmapped)

# no proof environment cites a non-committed file
in_proof_bad = [r for r in refs.values() if r['file'].endswith('.tex')
                and any(l in proof_lines[r['file']] for l in r['lines'])
                and r['class'] not in ('COMMITTED', 'REPO')]
in_proof_bad = [r for r in in_proof_bad if r['status'] != 'OK-COMMITTED']
need(not in_proof_bad, 'no proof/theorem/lemma/proposition/corollary/definition environment cites a dangling or excluded file (%d env lines scanned)'
     % sum(len(v) for v in proof_lines.values()))
in_proof = sorted({r['ref'] for r in refs.values() if r['file'].endswith('.tex')
                   and any(l in proof_lines[r['file']] for l in r['lines'])})
print('  files cited inside proof/statement environments: %s' % in_proof)
PROOF_INPUTS = ['H16W.tex', 'H16W_lemmas.tex', 'H16W_rules.tex', 'H16W_cert.tex', 'H16W_results.tex',
                'h16w_certificate.py', 'cert/cert_w1050.json.gz', 'h16w_lemmas_check.py', 'h16w_exact.py']
need(all(p in committed for p in PROOF_INPUTS), 'all proof inputs committed at release: %s' % PROOF_INPUTS)

# ------------------------------------------- 3. what the verifier can read
print('[3] verifier input surface (ast, not executed)')
src = git('show', '%s:%s/h16w_certificate.py' % (REL, H))
tree = ast.parse(src)
imports = sorted({a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names} |
                 {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)})
need(set(imports) <= {'gzip', 'json', 'sys', 'fractions'}, 'imports only stdlib gzip/json/sys/fractions: %s' % imports)
opens, modes = [], []
for n in ast.walk(tree):
    if isinstance(n, ast.Call):
        fn = n.func
        name = fn.attr if isinstance(fn, ast.Attribute) else getattr(fn, 'id', '')
        if name == 'open':
            opens.append(ast.unparse(n.args[0]) if n.args else '?')
            modes += [a.value for a in n.args[1:2] if isinstance(a, ast.Constant)]
need(opens and all(a == 'path' for a in opens), 'every open() takes the verify(path) argument: %s' % opens)
names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
danger = names & {'exec', 'eval', '__import__', 'compile', 'importlib', 'os', 'io', 'pathlib', 'subprocess', 'stdin', 'builtins', 'getattr', '__builtins__'}
need(not danger, 'no exec/eval/__import__/os/io/pathlib/subprocess/stdin/getattr in the verifier (found: %s)' % sorted(danger))
need(all('w' not in m and 'a' not in m for m in modes), 'no write/append mode in any open(): %s' % modes)
verify_fn = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'verify'][0]
read_keys = set()
for n in ast.walk(verify_fn):
    if isinstance(n, ast.Subscript) and isinstance(n.value, ast.Name) and n.value.id == 'd' \
            and isinstance(n.slice, ast.Constant):
        read_keys.add(n.slice.value)
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == 'get' \
            and isinstance(n.func.value, ast.Name) and n.func.value.id == 'd' and n.args \
            and isinstance(n.args[0], ast.Constant):
        read_keys.add(n.args[0].value)
all_str = {n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
need('grafted' not in all_str and 'subtrees' not in all_str and not any('sub/' in s or '.log' in s for s in all_str),
     "verifier source has no string 'grafted', 'subtrees', 'sub/' or '.log'")
print('  certificate keys read by verify(): %s' % sorted(read_keys))
main_fn = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'main'][0]
need('verify(p)' in ast.unparse(main_fn) and 'argv[1:]' in ast.unparse(main_fn),
     'main() verifies exactly the files named on the command line')

# ------------------------------------------------- 4. the certificate itself
print('[4] certificate bytes and unread metadata')
cb = git('show', '%s:%s/cert/cert_w1050.json.gz' % (REL, H), binary=True)
sha = hashlib.sha256(cb).hexdigest()
need(sha == 'f8f5c465de87acb48c1de8fa2024731e46e202509a9e29b7b8fd58c355a64df5', 'cert_w1050.json.gz sha256 %s...%s' % (sha[:8], sha[-6:]))
pre = blob_ids(PRE, '%s/cert/cert_w1050.json.gz' % H)
rel = blob_ids(REL, '%s/cert/cert_w1050.json.gz' % H)
need(pre == rel and len(rel) == 1, 'certificate blob id identical at b80738a and release')
d = json.loads(gzip.decompress(cb).decode('utf-8'))
meta = sorted(set(d) - read_keys)
print('  top-level keys present but never read by the verifier: %s' % meta)
need({'grafted'} <= set(meta), "'grafted' (graft provenance naming cert/sub pieces) is unread metadata")
need(Fr(d['w1'][0], d['w1'][1]) == Fr(21, 20) and Fr(d['L'][0], d['L'][1]) == Fr(11689, 2500),
     'certificate header w1 = 21/20, L = 11689/2500 = V (exact)')
print('  len(fails) = %d, len(grafted) = %d, len(subtrees) = %d' % (len(d.get('fails') or []), len(d.get('grafted') or []), len(d.get('subtrees') or [])))
need(d.get('n_fail', 0) == 0 and not d.get('timeout') and 'f' not in d['codes'] and not d.get('fails'),
     'no failed cell, no timeout, no f code in the final certificate (so no cert/sub piece is needed to fill a hole)')

# ------------------------------------------------ 5. R4: producer_commit null
print('[5] R4: producer_commit')
need(claim.get('producer_commit', 'MISSING') is None, 'claim.json producer_commit is null at release')
cp = blob_ids(PRE, '%s/claim.json' % H)
cr = blob_ids(REL, '%s/claim.json' % H)
need(cp == cr, 'claim.json blob identical at b80738a and release (written before the release commit existed)')
raw_claim = git('show', '%s:%s/claim.json' % (REL, H), binary=True)
bid = hashlib.sha1(b'blob %d\x00' % len(raw_claim) + raw_claim).hexdigest()
need(bid == list(cr.values())[0], 'blob id = SHA-1("blob n\\0"+content) of claim.json (recomputed)')
# chain: claim.json -> h16w tree -> ... -> root tree -> commit
child_id, path = bid, '%s/claim.json' % H
parts = path.split('/')
for depth in range(len(parts) - 1, -1, -1):
    tpath = '/'.join(parts[:depth])
    listing = git('ls-tree', '%s:%s' % (REL, tpath) if tpath else REL + '^{tree}')
    body = b''
    ent = []
    for l in listing.splitlines():
        meta_, name = l.split('\t', 1)
        mode, typ, oid = meta_.split()
        ent.append((name + ('/' if typ == 'tree' else ''), mode, name, oid))
    ent.sort(key=lambda e: e[0].encode())
    assert any(e[2] == parts[depth] and e[3] == child_id for e in ent), (tpath, parts[depth])
    for _, mode, name, oid in ent:
        body += mode.lstrip('0').encode() + b' ' + name.encode() + b'\x00' + bytes.fromhex(oid)
    child_id = hashlib.sha1(b'tree %d\x00' % len(body) + body).hexdigest()
root_tree = git('log', '-1', '--format=%T', REL).strip()
need(child_id == root_tree, 'recomputed tree chain claim.json -> root tree %s... = commit tree field' % root_tree[:10])
print('  hence the release commit id is SHA-1 of an object containing a hash chain over claim.json bytes;')
print('  a claim.json naming its own commit would need a SHA-1 fixed point: null is the only feasible value.')
handoff = git('show', 'd7cda02:teams/team-b/HANDOFF.md')
need(REL in handoff and 'TEAM-B-R02-H16W' in handoff, 'Team B HANDOFF at d7cda02 names %s for TEAM-B-R02-H16W' % REL[:12])

# ------------------------------------------- 6. negative control E1 (Fraction)
print('[6] negative control E1 (actual packing at U < V): M3 vacuity')
e1 = json.load(open('archive/legacy_workspace/candidate_data.json'))
w0 = Fr(21, 20)
eps = Fr(1, 10 ** 50)       # 60-digit decimals: |exact - rational| <= 2*10^-60 per width
wide = sum(1 for s in e1['squares'] if abs(Fr(s['cos'])) + abs(Fr(s['sin'])) > w0 + eps)
narrow = sum(1 for s in e1['squares'] if abs(Fr(s['cos'])) + abs(Fr(s['sin'])) < w0 - eps)
need(len(e1['squares']) == 17 and wide + narrow == 17 and wide >= 3,
     'E1: %d squares of width > 21/20, %d below (none within 1e-50): M3 holds, H16W vacuous' % (wide, narrow))
need(Fr(e1['L']) < Fr(11689, 2500), 'E1 side < V')

json.dump(sorted(refs.values(), key=lambda r: (r['file'], r['lines'][0])),
          open(os.path.join(HERE, 'refs_table.json'), 'w'), indent=0)
print('refs_table.json written (%d rows)' % len(refs))
if FAILS:
    print('R2R4 RESOLVER CHECKS FAIL: %d' % len(FAILS))
    sys.exit(1)
print('R2R4 RESOLVER CHECKS PASS')
