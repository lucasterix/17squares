"""MANIFEST.json: SHA-256 of every certificate, witness, data product, code and log in the g10 directory"""
import os
import json
import hashlib
import time

B = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover/g10work'
entries = []
for root, dirs, files in os.walk(B):
    dirs[:] = [d for d in dirs if d not in ('__pycache__',)]
    for fn in sorted(files):
        if fn in ('MANIFEST.json',) or fn.endswith('.pyc'):
            continue
        p = os.path.join(root, fn)
        h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        entries.append({'path': os.path.relpath(p, B), 'sha256': h, 'bytes': os.path.getsize(p)})
json.dump({'generated': time.strftime('%Y-%m-%d %H:%M:%S'), 'n': len(entries), 'files': entries},
          open(B + '/MANIFEST.json', 'w'), indent=1)
print('manifest entries', len(entries))
