"""SHA-256 manifest of every file in the working directory (except MANIFEST.json itself)."""
import hashlib, json, os, time
ROOT = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout'
ent = []
for dp, dn, fn in os.walk(ROOT):
    dn[:] = sorted(d for d in dn if d not in ('__pycache__',))
    for f in sorted(fn):
        p = os.path.join(dp, f)
        rel = os.path.relpath(p, ROOT)
        if rel == 'MANIFEST.json':
            continue
        h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        ent.append(dict(path=rel, sha256=h, bytes=os.path.getsize(p)))
json.dump(dict(label='p2-s4-burns-scout', generated=time.strftime('%Y-%m-%d %H:%M:%S'), n=len(ent), files=ent),
          open(os.path.join(ROOT, 'MANIFEST.json'), 'w'), indent=1)
print(len(ent), 'entries')
