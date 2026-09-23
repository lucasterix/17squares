"""FREEZE a numerical candidate (CONSTRUCTION_RULES.md rule 7).

usage: python freeze.py POLISHED_OR_SUMMARY.json INDEX FROZEN_ID
Writes FROZEN/FROZEN_ID/: numerical.json (original float data + provenance, never modified afterwards),
float_validation.json, exact_candidate.json (if the rational reconstruction passes geometry),
verifier_require_improvement.json (master verifier with --require-improvement) and freeze_log.json.
Refuses to overwrite an existing FROZEN_ID directory.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import catools

HERE = Path(__file__).resolve().parent


def main():
    src, index, fid = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    out = HERE / 'FROZEN' / fid
    if out.exists():
        print('refusing to overwrite', out)
        return 2
    out.mkdir(parents=True)
    d = json.loads(Path(src).read_text(encoding='utf-8'))
    rec = d['records'][index] if 'records' in d else (d['top'][index] if 'top' in d else d)
    cfg = rec['config']
    prov = {k: v for k, v in rec.items() if k != 'config'}
    runner = {p: hashlib.sha256((HERE / p).read_bytes()).hexdigest() for p in ('assembly.js', 'slp.js', 'catools.py') if (HERE / p).exists()}
    num = {'frozen_id': fid, 'source_file': Path(src).as_posix(), 'source_index': index, 'provenance': prov,
           'code_sha256_at_freeze': runner, 'base_commit': '4ea6138', 'config': cfg,
           'note': 'FLOAT numerical original; not a certificate.'}
    w = lambda name, obj: (out / name).write_text(json.dumps(obj, indent=1) + '\n', encoding='utf-8', newline='\n')
    w('numerical.json', num)
    w('float_validation.json', catools.validate(cfg))
    log = {}
    for den in (10**7, 10**9, 10**11):
        data, res, delta = catools.export(cfg, den)
        log[str(den)] = {'geometry': res.get('geometry'), 'delta': delta, 'L': data['L'] if data else None,
                         'comparison': res.get('comparison_to_reference_U')}
        if data is not None:
            w('exact_candidate.json', data)
            p = subprocess.run([sys.executable, str(HERE / 'inputs' / 'verify_rational_packing.py'),
                                str(out / 'exact_candidate.json'), '--require-improvement'], capture_output=True, text=True)
            (out / 'verifier_require_improvement.json').write_text(p.stdout, encoding='utf-8', newline='\n')
            log[str(den)]['verifier_exit_require_improvement'] = p.returncode
            if p.returncode == 0:
                break
    w('freeze_log.json', log)
    print(json.dumps(log, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
