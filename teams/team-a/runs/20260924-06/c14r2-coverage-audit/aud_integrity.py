#!/usr/bin/env python3
"""Auditor's own integrity check of the c14r2-merge certificate set (not the producer's r2_integrity.py).
Run from the worktree root:  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-06/c14r2-coverage-audit/aud_integrity.py
Checks: (a) certs/ holds exactly the manifest's file names; (b) sha256 and byte size of every certs/ file equal the
manifest; (c) every origin path exists, has the same sha256 (and records whether it is the same inode);
(d) every RELEASE_R2_FILES.txt line (sha256, path) matches the bytes on disk; (e) the manifest's
code_and_verdicts_sha256 and HASHES.txt match disk; (f) the load_bearing flags vs file kinds.
Writes aud_integrity.json (small) in this directory."""
import hashlib, json, os, sys, collections
ROOT = os.getcwd()
M = 'teams/team-a/runs/20260923-03/c14r2-merge'
OUT = 'teams/team-a/runs/20260924-06/c14r2-coverage-audit/aud_integrity.json'
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        while True:
            b = f.read(1 << 22)
            if not b: break
            h.update(b)
    return h.hexdigest()
man = json.load(open(os.path.join(M, 'MERGED_R2_CERT_MANIFEST.json')))
files = man['certs']['files']
res = {'manifest_sha256': sha(os.path.join(M, 'MERGED_R2_CERT_MANIFEST.json'))}
ondisk = sorted(os.listdir(os.path.join(M, 'certs')))
res['certs_n_on_disk'] = len(ondisk)
res['certs_n_manifest'] = len(files)
res['certs_n_field'] = man['certs']['n_files']
res['names_only_on_disk'] = sorted(set(ondisk) - set(files))[:20]
res['names_only_in_manifest'] = sorted(set(files) - set(ondisk))[:20]
bad_sha, bad_size, bad_origin, origin_missing, origin_diff_inode = [], [], [], [], []
tot = 0
cache = {}
for i, (name, e) in enumerate(sorted(files.items())):
    p = os.path.join(M, 'certs', name)
    if not os.path.exists(p):
        continue
    st = os.stat(p)
    tot += st.st_size
    if st.st_size != e['bytes']: bad_size.append(name)
    h = sha(p); cache[os.path.realpath(p)] = h
    if h != e['sha256']: bad_sha.append(name)
    o = e['origin']
    if o.startswith('teams/'):
        if not os.path.exists(o):
            origin_missing.append(name)
        else:
            so = os.stat(o)
            if (so.st_ino, so.st_dev) != (st.st_ino, st.st_dev):
                origin_diff_inode.append(name)
                if sha(o) != e['sha256']: bad_origin.append(name)
    if i % 1000 == 0:
        print('hashed', i, file=sys.stderr, flush=True)
res.update(total_bytes_on_disk=tot, total_bytes_field=man['certs']['total_bytes'], bad_sha=bad_sha[:20], n_bad_sha=len(bad_sha),
           bad_size=bad_size[:20], n_bad_size=len(bad_size), origin_missing=origin_missing[:20], n_origin_missing=len(origin_missing),
           n_origin_diff_inode=len(origin_diff_inode), origin_diff_inode_sample=origin_diff_inode[:10], bad_origin=bad_origin[:20], n_bad_origin=len(bad_origin))
# load-bearing flag statistics
lb = collections.Counter((n.split('_')[0], e['load_bearing']) for n, e in files.items())
res['load_bearing_by_prefix'] = {f'{a}|{b}': c for (a, b), c in sorted(lb.items())}
# origins by source directory
res['origin_dirs'] = dict(collections.Counter('/'.join(e['origin'].split('/')[:6]) if e['origin'].startswith('teams/') else e['origin'] for e in files.values()))
# RELEASE_R2_FILES.txt
rel_bad, rel_missing, rel_n = [], [], 0
for line in open(os.path.join(M, 'RELEASE_R2_FILES.txt')):
    line = line.rstrip('\n')
    if not line.strip(): continue
    h, p = line.split('  ', 1)
    rel_n += 1
    if not os.path.exists(p):
        rel_missing.append(p); continue
    rp = os.path.realpath(p)
    hh = cache.get(rp)
    if hh is None:
        # hard link of a certs/ file? compare by inode
        hh = sha(p)
    if hh != h: rel_bad.append(p)
res.update(release_lines=rel_n, release_missing=rel_missing[:20], n_release_missing=len(rel_missing), release_bad=rel_bad[:20], n_release_bad=len(rel_bad))
# code_and_verdicts
cv_bad = [k for k, v in man['code_and_verdicts_sha256'].items() if sha(os.path.join(M, k)) != v]
res['code_and_verdicts_bad'] = cv_bad
hb = []
for line in open(os.path.join(M, 'HASHES.txt')):
    if not line.strip(): continue
    h, p = line.split()
    if sha(os.path.join(M, p)) != h: hb.append(p)
res['hashes_txt_bad'] = hb
json.dump(res, open(OUT, 'w'), indent=1, sort_keys=True)
ok = not (res['names_only_on_disk'] or res['names_only_in_manifest'] or bad_sha or bad_size or origin_missing or bad_origin or rel_missing or rel_bad or cv_bad or hb)
print('AUD INTEGRITY', 'PASS' if ok else 'FAIL', json.dumps({k: res[k] for k in ['certs_n_on_disk','certs_n_manifest','n_bad_sha','n_bad_size','n_origin_missing','n_origin_diff_inode','n_bad_origin','release_lines','n_release_missing','n_release_bad','total_bytes_on_disk','total_bytes_field']}))
