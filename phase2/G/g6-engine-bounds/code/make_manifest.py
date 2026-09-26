import os, json, hashlib, time
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = dict(label='g6-engine-bounds', dir=G, generated=time.strftime('%Y-%m-%d %H:%M:%S'), files={})
for root, dirs, files in os.walk(G):
    dirs[:] = [d for d in dirs if d not in ('__pycache__',)]
    for f in sorted(files):
        if f == 'MANIFEST.json' or f.endswith('.nbi') or f.endswith('.nbc') or f.endswith('.pyc'):
            continue
        p = os.path.join(root, f)
        rel = os.path.relpath(p, G)
        out['files'][rel] = dict(sha256=hashlib.sha256(open(p, 'rb').read()).hexdigest(), bytes=os.path.getsize(p))
json.dump(out, open(os.path.join(G, 'MANIFEST.json'), 'w'), indent=1, sort_keys=True)
print('files', len(out['files']))
