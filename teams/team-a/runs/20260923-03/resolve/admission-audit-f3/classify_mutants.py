"""Classify each variant's answers on the 160 certified rotated exact-contact fixtures.

Usage: /opt/homebrew/bin/python3 classify_mutants.py
Categories: correct; FALSE ADMISSION (certified overlap/wall violation answered PASS);
false rejection (certified admissible answered FAIL); misattributed (FAIL, but not the
certified pair/square); exception. Writes logs/classification.json. Exit 0 iff O and R
are correct on all 160 fixtures (the mutants are expected to be wrong).
The variants are imported for information only (objects of the test, not evidence).
"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rotated_contacts as rc  # noqa: E402

NAMES = ['O', 'R', 'R_M1float', 'R_M2limden', 'R_M3owner_i', 'R_M4owner_j', 'R_M5axis_sc']


def load(name):
    path = os.path.join(HERE, 'variants', name, 'verify_rational_packing.py')
    spec = importlib.util.spec_from_file_location('variant_' + name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def classify(v, sq, exp):
    try:
        r = v.verify(rc.to_json(sq, rc.L, 'fixture'))
    except Exception:
        return 'exception'
    if exp == ('PASS',):
        return 'correct' if r.get('geometry') == 'PASS' else 'false rejection'
    if r.get('geometry') == 'PASS':
        return 'FALSE ADMISSION'
    got = r.get('pair') if exp[0] == 'interior overlap' else r.get('square')
    return 'correct' if (r.get('reason') == exp[0] and got == exp[1]) else 'misattributed'


def main():
    fixtures = rc.all_fixtures()
    table = {}
    for name in NAMES:
        v = load(name)
        counts = {}
        for fname, sq, exp in fixtures:
            c = classify(v, sq, exp)
            counts[c] = counts.get(c, 0) + 1
        table[name] = counts
        print('%-12s %s' % (name, ', '.join('%s %d' % kv for kv in sorted(counts.items()))))
    with open(os.path.join(HERE, 'logs', 'classification.json'), 'w') as fh:
        json.dump(table, fh, indent=1, sort_keys=True)
    ok = table['O'] == {'correct': len(fixtures)} and table['R'] == {'correct': len(fixtures)}
    print('O and R correct on all fixtures:', ok)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
