"""SHA-256 of every certificate, witness, data product, run file, code file and tex file -> MANIFEST.json."""
import os, json, hashlib, time
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le7-transit'
out = {'label': 'le7-transit', 'generated': time.strftime('%Y-%m-%d %H:%M:%S'), 'files': {}}
for root, dirs, files in os.walk(ME):
    dirs[:] = [d for d in dirs if d != '__pycache__']
    for f in sorted(files):
        p = os.path.join(root, f)
        rel = os.path.relpath(p, ME)
        if rel == 'MANIFEST.json' or f.endswith('.pyc'):
            continue
        h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        out['files'][rel] = {'sha256': h, 'bytes': os.path.getsize(p)}
out['sections'] = {
    'certificates (VERIFIZIERT-EXAKT, g10 chain format)': sorted(k for k in out['files'] if k.startswith('certs/bg1/') or k.startswith('certs/tree/')),
    'negative-control certificates (must be rejected)': sorted(k for k in out['files'] if k.startswith('certs/negctl/')),
    'checker': sorted(k for k in out['files'] if k.startswith('code/g10check/')) + ['code/check_bg1.py', 'code/check_tree.py'],
    'primary engine (unchanged copy of g10 src)': sorted(k for k in out['files'] if k.startswith('code/g10src/')),
    'data': sorted(k for k in out['files'] if k.startswith('data/')),
    'runs': sorted(k for k in out['files'] if k.startswith('runs/')),
}
out['provenance'] = {'g10 src copied from': '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g10-local-tables/src (27 Sep 16:09)',
                     'g10 checker copied from': '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g10-local-tables/check2 (27 Sep 16:21)',
                     'C core copied from': '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/code/core.py'}
json.dump(out, open(ME + '/MANIFEST.json', 'w'), indent=1)
print('files', len(out['files']))
