"""SHA-256 manifest of every file in the strand directory (except MANIFEST.json itself and __pycache__)."""
import hashlib, json, os, time
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell'
out = {}
for root, dirs, files in os.walk(DIR):
    dirs[:] = [d for d in dirs if d != '__pycache__']
    for f in sorted(files):
        p = os.path.join(root, f)
        rel = os.path.relpath(p, DIR)
        if rel == 'MANIFEST.json':
            continue
        h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        out[rel] = dict(sha256=h, bytes=os.path.getsize(p))
json.dump(dict(created=time.strftime('%Y-%m-%d %H:%M:%S'), files=out), open(DIR + '/MANIFEST.json', 'w'), indent=1, sort_keys=True)
print(len(out), 'files hashed')
