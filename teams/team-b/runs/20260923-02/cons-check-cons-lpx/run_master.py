"""Run the master verifier CLI (inputs/verify_rational_packing.py, sha256 f81c4eab...904a, from ba22bc4)
on every candidate in the given list files, with and without --require-improvement.
Usage: python run_master.py OUT.jsonl @LIST [@LIST ...]"""
import hashlib, json, subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parent
V = H/'inputs'/'verify_rational_packing.py'
out = sys.argv[1]
cands = []
for a in sys.argv[2:]:
    cands += [l.strip() for l in Path(a[1:]).read_text(encoding='utf-8').splitlines() if l.strip()]
with open(out, 'w', encoding='utf-8', newline='\n') as fo:
    for c in cands:
        r0 = subprocess.run([sys.executable, str(V), c], capture_output=True)
        r1 = subprocess.run([sys.executable, str(V), c, '--require-improvement'], capture_output=True)
        d = json.loads(r0.stdout)
        rec = {'path': c.replace(chr(92), '/'), 'exit': r0.returncode, 'exit_reqimp': r1.returncode,
               'geometry': d.get('geometry'), 'L': d.get('L'), 'cmp': d.get('comparison_to_reference_U'),
               'min_wall': d.get('minimum_wall_margin'), 'input_sha256': d.get('input_sha256'),
               'min_pair_gap': (min((__import__('fractions').Fraction(w['gap']) for w in d['pair_witnesses']), default=None)
                                if d.get('pair_witnesses') else None)}
        if rec['min_pair_gap'] is not None:
            rec['min_pair_gap'] = str(rec['min_pair_gap'])
        fo.write(json.dumps(rec) + '\n'); fo.flush()
