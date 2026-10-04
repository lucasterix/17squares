"""Run the master verifier copy (inputs/, from ba22bc4) on every exact export, plain and with
--require-improvement, and cross-compare with out/own_check_all.json and the producer's stored
*.verifier.json.  Subprocess only; no producer code is imported.

Usage: python run_master.py   (writes out/master_vs_own.json)
"""
import glob
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROD = HERE.parent / 'cons-assembly'
VER = HERE / 'inputs' / 'verify_rational_packing.py'


def run(path, req):
    cmd = [sys.executable, str(VER), str(path)] + (['--require-improvement'] if req else [])
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, json.loads(p.stdout)


def main():
    own = {Path(r['file']).name: r for r in json.load(open(HERE / 'out' / 'own_check_all.json'))['results']}
    files = sorted(glob.glob(str(PROD / 'exact' / '*.exact.json'))) + \
        sorted(glob.glob(str(PROD / 'exact' / 'final' / '*.exact.json')))
    files += [str(HERE / 'inputs' / 'control_packing_at_V.json')]
    rows = []
    disagreements = []
    for f in files:
        name = Path(f).name
        rc0, o0 = run(f, False)
        rc1, o1 = run(f, True)
        row = {'file': str(Path(f).relative_to(HERE.parent)).replace('\\', '/'),
               'input_sha256': o0.get('input_sha256'),
               'master_geometry': o0.get('geometry'), 'master_exit_plain': rc0,
               'master_exit_require_improvement': rc1,
               'master_L': o0.get('L'), 'master_cmpU': o0.get('comparison_to_reference_U'),
               'master_min_wall': o0.get('minimum_wall_margin')}
        if o0.get('pair_witnesses'):
            row['master_min_pair_gap'] = str(min(__import__('fractions').Fraction(w['gap'])
                                                 for w in o0['pair_witnesses']))
        if name in own:
            r = own[name]
            row.update({'own_feasible': r['feasible'], 'own_L': r['L'], 'own_cmpU': r['compare_U'],
                        'own_min_wall': r['min_wall_margin'], 'own_min_pair_gap': r['min_pair_best_gap'],
                        'own_sha256': r['sha256']})
            agree = (r['feasible'] == (o0.get('geometry') == 'PASS') and r['L'] == o0.get('L') and
                     r['compare_U'] == o0.get('comparison_to_reference_U') and
                     r['min_wall_margin'] == o0.get('minimum_wall_margin') and
                     r['min_pair_best_gap'] == row.get('master_min_pair_gap') and
                     r['sha256'] == o0.get('input_sha256'))
            row['own_vs_master_agree'] = agree
            if not agree:
                disagreements.append(name)
        stored = Path(f.replace('.exact.json', '.verifier.json'))
        if f.endswith('.exact.json') and stored.exists():
            s = json.loads(stored.read_text())
            row['stored_verifier_matches'] = {k: s.get(k) == o0.get(k) for k in
                                              ('geometry', 'L', 'comparison_to_reference_U', 'input_sha256',
                                               'minimum_wall_margin')}
        rows.append(row)
        print(name, rc0, rc1, o0.get('geometry'), o0.get('comparison_to_reference_U'), row.get('own_vs_master_agree'),
              all(row.get('stored_verifier_matches', {'x': True}).values()))
    summary = {'n': len(rows), 'disagreements': disagreements,
               'all_plain_exit0': all(r['master_exit_plain'] == 0 for r in rows),
               'all_require_improvement_exit1': all(r['master_exit_require_improvement'] == 1 for r in rows),
               'rows': rows}
    with open(HERE / 'out' / 'master_vs_own.json', 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(summary, fh, indent=1)
        fh.write('\n')
    print('n=%d disagreements=%s all_plain_exit0=%s all_req_exit1=%s' % (
        len(rows), disagreements, summary['all_plain_exit0'], summary['all_require_improvement_exit1']))


if __name__ == '__main__':
    main()
