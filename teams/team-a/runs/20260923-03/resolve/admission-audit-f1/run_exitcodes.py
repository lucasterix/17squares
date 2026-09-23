"""Exit-code comparison: producer copy (ORIG, verbatim 00050cf) vs repaired variants R1, R12.

Disclosure: ORIG is the producer's program, executed as a subprocess on a verbatim copy, for
confirmation of the analytic derivation in REPORT.txt; it is never used as evidence for any
geometric claim. R1/R12 are ORIG with main() replaced by make_patched.py.
Run from this directory after replay steps 1-3:  /opt/homebrew/bin/python3 run_exitcodes.py
Writes results_exitcodes.json. Exit 0 iff every expectation below holds.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONTROLS = HERE.parent.parent / 'admission-audit' / 'controls'
PY = sys.executable
PROG = {'ORIG': HERE / 'producer_copy' / 'verify_rational_packing.py',
        'R1': HERE / 'patched_r1' / 'verify_rational_packing.py',
        'R12': HERE / 'patched_r12' / 'verify_rational_packing.py'}


def run(prog, args):
    r = subprocess.run([PY, str(prog)] + args, capture_output=True, timeout=900)
    tag = ''
    try:
        out = json.loads(r.stdout.decode())
        tag = out.get('geometry', '?') + (' ' + out.get('error_type', '') if 'error_type' in out else '')
        if out.get('error'):
            tag += ' | ' + out['error'][:70]
    except Exception:
        err = r.stderr.decode(errors='replace').strip().splitlines()
        tag = ('stderr: ' + err[-1][:90]) if err else ('stdout: ' + r.stdout.decode(errors='replace')[:40].replace('\n', ' '))
    return r.returncode, tag


def main():
    ok = True
    res = {'specific': [], 'corpus_differences': [], 'corpus_count': 0}
    inp = HERE / 'inputs'
    # Program copies next to the corrupted reference (the programs read HERE/reference_U.json).
    for name in ('ORIG', 'R1'):
        d = HERE / 'refdeep' / name
        d.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(PROG[name], d / 'verify_rational_packing.py')
        shutil.copyfile(HERE / 'refdeep' / 'reference_U.json', d / 'reference_U.json')
    specific = [
        # (label, argv, {program: expected code})
        ('I32 unclosed 200000', [str(CONTROLS / 'I32_deep_nesting.json')], {'ORIG': 1, 'R1': 2, 'R12': 2}),
        ('I32 --require-improvement', [str(CONTROLS / 'I32_deep_nesting.json'), '--require-improvement'], {'ORIG': 1, 'R1': 2, 'R12': 2}),
        ('D1 balanced 200000', [str(inp / 'D1_balanced_200000.json')], {'ORIG': 1, 'R1': 2, 'R12': 2}),
        ('D2 feasible grid + deep note', [str(inp / 'D2_grid_deep_note.json')], {'ORIG': 1, 'R1': 2, 'R12': 2}),
        ('D2 --require-improvement', [str(inp / 'D2_grid_deep_note.json'), '--require-improvement'], {'ORIG': 1, 'R1': 2, 'R12': 2}),
        ('D3 feasible grid + note depth 1000', [str(inp / 'D3_grid_note_1000.json')], {'ORIG': 0, 'R1': 0, 'R12': 0}),
        ('D3 --require-improvement', [str(inp / 'D3_grid_note_1000.json'), '--require-improvement'], {'ORIG': 1, 'R1': 1, 'R12': 1}),
        ('D4 feasible grid', [str(inp / 'D4_grid.json')], {'ORIG': 0, 'R1': 0, 'R12': 0}),
        ('S2 feasible, 4394-digit gap', [str(inp / 'S2_bigden_L6.json')], {'ORIG': 2, 'R1': 2, 'R12': 2}),
        ('argv -h (no file read)', ['-h'], {'ORIG': 0, 'R1': 0, 'R12': 2}),
        ('argv --he (prefix of --help)', ['--he'], {'ORIG': 0, 'R1': 0, 'R12': 2}),
        ('argv -- -h (path named -h, absent)', ['--', '-h'], {'ORIG': 2, 'R1': 2, 'R12': 2}),
    ]
    for label, argv, exp in specific:
        for name, want in exp.items():
            code, tag = run(PROG[name], argv)
            good = code == want
            ok &= good
            res['specific'].append({'case': label, 'program': name, 'exit': code, 'expected': want, 'info': tag})
            print('%-38s %-4s exit %d (expected %d) %s  %s' % (label, name, code, want, 'ok' if good else 'MISMATCH', tag))
    for name, want in (('ORIG', 1), ('R1', 2)):
        code, tag = run(HERE / 'refdeep' / name / 'verify_rational_packing.py', [str(inp / 'D4_grid.json')])
        good = code == want
        ok &= good
        res['specific'].append({'case': 'deep reference_U.json + D4', 'program': name, 'exit': code, 'expected': want, 'info': tag})
        print('%-38s %-4s exit %d (expected %d) %s  %s' % ('deep reference_U.json + D4', name, code, want, 'ok' if good else 'MISMATCH', tag))
    # Corpus: the admission-audit controls (read-only), both modes, all three programs.
    files = sorted(p for p in CONTROLS.glob('*.json') if p.name != 'EXPECTED.json')
    expected_diff = {('I32_deep_nesting.json', False), ('I32_deep_nesting.json', True)}
    seen_diff = set()
    for p in files:
        for flag in (False, True):
            argv = [str(p)] + (['--require-improvement'] if flag else [])
            codes = {name: run(prog, argv)[0] for name, prog in PROG.items()}
            res['corpus_count'] += 1
            if len(set(codes.values())) != 1:
                seen_diff.add((p.name, flag))
                res['corpus_differences'].append({'file': p.name, 'flag': flag, 'codes': codes})
                print('corpus difference', p.name, 'flag' if flag else 'noflag', codes)
            if codes['R1'] != codes['R12']:
                ok = False
    corpus_ok = seen_diff == expected_diff and all(
        d['codes']['ORIG'] == 1 and d['codes']['R1'] == 2 and d['codes']['R12'] == 2 for d in res['corpus_differences'])
    ok &= corpus_ok
    print('corpus: %d files x 2 modes = %d runs per program; differences only at I32 (1 -> 2): %s'
          % (len(files), res['corpus_count'], corpus_ok))
    res['all_expectations_met'] = bool(ok)
    (HERE / 'results_exitcodes.json').write_text(json.dumps(res, indent=1))
    print('EXITCODES', 'OK' if ok else 'MISMATCH')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
