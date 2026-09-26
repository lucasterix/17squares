"""phase-2 copy of C/code/manifest.py: writes C/MANIFEST.json only (the original also rewrites C/BUDGET.md with a stale 50 CPU-h header)."""
import hashlib, json, os, glob, time
C = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C'
out = {}
for root, dirs, files in os.walk(C):
    if '__pycache__' in root:
        continue
    for fn in sorted(files):
        p = os.path.join(root, fn)
        rel = os.path.relpath(p, C)
        if rel.startswith('logs/') or '.tmp' in fn or fn.endswith('.lock') or rel == 'MANIFEST.json' or fn.endswith('.pid'):
            continue
        h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        out[rel] = dict(sha256=h, bytes=os.path.getsize(p))
json.dump(dict(generated=time.strftime('%Y-%m-%d %H:%M:%S'), files=out), open(os.path.join(C, 'MANIFEST.json'), 'w'), indent=1)
rows = []
for f in sorted(glob.glob(os.path.join(C, 'budget', '*.json'))):
    d = json.load(open(f))
    rows.append((os.path.basename(f)[:-5], d.get('cpu_s', 0.0), d.get('chains', 0), d.get('state', '')))
tot = sum(r[1] for r in rows)
print('manifest entries', len(out))
