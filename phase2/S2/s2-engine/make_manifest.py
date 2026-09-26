"""MANIFEST.json: SHA-256 of every code file, certificate-like data product, tree, result, log and note."""
import os, json, hashlib, time
HERE = os.path.dirname(os.path.abspath(__file__))
SKIP_DIRS = {'__pycache__'}
entries = {}
for root, dirs, files in os.walk(HERE):
    dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
    for f in sorted(files):
        if f in ('MANIFEST.json',) or f.endswith('.pyc') or f.endswith('.nbi') or f.endswith('.nbc'):
            continue
        p = os.path.join(root, f)
        rel = os.path.relpath(p, HERE)
        h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        entries[rel] = dict(sha256=h, bytes=os.path.getsize(p))
man = dict(label='p2-s2-engine', dir=HERE, generated=time.strftime('%Y-%m-%d %H:%M:%S %Z'),
           python='/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python',
           status='FLOAT pilot (engine + estimator validation); no certificate', files=entries)
json.dump(man, open(os.path.join(HERE, 'MANIFEST.json'), 'w'), indent=1, sort_keys=False)
print(len(entries), 'files hashed')
