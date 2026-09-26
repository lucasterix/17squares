"""write C/MANIFEST.json: sha256 of every code/data file in C (excluding logs/tmp), and C/BUDGET.md from budget/*.json."""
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
L = ['# BUDGET c1-blind-search', '', 'HARD TOTAL BUDGET: 50 CPU-hours including calibration and interactive tests.',
     'Mechanism: every worker adds its process CPU time (time.process_time) to C/budget/<worker>.json after every chain;',
     'before starting a chain each worker sums all C/budget/*.json and stops itself when the sum >= 50 h (also on C/STOP).',
     '', 'snapshot %s: total %.3f CPU-h used' % (time.strftime('%Y-%m-%d %H:%M:%S'), tot / 3600), '',
     '| account | CPU h | chains | state |', '|---|---|---|---|']
for r in rows:
    L.append('| %s | %.3f | %s | %s |' % (r[0], r[1] / 3600, r[2], r[3]))
open(os.path.join(C, 'BUDGET.md'), 'w').write('\n'.join(L) + '\n')
print('manifest files', len(out), 'total cpu h %.3f' % (tot / 3600))
