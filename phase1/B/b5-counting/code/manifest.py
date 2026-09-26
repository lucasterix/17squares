import hashlib, json, os, time
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = {}
for dp, dn, fns in os.walk(root):
    if '__pycache__' in dp:
        continue
    for f in sorted(fns):
        if f == 'MANIFEST.json' or f.startswith('_drop_'):
            continue
        p = os.path.join(dp, f)
        out[os.path.relpath(p, root)] = hashlib.sha256(open(p, 'rb').read()).hexdigest()
json.dump({'generated': time.strftime('%Y-%m-%d %H:%M:%S'), 'sha256': out}, open(os.path.join(root, 'MANIFEST.json'), 'w'), indent=1)
print(len(out), 'files hashed')
