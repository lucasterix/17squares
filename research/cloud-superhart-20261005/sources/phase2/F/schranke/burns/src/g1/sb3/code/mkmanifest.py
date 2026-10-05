"""MANIFEST.json: SHA-256 of code, data, deliverables, key run files; one combined hash per certificate directory
(sha256 over the sorted lines '<relpath> <sha256>')."""
import os, json, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


out = dict(files={}, cert_dirs={})
for sub in ('code', 'data', 'deliver'):
    for dp, dn, fn in os.walk(os.path.join(ROOT, sub)):
        dn[:] = [d for d in dn if d != '__pycache__']
        for f in sorted(fn):
            p = os.path.join(dp, f)
            out['files'][os.path.relpath(p, ROOT)] = sha(p)
for f in sorted(os.listdir(os.path.join(ROOT, 'runs'))):
    p = os.path.join(ROOT, 'runs', f)
    if os.path.isfile(p) and (f.endswith('.json') or f.endswith('.jsonl') or f.endswith('.txt')):
        out['files']['runs/' + f] = sha(p)
for f in ('STATE.md', 'RESULT.md'):
    p = os.path.join(ROOT, f)
    if os.path.exists(p):
        out['files'][f] = sha(p)
cd = os.path.join(ROOT, 'certs')
for d in sorted(os.listdir(cd)):
    full = os.path.join(cd, d)
    if not os.path.isdir(full):
        continue
    lines = []
    for dp, dn, fn in os.walk(full):
        dn[:] = [x for x in dn if x not in ('check_out', 'tmp')]
        for f in sorted(fn):
            p = os.path.join(dp, f)
            lines.append('%s %s' % (os.path.relpath(p, ROOT), sha(p)))
    lines.sort()
    out['cert_dirs'][d] = dict(n=len(lines), combined_sha256=hashlib.sha256('\n'.join(lines).encode()).hexdigest())
json.dump(out, open(os.path.join(ROOT, 'MANIFEST.json'), 'w'), indent=1, sort_keys=True)
print(len(out['files']), 'files;', {k: v['n'] for k, v in out['cert_dirs'].items()})
