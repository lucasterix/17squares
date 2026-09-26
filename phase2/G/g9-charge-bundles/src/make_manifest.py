# make_manifest.py -- g9: SHA-256 of every deliverable file (bundles, tables, data, src, results).
import os, sys, json, hashlib, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = {}
for sub in ['bundles', 'tables', 'data', 'src', 'out', 'tex', 'api']:
    d = os.path.join(ROOT, sub)
    if not os.path.isdir(d):
        continue
    for dp, dn, fn in os.walk(d):
        if '__pycache__' in dp:
            continue
        for f in sorted(fn):
            p = os.path.join(dp, f)
            out[os.path.relpath(p, ROOT)] = dict(sha256=hashlib.sha256(open(p, 'rb').read()).hexdigest(), bytes=os.path.getsize(p))
for f in ['RESULT.md', 'STATE.md', 'API.md']:
    p = os.path.join(ROOT, f)
    if os.path.exists(p):
        out[f] = dict(sha256=hashlib.sha256(open(p, 'rb').read()).hexdigest(), bytes=os.path.getsize(p))
json.dump(dict(created=time.strftime('%Y-%m-%d %H:%M:%S'), files=out), open(os.path.join(ROOT, 'MANIFEST.json'), 'w'), indent=1)
print(len(out), 'files')
