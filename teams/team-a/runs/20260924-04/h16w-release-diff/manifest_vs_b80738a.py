"""h16w-release-diff (Team A): compare the 113 files deleted between b80738a and cfe8ee4 under
teams/team-b/runs/20260923-01/h16w/ with the sha256/bytes pinned in the release's
EXCLUDED_FILES_MANIFEST.json. Own code; reads blobs with read-only `git show`. Exits nonzero on mismatch.
usage: /opt/homebrew/bin/python3 manifest_vs_b80738a.py   (run from the worktree root)
"""
import hashlib, json, subprocess, sys
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
P = 'teams/team-b/runs/20260923-01/h16w/'
OLD, NEW = 'b80738a', 'cfe8ee4'

def run(*a):
    return subprocess.run([GIT] + list(a), check=True, capture_output=True).stdout

def tree(c):
    out = {}
    for line in run('ls-tree', '-r', c, P).decode().splitlines():
        meta, path = line.split('\t', 1)
        out[path[len(P):]] = meta.split()[2]
    return out

old, new = tree(OLD), tree(NEW)
deleted = sorted(set(old) - set(new))
added = sorted(set(new) - set(old))
common = sorted(set(old) & set(new))
changed = [p for p in common if old[p] != new[p]]
print('b80738a files %d; cfe8ee4 files %d; common %d (blob-identical %d); deleted %d; added %d'
      % (len(old), len(new), len(common), len(common) - len(changed), len(deleted), len(added)))
print('added:', added)
man = json.loads(run('show', NEW + ':' + P + 'EXCLUDED_FILES_MANIFEST.json'))
mf = {f['path']: f for f in man['files']}
ok = True
eol_only = []
nonsub_deleted = [p for p in deleted if not p.startswith('cert/sub/')]
if nonsub_deleted:
    ok = False
    print('DELETED OUTSIDE cert/sub/:', nonsub_deleted)
for p in deleted:
    b = run('show', OLD + ':' + P + p)
    h = hashlib.sha256(b).hexdigest()
    m = mf.get(p)
    if m is None or m['sha256'] != h or m['bytes'] != len(b):
        crlf = b.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')
        if m is not None and m['sha256'] == hashlib.sha256(crlf).hexdigest() and m['bytes'] == len(crlf):
            eol_only.append(p)
            print('EOL-ONLY DIFFERENCE %s: b80738a bytes (LF, %d) with LF->CRLF give the manifest sha256/bytes (%d)'
                  % (p, len(b), len(crlf)))
            continue
        ok = False
        print('MISMATCH', p, len(b), h[:16], m)
extra = sorted(set(mf) - set(deleted))
print('manifest entries %d; = deleted-from-b80738a %d + not-in-b80738a %d'
      % (len(mf), len([p for p in deleted if p in mf]), len(extra)))
print('manifest-only entries (never in b80738a):', len(extra), 'e.g.', extra[:6])
print('sum bytes manifest %d (stated total_bytes %d)' % (sum(f['bytes'] for f in man['files']), man['total_bytes']))
for c in ('cert/cert_w1050.json.gz', 'cert/partial_w1050.json.gz', 'h16w_certificate.py', 'H16W_results.tex', 'claim.json', 'REPORT.md'):
    if c in new:
        print('sha256 %s = %s' % (c, hashlib.sha256(run('show', NEW + ':' + P + c)).hexdigest()))
print('DELETED FILES == MANIFEST BYTES (up to EOL on %d file(s)): %s' % (len(eol_only), ok))
sys.exit(0 if ok else 1)
