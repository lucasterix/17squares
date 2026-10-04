"""Re-run the master exact verifier (inputs/verify_rational_packing.py, ba22bc4 copy) on every exact export of
this worker and on the negative control; record geometry, comparison with U and the --require-improvement exit.
usage: python verify_all.py        -> pool/exact_all_check.json
Expected: control geometry PASS / require-improvement exit 1; every export PASS, comparison 'greater',
require-improvement exit 1 (no improvement over U was found)."""
import hashlib
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
REL = 'teams/team-b/runs/20260923-01/cons-assembly/'
VER = HERE / 'inputs/verify_rational_packing.py'


def check(p):
    a = subprocess.run([sys.executable, str(VER), str(p)], capture_output=True, text=True)
    b = subprocess.run([sys.executable, str(VER), str(p), '--require-improvement'], capture_output=True, text=True)
    v = json.loads(a.stdout)
    L = json.loads(p.read_text(encoding='utf-8'))['L']
    return {'path': REL + p.relative_to(HERE).as_posix(), 'sha256_lf_bytes': hashlib.sha256(p.read_bytes()).hexdigest(), 'L': L,
            'L_float': float(Fraction(L)), 'geometry': v.get('geometry'), 'exit_geometry': a.returncode,
            'comparison_to_reference_U': v.get('comparison_to_reference_U'), 'exit_require_improvement': b.returncode}


def main():
    files = [HERE / 'inputs/control_packing_at_V.json'] + sorted(HERE.glob('exact/*.exact.json')) + sorted(HERE.glob('exact/final/*.exact.json')) \
        + sorted(HERE.glob('FROZEN/**/*.exact.json'))
    rows = []
    for f in files:
        r = check(f)
        rows.append(r)
        print(r['path'].replace(REL, ''), r['L_float'], r['geometry'], r['comparison_to_reference_U'], r['exit_geometry'], r['exit_require_improvement'])
    ok = all(r['geometry'] == 'PASS' and r['exit_require_improvement'] == 1 for r in rows)
    out = {'verifier': REL + 'inputs/verify_rational_packing.py (copy of ba22bc4:research/master/open-search-20260923/verify_rational_packing.py)',
           'n_files': len(rows), 'all_pass_geometry_and_none_improves_on_U': ok, 'rows': rows}
    (HERE / 'pool/exact_all_check.json').write_text(json.dumps(out, indent=1) + '\n', encoding='utf-8', newline='\n')
    print('all PASS and none below U:', ok)


if __name__ == '__main__':
    main()
