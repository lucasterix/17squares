#!/usr/bin/env python3
"""Write MANIFEST.json: SHA-256 and size of every file in this directory (except MANIFEST.json itself), plus the
external inputs this work depends on (hashes as re-computed now)."""
import hashlib, json, os, time
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for ch in iter(lambda: f.read(1 << 20), b''):
            h.update(ch)
    return h.hexdigest()
files = {}
for dp, dn, fn in os.walk(ROOT):
    dn[:] = sorted(d for d in dn if d != '__pycache__')
    for f in sorted(fn):
        p = os.path.join(dp, f)
        rel = os.path.relpath(p, ROOT)
        if rel == 'MANIFEST.json' or f == '.DS_Store':
            continue
        files[rel] = {'sha256': sha(p), 'bytes': os.path.getsize(p)}
WS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
ext = [WS + '/phase1/A/LOCAL_E1_ASSEMBLED.md', WS + '/phase1/A/a4-lemmas/local_e1.tex',
       WS + '/phase1/A/a2-radius/a2_radius_Bp.tex', WS + '/phase1/A/a4b-slot-exact/slot_exact.tex',
       WS + '/phase1/A/a1b-chartBprime/CHART_Bprime.md', WS + '/phase1/A/a1b-chartBprime/a1b_zero_cones_Bprime.tex',
       WS + '/phase1/shared/e1_exact.json',
       '/Users/lucas/Documents/ChatGPT/maths/17squares/archive/packing17_proof_7pc6f5x7/reviews/coord_snapshot_20260922_r2/SOLUTION_20260922_2045.tex']
external = {p: {'sha256': sha(p), 'bytes': os.path.getsize(p)} for p in ext}
m = {'label': 'p2-s3-tex', 'dir': ROOT, 'created': time.strftime('%Y-%m-%d %H:%M:%S %Z'),
     'files': files, 'external_inputs': external,
     'note': 'the 187 cited phase-1 files with their MANIFEST hashes are listed in hashcheck.json'}
json.dump(m, open(os.path.join(ROOT, 'MANIFEST.json'), 'w'), indent=1)
print(len(files), 'files;', len(external), 'external inputs')
