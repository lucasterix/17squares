"""cons-class: SEPARATE exact reconstructions of retained near-threshold (NEAR_U/) and apparent-improvement
(FROZEN/) cases (CONSTRUCTION_RULES_v2 s.1). The numeric originals in NEAR_U/ and FROZEN/ are only read.

Usage (from the cons-class directory):  python tools/nearu_exact.py [--stage slp] [--all]
For every retained file (default: the lowest-side file of each distinct (source record) among stages
'slp' / 'L_slp' -- the feasible polished stage; --all: every file), extracts the configuration verbatim
into exact/retained/inputs/<tag>.cfg.json, then runs
    runner/exact_class.py  (rational reconstruction + independent exact SAT re-check, Fractions)
    inputs/verify_rational_packing.py  (master verifier; plain and --require-improvement)
and writes exact/retained/<tag>.summary.json plus exact/retained/INDEX.json. Exact comparison with U is the
master verifier's Sturm comparison against the algebraic reference; no decimal gate.
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
OUT = HERE / 'exact' / 'retained'


def cfg_of(d):
    if 'config' in d and 'retention_kind' in d and 'numeric_original' not in d:
        return d['config']
    no = d.get('numeric_original', {})
    return no.get('config_slp') or no.get('config')


def main():
    allf = '--all' in sys.argv
    files = sorted((HERE / 'NEAR_U').rglob('*.json')) + sorted((HERE / 'FROZEN').rglob('*.json'))
    groups = {}
    for f in files:
        d = json.loads(f.read_text(encoding='utf-8'))
        stage = d.get('stage', '')
        if not allf and stage not in ('slp', 'L_slp') and d.get('retention_kind') != 'FROZEN':
            continue
        key = f.as_posix() if allf else (d.get('source', '') + '#' + str(d.get('line', '')) if 'source' in d else d.get('batch', '') + '#' + str(d.get('start')))
        L = float(d.get('L_float') or d.get('side_float'))
        if key not in groups or L < groups[key][0]:
            groups[key] = (L, f, d)
    (OUT / 'inputs').mkdir(parents=True, exist_ok=True)
    index = []
    for key, (L, f, d) in sorted(groups.items(), key=lambda t: t[1][0]):
        tag = f.stem
        inp = OUT / 'inputs' / (tag + '.cfg.json')
        if not inp.exists():
            inp.write_text(json.dumps({'source_retained_file': f.relative_to(HERE).as_posix(), 'config': cfg_of(d)}, indent=1) + '\n', encoding='utf-8', newline='\n')
        stem = (OUT / tag).relative_to(HERE).as_posix()
        p = subprocess.run([sys.executable, 'runner/certify.py', inp.relative_to(HERE).as_posix(), stem], cwd=HERE, capture_output=True, text=True)
        s = json.loads((HERE / (stem + '.summary.json')).read_text(encoding='utf-8')) if p.returncode == 0 else None
        index.append({'retained_file': f.relative_to(HERE).as_posix(), 'kind': d.get('retention_kind'), 'float_side': repr(L),
                      'exact_candidate': stem + '.json', 'exact_L_float': s and s['L_float'], 'geometry': s and s['geometry'],
                      'comparison_to_reference_U': s and s['comparison_to_reference_U'], 'require_improvement_exit': s and s['verifier_require_improvement_exit'],
                      'independent_exact_recheck': 'runner/exact_class.py strict feasibility assert passed' if s else 'FAILED: ' + p.stdout[-300:] + p.stderr[-300:]})
        print(index[-1]['float_side'], index[-1]['geometry'], index[-1]['comparison_to_reference_U'], index[-1]['exact_L_float'], tag)
    (OUT / 'INDEX.json').write_text(json.dumps({'tool': 'tools/nearu_exact.py', 'entries': index,
                                                'decision': 'an exact reconstruction greater than U decides nothing about other nearby packings; it only shows this retained case does not certify L < U'}, indent=1) + '\n', encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
