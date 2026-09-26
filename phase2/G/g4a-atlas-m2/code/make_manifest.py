"""SHA-256 manifest of every file in this strand's directory (except MANIFEST.json itself)."""
import os, json, hashlib, time
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2'
out = {}
for root, dirs, files in os.walk(ME):
    dirs[:] = [d for d in dirs if d != '__pycache__']
    for fn in sorted(files):
        p = os.path.join(root, fn)
        rel = os.path.relpath(p, ME)
        if rel == 'MANIFEST.json':
            continue
        h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        out[rel] = dict(sha256=h, bytes=os.path.getsize(p))
json.dump(dict(label='g4a-atlas-m2', created=time.strftime('%Y-%m-%d %H:%M:%S'), files=out), open(os.path.join(ME, 'MANIFEST.json'), 'w'), indent=1, sort_keys=True)
print('manifest entries:', len(out))
