"""Collect certificates of a step into the repository and write a coverage table.

Usage: python3 collect_step.py DEST fmin fmax 'exclude_json' files...
files: tied *_verify.json (with their *_cert.json, *_js_out.json siblings) and untied
*_ucert_pool.json (with *_ucert.json, js_pool_*_out.json siblings).  Copies them to DEST and
writes DEST/COVERAGE.md (one line per pattern: certificate, D4 image, exact surplus)."""
import sys, os, json, shutil, itertools
from fractions import Fraction as F

dest, fmin, fmax = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
excl = json.loads(sys.argv[4]) if sys.argv[4] else []
files = sys.argv[5:]
os.makedirs(dest, exist_ok=True)
copied = []
for fn in files:
    base = fn.replace('_verify.json', '').replace('_ucert_pool.json', '')
    cands = [fn, base + '_cert.json', base + '_js_out.json', base + '.json', base + '_ucert.json', base + '_uverify.json',
             'js_pool_%s_out.json' % base, 'js_%s_out.json' % base]
    for c in cands:
        if os.path.exists(c) and c not in copied:
            shutil.copy(c, dest); copied.append(c)
# coverage table (reuses the independent coordinates-based check)
import subprocess
r = subprocess.run([sys.executable, 'verify_coverage.py', str(fmin), str(fmax), sys.argv[4]] + files, capture_output=True, text=True)
from frame_patterns import patterns, d4_images, WALLS
pools = []
for fn in files:
    d = json.load(open(fn))
    if 'gamma' in d:
        pools.append((fn, d))
lines = ['# Abdeckung f = %d … %d' % (fmin, fmax), '', 'Unabhängige Prüfung (`verify_coverage.py`): ' + r.stdout.strip().splitlines()[0], '',
         '| f | Ecken | Seiten (B,R,T,L) | Zertifikat | Überschuss (exakt, Einheiten) |', '|---:|---|---|---|---:|']
for f in range(fmin, fmax + 1):
    for p in patterns(f):
        if [list(p[0]), list(p[1])] in excl:
            continue
        got = None
        for fn, d in pools:
            for rr in d['coverage']:
                if tuple(rr['pattern'][0]) == tuple(p[0]) and tuple(rr['pattern'][1]) == tuple(p[1]) and rr['excluded']:
                    got = (fn.replace('_ucert_pool.json', ''), rr['surplus']); break
            if got:
                break
        lines.append('| %d | %s | %s | %s | %s |' % (f, ','.join(p[0]) or '–', ','.join(map(str, p[1])),
                     got[0] if got else '(gebundenes Aggregat)', got[1] if got else '–'))
open(os.path.join(dest, 'COVERAGE.md'), 'w').write('\n'.join(lines) + '\n')
print(r.stdout)
print('copied', len(copied))
