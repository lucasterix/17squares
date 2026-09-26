# make_manifest.py -- SHA-256 of every file in this strand directory (except the manifest itself)
import os, json, hashlib, time
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = {}
for root, dirs, files in os.walk(HERE):
    dirs[:] = [d for d in dirs if d not in ('__pycache__',)]
    for f in sorted(files):
        p = os.path.join(root, f)
        rel = os.path.relpath(p, HERE)
        if rel == 'MANIFEST.json' or f.endswith('.pyc'):
            continue
        h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        out[rel] = dict(sha256=h, bytes=os.path.getsize(p))
json.dump(dict(created=time.strftime('%Y-%m-%d %H:%M:%S'), files=out), open(os.path.join(HERE, 'MANIFEST.json'), 'w'), indent=1)
print('manifest entries', len(out))
