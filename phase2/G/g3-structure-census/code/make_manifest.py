import hashlib, json, os, sys
root = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g3-structure-census'
out = {}
for d in ('code', 'runs', 'data', 'certs', 'tex'):
    p = os.path.join(root, d)
    if not os.path.isdir(p):
        continue
    for fn in sorted(os.listdir(p)):
        f = os.path.join(p, fn)
        if os.path.isfile(f) and not fn.endswith('.pyc') and fn != '__pycache__':
            h = hashlib.sha256(open(f, 'rb').read()).hexdigest()
            out[os.path.join(d, fn)] = dict(sha256=h, bytes=os.path.getsize(f))
for fn in ('STATE.md', 'RESULT.md'):
    f = os.path.join(root, fn)
    if os.path.isfile(f):
        out[fn] = dict(sha256=hashlib.sha256(open(f, 'rb').read()).hexdigest(), bytes=os.path.getsize(f))
json.dump(out, open(os.path.join(root, 'MANIFEST.json'), 'w'), indent=1, sort_keys=True)
print(len(out), 'files hashed')
