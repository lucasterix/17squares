# make_manifest.py -- g8: SHA-256 of every deliverable file.
import os, hashlib, json, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = {}
for sub in ['src', 'cpp', 'out', 'tex', 's8copy', 's2copy', 'logs', '.']:
    base = os.path.join(HERE, sub)
    if not os.path.isdir(base):
        continue
    for root, dirs, files in os.walk(base):
        dirs[:] = [d for d in dirs if d != '__pycache__']
        if sub == '.' and root != HERE:
            continue
        for f in sorted(files):
            p = os.path.join(root, f)
            rel = os.path.relpath(p, HERE)
            if rel == 'MANIFEST.json' or rel in out:
                continue
            h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
            out[rel] = dict(sha256=h, bytes=os.path.getsize(p))
json.dump(dict(label='g8-occupancy-tiling', files=out), open(os.path.join(HERE, 'MANIFEST.json'), 'w'), indent=1, sort_keys=True)
print(len(out), 'files')
