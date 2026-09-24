"""cons-class: export + master-verifier wrapper (exact; standard library only).

Usage (from the cons-class directory):
    python runner/certify.py INPUT_RECORD.json exact/STEM [--tau p/q]
Runs  runner/exact_class.py INPUT exact/STEM            -> exact/STEM.json, exact/STEM.meta.json
      inputs/verify_rational_packing.py exact/STEM.json  -> exact/STEM.verify.json (exit code recorded)
      same with --require-improvement                    -> exact/STEM.verify_improve.json
and writes exact/STEM.summary.json with: geometry verdict, exact comparison with U (Sturm, verifier),
exact comparison with V, exact class check, exact wide counts. Nothing is inferred beyond these checks.
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent


def run(cmd, out_path):
    p = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True)
    Path(HERE / out_path).write_text(p.stdout, encoding='utf-8', newline='\n')
    return p.returncode, p.stdout, p.stderr


def main():
    args = sys.argv[1:]
    extra = []
    if '--tau' in args:
        k = args.index('--tau')
        extra = ['--tau', args[k + 1]]
        del args[k:k + 2]
    src, stem = args
    rc, out, err = run([sys.executable, 'runner/exact_class.py', src, stem] + extra, stem + '.export.log')
    if rc != 0:
        print('EXPORT FAILED', err)
        sys.exit(1)
    meta = json.loads(Path(HERE / (stem + '.meta.json')).read_text(encoding='utf-8'))
    rc1, out1, _ = run([sys.executable, 'inputs/verify_rational_packing.py', stem + '.json'], stem + '.verify.json')
    rc2, out2, _ = run([sys.executable, 'inputs/verify_rational_packing.py', stem + '.json', '--require-improvement'], stem + '.verify_improve.json')
    v = json.loads(out1)
    summary = {
        'input': src, 'candidate': stem + '.json',
        'L': meta['after']['L'], 'L_float': meta['after']['L_float'],
        'verifier_exit': rc1, 'verifier_require_improvement_exit': rc2,
        'geometry': v.get('geometry'), 'comparison_to_reference_U': v.get('comparison_to_reference_U'),
        'strict_improvement_over_reference': v.get('strict_improvement_over_reference'),
        'input_sha256': v.get('input_sha256'), 'minimum_wall_margin': v.get('minimum_wall_margin'),
        'L_le_V_exact': meta['L_le_V_exact'], 'L_minus_V_float': meta['L_minus_V_float'],
        'tau': meta['tau'], 'n_designated': meta['n_designated'], 'designated_narrow': meta['designated_narrow'],
        'class_check_exact': meta['class_check_exact'], 'wide_counts_exact': meta['wide_counts_exact'],
        'lower_bound_implication': 'none',
        'independence': 'NOT independent of E1 (this worker may seed from E1/E1V and pools); see campaign records',
    }
    Path(HERE / (stem + '.summary.json')).write_text(json.dumps(summary, indent=1) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({k: summary[k] for k in ('L_float', 'geometry', 'comparison_to_reference_U', 'L_le_V_exact', 'n_designated',
                                              'class_check_exact', 'wide_counts_exact', 'verifier_exit', 'verifier_require_improvement_exit')}))


if __name__ == '__main__':
    main()
