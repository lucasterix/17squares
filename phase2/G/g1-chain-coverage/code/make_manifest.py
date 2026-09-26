"""SHA-256 manifest of code, data products, runs, tex."""
import hashlib, json, os, glob, time
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage'
out = {}
for sub in ('code', 'data', 'runs', 'tex', 'logs'):
    for p in sorted(glob.glob(os.path.join(DIR, sub, '*'))):
        if os.path.isfile(p) and not p.endswith('.pyc'):
            out[os.path.relpath(p, DIR)] = dict(sha256=hashlib.sha256(open(p, 'rb').read()).hexdigest(), bytes=os.path.getsize(p))
for p in ('STATE.md', 'RESULT.md'):
    q = os.path.join(DIR, p)
    if os.path.isfile(q):
        out[p] = dict(sha256=hashlib.sha256(open(q, 'rb').read()).hexdigest(), bytes=os.path.getsize(q))
json.dump(dict(created=time.strftime('%Y-%m-%d %H:%M:%S'), files=out), open(os.path.join(DIR, 'MANIFEST.json'), 'w'), indent=1)
print(len(out), 'files hashed')
