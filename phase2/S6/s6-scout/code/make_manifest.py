"""SHA-256 manifest of every file in the S6 scout directory (except MANIFEST.json itself and caches)."""
import hashlib, json, os, time
D = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S6/s6-scout'
out = {}
for root, dirs, files in os.walk(D):
    dirs[:] = [d for d in dirs if d not in ('__pycache__',)]
    for f in sorted(files):
        p = os.path.join(root, f)
        rel = os.path.relpath(p, D)
        if rel == 'MANIFEST.json' or f.endswith('.pyc') or f.endswith('.nbi') or f.endswith('.nbc'):
            continue
        h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        out[rel] = dict(sha256=h, bytes=os.path.getsize(p))
json.dump(dict(label='p2-s6-scout', generated=time.strftime('%Y-%m-%d %H:%M:%S'), files=out),
          open(os.path.join(D, 'MANIFEST.json'), 'w'), indent=1, sort_keys=True)
print(len(out), 'files hashed')
