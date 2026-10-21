#!/usr/bin/env python3
"""h16w-f1-review: byte comparison of Team B's h16w release tree, cfe8ee4 vs c49fc63 (and fa952bce).

Own code; reads blobs only with `git ls-tree` and `git show` (read-only).  Run from the worktree root:
    /opt/homebrew/bin/python3 teams/team-a/runs/20260924-05/h16w-f1-review/sha_compare.py
Prints one line per changed/added/deleted file, a sha256 line for the load-bearing files, and
the final verdict line  SHA COMPARE: ... .
"""
import hashlib, subprocess

GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
P = 'teams/team-b/runs/20260923-01/h16w/'
BASE = 'cfe8ee49b15e93d5b482805b389dea335dea3c2f'
NEW = 'c49fc63359ef6f96a8a57465da52f40120679358'
CLAIM = 'fa952bce'
LOADBEARING = ['h16w_certificate.py', 'h16w_exact.py', 'h16w_lemmas_check.py', 'h16w_residual.py',
               'cert/cert_w1050.json.gz', 'H16W.tex', 'H16W_lemmas.tex']


def tree(c):
    out = subprocess.run([GIT, 'ls-tree', '-r', c, P], capture_output=True, text=True, check=True).stdout
    res = {}
    for line in out.splitlines():
        meta, path = line.split('\t', 1)
        mode, typ, blob = meta.split()
        res[path[len(P):]] = (mode, blob)
    return res


def sha(c, rel):
    data = subprocess.run([GIT, 'show', f'{c}:{P}{rel}'], capture_output=True, check=True).stdout
    return hashlib.sha256(data).hexdigest(), len(data)


a, b = tree(BASE), tree(NEW)
added = sorted(set(b) - set(a)); deleted = sorted(set(a) - set(b))
common = sorted(set(a) & set(b))
changed = [f for f in common if a[f] != b[f]]
same = [f for f in common if a[f] == b[f]]
n_sha_equal = 0
for f in same:                      # sha256 of every unchanged file at both commits
    if sha(BASE, f) == sha(NEW, f):
        n_sha_equal += 1
print(f'files: base {len(a)}, new {len(b)}, common {len(common)}, unchanged {len(same)} '
      f'(sha256 equal at both commits: {n_sha_equal}), changed {len(changed)}, added {len(added)}, deleted {len(deleted)}')
for f in changed: print('CHANGED', f)
for f in added: print('ADDED  ', f)
for f in deleted: print('DELETED', f)
for f in LOADBEARING:
    h, n = sha(NEW, f)
    print(f'sha256 {f}: {h[:16]}...{h[-6:]} ({n} bytes) unchanged={a.get(f) == b.get(f)}')
nontex_changed = [f for f in changed + added + deleted if not f.endswith('.tex')]
print('non-.tex changes:', nontex_changed)
c = tree(CLAIM)
print('claim.json blob at fa952bce == at c49fc63:', c['claim.json'] == b['claim.json'])
print('fa952bce tree vs cfe8ee4 differs only in:', sorted(f for f in set(a) | set(c) if a.get(f) != c.get(f)))
ok = (n_sha_equal == len(same) and not deleted
      and set(nontex_changed) <= {'checkpoint.json', 'claim.json', 'WORDING_FIX_F1.md'}
      and all(a.get(f) == b.get(f) for f in LOADBEARING))
print('SHA COMPARE:', 'PASS (certificate, verifier and all checker/control/campaign files byte-identical)' if ok else 'FAIL')
