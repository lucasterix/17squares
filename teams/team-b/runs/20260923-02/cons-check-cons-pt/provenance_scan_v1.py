"""cons-check-cons-pt: provenance scan of the cons-pt object (read-only).

usage (from the run directory 20260923-02): python cons-check-cons-pt/provenance_scan_v1.py cons-pt
Checks: runner/core hashes recorded in every retained record and every final.json against the current
file bytes; seeds, RNG states, sweep budgets, termination reasons, wall seconds per process.
"""
import collections
import glob
import hashlib
import json
import os
import sys

root = sys.argv[1]
cur = {os.path.basename(f): hashlib.sha256(open(f, 'rb').read()).hexdigest() for f in glob.glob(os.path.join(root, '*.js'))}
c = collections.Counter()
for f in sorted(glob.glob(os.path.join(root, 'NEAR_U', '*.jsonl')) + glob.glob(os.path.join(root, 'FROZEN', '*.jsonl'))):
    base = os.path.basename(f)
    for line in open(f, encoding='utf-8'):
        r = json.loads(line)
        p = r.get('provenance') or {}
        files = p.get('files')
        if files:
            ok = all(cur.get(k) == v for k, v in files.items())
            c[(base, p.get('algo'), 'hash_ok' if ok else 'HASH_MISMATCH')] += 1
        else:
            c[(base, p.get('algo'), 'no_file_hashes_in_provenance', json.dumps(p, sort_keys=True)[:100])] += 1
for k, v in sorted(c.items()):
    print(k, v)
print('---- final.json')
for f in sorted(glob.glob(os.path.join(root, 'campaigns', '*', 'p*', 'final.json'))):
    d = json.load(open(f, encoding='utf-8'))
    prov = d.get('provenance', {})
    files = prov.get('files', {})
    ok = all(cur.get(k) == v for k, v in files.items())
    extra = {k: d[k] for k in d if 'recover' in k.lower() or 'label' in k.lower() or 'note' in k.lower()}
    print(os.path.relpath(f, root).replace(os.sep, '/'), d.get('algo'), 'hash_ok' if ok and files else ('NO_FILES' if not files else 'MISMATCH'),
          'sweeps', d.get('sweeps_done'), d.get('termination_reason'), 'seed', prov.get('seed'),
          'rng', d.get('rng_state_final'), 'wall', d.get('wall_seconds_this_run'),
          'polishes', (d.get('counters') or {}).get('polishes'), 'quenches', (d.get('stats') or {}).get('quenches'),
          'evals', (d.get('stats') or {}).get('evals'), json.dumps(extra)[:200])
