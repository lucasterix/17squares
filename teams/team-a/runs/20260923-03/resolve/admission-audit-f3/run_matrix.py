"""Run the producer's test and the repaired test against every verifier variant.

Usage: /opt/homebrew/bin/python3 run_matrix.py
Requires make_variants.py to have been run. Writes logs/matrix.json and
logs/<variant>.{orig,repaired}.txt. Prints one line per variant and a final
MATRIX OK / MATRIX MISMATCH against the expectations fixed below.
Exit 0 iff every observed exit code and failing-section set equals the expectation.

The producer's test_verifier.py (object of audit) is executed as a subprocess inside
each variant directory, for information only; it is never evidence for a geometric
claim. Temporary files go to ./_tmp (inside this directory).
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = '/opt/homebrew/bin/python3'

# expected: (original-test exit, repaired-test exit, set of repaired sections with failures)
EXPECT = {
    'O':             (0, 1, {'S1', 'S2', 'S3'}),
    'R':             (0, 0, set()),
    'O_M1float':     (0, 1, {'S1', 'S2', 'S3', 'S4'}),
    'O_M2limden':    (0, 1, {'S1', 'S2', 'S3', 'S4'}),
    'O_M3owner_i':   (1, 1, {'S0', 'S1', 'S2', 'S3', 'S4'}),
    'O_M4owner_j':   (1, 1, {'S0', 'S1', 'S2', 'S3', 'S4'}),
    'O_M5axis_sc':   (1, 1, {'S0', 'S1', 'S2', 'S3', 'S4'}),
    'R_M1float':     (0, 1, {'S4'}),
    'R_M2limden':    (0, 1, {'S4'}),
    'R_M3owner_i':   (1, 1, {'S0', 'S4'}),
    'R_M4owner_j':   (1, 1, {'S0', 'S4'}),
    'R_M5axis_sc':   (1, 1, {'S0', 'S4'}),
}


def run(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, timeout=1200)
    return r.returncode, (r.stdout + r.stderr).decode('utf-8', 'replace')


def main():
    os.makedirs(os.path.join(HERE, 'logs'), exist_ok=True)
    tmp = os.path.join(HERE, '_tmp')
    os.makedirs(tmp, exist_ok=True)
    rows = {}
    all_ok = True
    for name, (e_orig, e_rep, e_secs) in EXPECT.items():
        vdir = os.path.join(HERE, 'variants', name)
        rc_o, out_o = run([PY, '-B', 'test_verifier.py'], vdir)
        rc_r, out_r = run([PY, '-B', os.path.join(HERE, 'test_verifier_repaired.py'), vdir,
                           '--tmpdir', tmp], HERE)
        with open(os.path.join(HERE, 'logs', name + '.orig.txt'), 'w') as fh:
            fh.write(out_o[-3000:])
        with open(os.path.join(HERE, 'logs', name + '.repaired.txt'), 'w') as fh:
            fh.write(out_r)
        m = re.search(r'^sections: (.*)$', out_r, re.M)
        secs = {}
        if m:
            for part in m.group(1).split(', '):
                s, frac = part.split()
                a, b = map(int, frac.split('/'))
                secs[s] = [a, b]
        failing = {s for s, (a, b) in secs.items() if a != b}
        ok = (rc_o == e_orig and rc_r == e_rep and failing == e_secs)
        all_ok &= ok
        rows[name] = {'original_test_exit': rc_o, 'repaired_test_exit': rc_r,
                      'repaired_sections': secs, 'failing_sections': sorted(failing),
                      'as_expected': ok}
        print('%-13s original-test exit %d | repaired-test exit %d | failing %s | %s'
              % (name, rc_o, rc_r, ','.join(sorted(failing)) or '-', 'ok' if ok else 'MISMATCH'))
    with open(os.path.join(HERE, 'logs', 'matrix.json'), 'w') as fh:
        json.dump(rows, fh, indent=1, sort_keys=True)
    print('MATRIX OK' if all_ok else 'MATRIX MISMATCH')
    return 0 if all_ok else 1


if __name__ == '__main__':
    sys.exit(main())
