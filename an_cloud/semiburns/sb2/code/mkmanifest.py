"""MANIFEST.json: SHA-256 of code, checkers, specs, manifests, logs; per-layer combined hash of the certificate files."""
import os, json, hashlib, glob
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
out = {'files': {}, 'cert_dirs': {}}
for pat in ('code/*.py', 'code/*.sh', 'check2/*.py', 'g10src/*.py', 'data/*.json', 'logs/check_*.log', 'tex/*.tex', 'tex/*.pdf',
            'runs/nc_v3/nc_results.json', 'runs/ncp.jsonl', 'runs/prod_v*.jsonl', 'runs/handover/*.json', 'STATE.md', 'RESULT.md'):
    for p in sorted(glob.glob(os.path.join(R, pat))):
        out['files'][os.path.relpath(p, R)] = sha(p)
for d in sorted(glob.glob(os.path.join(R, 'certs', 'v*'))):
    if 'abort' in d:
        continue
    fs = sorted(glob.glob(os.path.join(d, '*.json')))
    h = hashlib.sha256()
    for f in fs:
        h.update((os.path.basename(f) + sha(f)).encode())
    out['cert_dirs'][os.path.relpath(d, R)] = {'n': len(fs), 'combined_sha256': h.hexdigest()}
json.dump(out, open(os.path.join(R, 'MANIFEST.json'), 'w'), indent=1)
print(len(out['files']), 'files;', out['cert_dirs'])
