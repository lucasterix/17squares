"""Exact rational reconstruction of a float candidate + master verifier run.

python tools/exact_export.py POOL.json ID OUT_PREFIX [--D 1000000000000]

Steps (all exact after step 1): (1) rationalise centred centres (limit_denominator
D) and the half-angle tangent t of the folded orientation, c=(1-t^2)/(1+t^2),
s=2t/(1+t^2) (exact unit norm); (2) compute the exact minimum pair separation
gap over the 4 edge normals of every pair; while it is below the target margin
1e-14, scale all centres about the container centre by s=1+2*(margin-gap) (for
fixed orientations this never decreases any gap); (3) take the exact bounding box
of all 68 vertices, add a wall margin 1e-14, round L UP to a multiple of 1e-16
and centre the configuration in [0,L]^2; (4) run the master verifier with and
without --require-improvement. Numerical original and exact reconstruction are
kept in separate files.
"""
import json
import subprocess
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import geom  # noqa: E402

ROOT = HERE.parent


def main():
    pool_path, cid, prefix = sys.argv[1], sys.argv[2], sys.argv[3]
    D = int(sys.argv[sys.argv.index('--D') + 1]) if '--D' in sys.argv else 10**12
    pool = json.loads(Path(pool_path).read_text())
    entry = next(e for e in pool['entries'] if e['id'] == cid)
    L, sq = geom.load(entry['config'])
    qs = [geom.rat_square(x - L / 2, y - L / 2, t, D) for x, y, t in sq]
    margin = F(1, 10**14)
    scale_total = F(1)
    for _ in range(20):
        gap, arg, P = geom.exact_min_gap(qs)
        if gap >= margin:
            break
        s = 1 + 2 * (margin - gap)
        scale_total *= s
        qs = [(x * s, y * s, c, sn) for x, y, c, sn in qs]
    else:
        raise SystemExit('could not separate')
    xs = [v[0] for poly in P for v in poly]
    ys = [v[1] for poly in P for v in poly]
    xmin, xmax, ymin, ymax = min(xs), max(xs), min(ys), max(ys)
    need = max(xmax - xmin, ymax - ymin) + 2 * margin
    den = 10**16
    Lr = F(-((-need.numerator * den) // need.denominator), den)  # ceil to 1e-16 grid
    dx = Lr / 2 - (xmin + xmax) / 2
    dy = Lr / 2 - (ymin + ymax) / 2
    cand = {'L': str(Lr), 'squares': [{'x': str(x + dx), 'y': str(y + dy), 'cos': str(c), 'sin': str(sn)} for x, y, c, sn in qs]}
    out_json = Path(prefix + '_rational.json')
    out_json.write_text(json.dumps(cand, indent=1) + '\n', encoding='utf-8', newline='\n')
    ver = ROOT / 'inputs' / 'verify_rational_packing.py'
    r1 = subprocess.run([sys.executable, str(ver), str(out_json)], capture_output=True, text=True)
    r2 = subprocess.run([sys.executable, str(ver), str(out_json), '--require-improvement'], capture_output=True, text=True)
    Path(prefix + '_verify.json').write_text(r1.stdout, encoding='utf-8', newline='\n')
    Path(prefix + '_verify_require_improvement.json').write_text(r2.stdout, encoding='utf-8', newline='\n')
    v = json.loads(r1.stdout)
    meta = {'pool': pool_path, 'id': cid, 'float_L': entry['L'], 'rational_L': str(Lr), 'rational_L_decimal': f'{float(Lr):.17g}',
            'inflation_over_float_L': f'{float(Lr) - L:.3e}', 'centre_scale_applied': f'{float(scale_total - 1):.3e}',
            'limit_denominator': D, 'target_margin': '1/10^14', 'min_exact_pair_gap_before_wall_step': str(gap),
            'verifier_exit': r1.returncode, 'verifier_exit_require_improvement': r2.returncode,
            'geometry': v.get('geometry'), 'comparison_to_reference_U': v.get('comparison_to_reference_U'),
            'minimum_wall_margin': v.get('minimum_wall_margin'), 'input_sha256': v.get('input_sha256')}
    Path(prefix + '_meta.json').write_text(json.dumps(meta, indent=1) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps(meta, indent=1))


if __name__ == '__main__':
    main()
