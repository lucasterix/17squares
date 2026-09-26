"""make_manifest.py -- SHA-256 of every file under code/, runs/, logs/ and the top-level md files of rv-chain-forcing."""
import hashlib, json, os, sys, time
root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
entries = {}
for sub in ('code', 'runs', 'logs', ''):
    dd = os.path.join(root, sub)
    for fn in sorted(os.listdir(dd)):
        p = os.path.join(dd, fn)
        if os.path.isfile(p) and not fn.endswith('.pyc') and fn != 'MANIFEST.json':
            h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
            entries[os.path.relpath(p, root)] = dict(sha256=h, bytes=os.path.getsize(p))
json.dump(dict(label='rv-chain-forcing', created=time.strftime('%Y-%m-%d %H:%M:%S'), files=entries), open(os.path.join(root, 'MANIFEST.json'), 'w'), indent=1)
print('manifest:', len(entries), 'files')
