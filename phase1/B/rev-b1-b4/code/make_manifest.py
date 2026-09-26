import hashlib, json, os, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = {}
for d in ('code', 'vendor', 'runs', '.'):
    p = os.path.join(ROOT, d)
    for f in sorted(os.listdir(p)):
        fp = os.path.join(p, f)
        if os.path.isfile(fp) and not f.endswith('.pyc') and f != 'MANIFEST.json':
            out[os.path.relpath(fp, ROOT)] = hashlib.sha256(open(fp, 'rb').read()).hexdigest()
json.dump(dict(created=time.strftime('%Y-%m-%d %H:%M:%S'), sha256=out), open(os.path.join(ROOT, 'MANIFEST.json'), 'w'), indent=1)
print(len(out), 'files hashed')
