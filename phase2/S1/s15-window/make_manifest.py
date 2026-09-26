import os, json, hashlib, time
root = os.path.dirname(os.path.abspath(__file__))
out = {}
for d in ('runs', 'exact', 'float', 'b3copy', 'tex', 'logs'):
    for dp, dn, fn in os.walk(os.path.join(root, d)):
        dn[:] = [x for x in dn if x != '__pycache__']
        for f in sorted(fn):
            if f.endswith(('.aux', '.pyc')): continue
            p = os.path.join(dp, f); rel = os.path.relpath(p, root)
            out[rel] = dict(sha256=hashlib.sha256(open(p, 'rb').read()).hexdigest(), bytes=os.path.getsize(p))
for f in ('STATE.md', 'RESULT.md', 'make_manifest.py'):
    p = os.path.join(root, f)
    if os.path.exists(p) and f != 'STATE.md':
        out[f] = dict(sha256=hashlib.sha256(open(p, 'rb').read()).hexdigest(), bytes=os.path.getsize(p))
json.dump(dict(label='p2-s15-window', generated=time.strftime('%Y-%m-%d %H:%M:%S'),
               key={'runs/treeWIN.json': 'window certificate theta in [0.45,0.65] (CLOSED)'}, files=out),
          open(os.path.join(root, 'MANIFEST.json'), 'w'), indent=1, sort_keys=True)
print(len(out), 'files')
