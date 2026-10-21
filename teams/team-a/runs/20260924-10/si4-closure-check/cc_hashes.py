#!/opt/homebrew/bin/python3
"""si4-closure-check item 1 (own code): sha256 of the frozen certs vs FROZEN_SHA256_SPAWNER.txt
(working-tree file AND the committed blob at 2c1c0c40), and exact directory listing.
Run from the worktree root. Writes cc_hashes.json in this directory."""
import hashlib, json, os, subprocess, sys
WT = os.getcwd()
M = 'teams/team-a/runs/20260924-06/c14r3-moving/work4'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cc_hashes.json')
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
txt = open(os.path.join(M, 'FROZEN_SHA256_SPAWNER.txt'), 'rb').read()
blob = subprocess.run([GIT, 'show', '2c1c0c40:' + M + '/FROZEN_SHA256_SPAWNER.txt'], capture_output=True, check=True).stdout
assert txt == blob, 'working FROZEN file differs from committed blob'
exp = {}
for line in txt.decode().splitlines():
    if line.strip():
        h, p = line.split(None, 1); exp[p.strip()] = h
listing = sorted('certs/' + f for f in os.listdir(os.path.join(M, 'certs')))
assert listing == sorted(exp), ('listing mismatch', set(listing) ^ set(exp))
res = {}
for p in sorted(exp):
    got = sha(os.path.join(M, p)); res[p] = got
    assert got == exp[p], ('HASH MISMATCH', p)
    st = os.stat(os.path.join(M, p)); assert not (st.st_mode & 0o222), ('writable', p)
json.dump({'frozen_blob_sha256': hashlib.sha256(txt).hexdigest(), 'files': res}, open(OUT, 'w'), indent=1)
print('HASHES OK', len(res), 'files; FROZEN file == blob 2c1c0c40; all read-only')
