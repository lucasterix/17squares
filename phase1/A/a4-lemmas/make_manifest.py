"""a4-lemmas: MANIFEST.json with SHA-256 of every file in this directory (except build/, __pycache__, MANIFEST.json)."""
import hashlib, json, os, time
root = os.path.dirname(os.path.abspath(__file__)); out = {}
for dp, dn, fn in os.walk(root):
    dn[:] = [d for d in dn if d not in ('__pycache__',)]
    for f in sorted(fn):
        p = os.path.join(dp, f); rel = os.path.relpath(p, root)
        if rel in ('MANIFEST.json',) or rel.endswith('.aux'): continue
        h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        out[rel] = dict(sha256=h, bytes=os.path.getsize(p))
json.dump(dict(generated=time.strftime('%Y-%m-%d %H:%M:%S %Z'), dir=root, files=out), open(os.path.join(root, 'MANIFEST.json'), 'w'), indent=1, sort_keys=True)
print(len(out), "files hashed")
