"""Cross-check own U comparator (Descartes) against the master verifier copy (Sturm) near U. Run: python cmp_crosscheck.py"""
import json, sys
from fractions import Fraction as Fr
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'inputs'))
import verify_rational_packing as mv
import own_check as oc
a, b = oc.U_bracket(bits=220)
tests = [Fr(4.67553009360455), Fr(4.675530093604551), a, b, a - Fr(1, 10**60), b + Fr(1, 10**60),
         Fr(11689, 2500), Fr(9351, 2000), Fr(4675530093613907, 10**15), Fr(46755300936045509, 10**16),
         Fr(46755300936045510, 10**16)]
rows = [{'x_float': float(t), 'own': oc.compare_U(t), 'master': mv.compare_reference(t)} for t in tests]
ok = all(r['own'] == r['master'] for r in rows)
print(json.dumps(rows, indent=1)); print('AGREE' if ok else 'DISAGREE')
with open(HERE / 'logs' / 'cmp_crosscheck.json', 'w', encoding='utf-8', newline='\n') as f:
    json.dump({'rows': rows, 'agree': ok, 'bracket_width': float(b - a)}, f, indent=1)
