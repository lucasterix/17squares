"""Write ../MANIFEST.json with SHA-256 of every file in src/, out/, tex/, data/, logs/ and RESULT.md/STATE.md."""
import hashlib, json, os, time
root = os.path.abspath('..')
files = {}
for sub in ('src', 'out', 'tex', 'data', 'logs'):
    for dp, dn, fn in os.walk(os.path.join(root, sub)):
        if '__pycache__' in dp:
            continue
        for f in sorted(fn):
            p = os.path.join(dp, f)
            h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
            files[os.path.relpath(p, root)] = dict(sha256=h, bytes=os.path.getsize(p))
for f in ('RESULT.md', 'STATE.md'):
    p = os.path.join(root, f)
    if os.path.exists(p):
        files[f] = dict(sha256=hashlib.sha256(open(p, 'rb').read()).hexdigest(), bytes=os.path.getsize(p))
json.dump(dict(label='g5-kkt-enum', written=time.strftime('%Y-%m-%d %H:%M:%S'), files=files),
          open(os.path.join(root, 'MANIFEST.json'), 'w'), indent=1)
print(len(files), 'files hashed')
