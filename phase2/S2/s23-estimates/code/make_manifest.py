"""SHA-256 of every file of p2-s23-estimates (except caches) -> MANIFEST.json."""
import os, json, hashlib, time
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = {'label': 'p2-s23-estimates', 'dir': BASE, 'generated': time.strftime('%Y-%m-%d %H:%M:%S %Z'), 'files': {}}
for root, dirs, files in os.walk(BASE):
    dirs[:] = [d for d in dirs if d not in ('.numba_cache', '__pycache__')]
    for f in sorted(files):
        p = os.path.join(root, f)
        rel = os.path.relpath(p, BASE)
        if rel == 'MANIFEST.json':
            continue
        h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        out['files'][rel] = {'sha256': h, 'bytes': os.path.getsize(p)}
json.dump(out, open(os.path.join(BASE, 'MANIFEST.json'), 'w'), indent=1, sort_keys=True)
print(len(out['files']), 'files hashed')
