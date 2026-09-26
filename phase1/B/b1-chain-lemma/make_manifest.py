"""make_manifest.py -- SHA-256 of every file in this directory (except MANIFEST.json itself)."""
import hashlib, json, os, time
HERE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma'
out = {'generated': time.strftime('%Y-%m-%d %H:%M:%S %Z'), 'files': {}}
for root, dirs, files in os.walk(HERE):
    dirs[:] = [d for d in dirs if d != '__pycache__']
    for f in sorted(files):
        p = os.path.join(root, f); rel = os.path.relpath(p, HERE)
        if rel == 'MANIFEST.json': continue
        h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        out['files'][rel] = {'sha256': h, 'bytes': os.path.getsize(p)}
json.dump(out, open(os.path.join(HERE, 'MANIFEST.json'), 'w'), indent=1, sort_keys=True)
print(len(out['files']), 'files hashed')
