# make_manifest.py -- SHA-256 manifest of all S8 files (own code). Data: Kleddamag v1.1.0 (MIT).
import os, hashlib, json, datetime
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = {'created': datetime.datetime.now().isoformat(), 'attribution': 'Data: Kleddamag/17-squares-certified-bound v1.1.0 (commit 13821dd), MIT licence, Copyright (c) 2026 Kleddamag and contributors', 'files': {}}
for root, dirs, files in os.walk(W):
    dirs[:] = [d for d in dirs if d not in ('.numba_cache', '__pycache__')]
    for f in sorted(files):
        p = os.path.join(root, f)
        rel = os.path.relpath(p, W)
        if rel == 'MANIFEST.json':
            continue
        h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        out['files'][rel] = {'sha256': h, 'bytes': os.path.getsize(p)}
json.dump(out, open(os.path.join(W, 'MANIFEST.json'), 'w'), indent=1, sort_keys=True)
print(len(out['files']), 'files')
