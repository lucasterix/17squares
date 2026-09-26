"""Write MANIFEST.json: SHA-256 and size of every file under code/, runs/, tex/ (incl. build) and STATE.md."""
import hashlib, json, os, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = {}
for sub in ('code', 'runs', 'tex'):
    for dp, dn, fn in os.walk(os.path.join(ROOT, sub)):
        if '__pycache__' in dp:
            continue
        for f in sorted(fn):
            p = os.path.join(dp, f)
            h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
            out[os.path.relpath(p, ROOT)] = dict(sha256=h, bytes=os.path.getsize(p))
for f in ('STATE.md',):
    p = os.path.join(ROOT, f)
    out[f] = dict(sha256=hashlib.sha256(open(p, 'rb').read()).hexdigest(), bytes=os.path.getsize(p))
json.dump(dict(label='b4-forcing', created=time.strftime('%Y-%m-%d %H:%M:%S'), n_files=len(out), files=out),
          open(os.path.join(ROOT, 'MANIFEST.json'), 'w'), indent=1, sort_keys=True)
print('files', len(out))
