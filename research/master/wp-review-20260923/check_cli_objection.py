"""Reproduce malformed-option false acceptance in the frozen producer CLI.

This runs the producer as the object under attack; it is not an independent
implementation of the weighted-point continuum verifier. No network access.
"""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent

def main():
    cases = []
    with tempfile.TemporaryDirectory(prefix='wp-cli-objection-') as tmp:
        cert = Path(tmp) / 'empty_points.txt'
        cert.write_text('1 10 1 0\n')  # L=5, W0=1, no points
        for args in (['--grid', '0'], ['--grid', '-1'],
                     ['--tgrid', '0'], ['--maxfail', '0']):
            run = subprocess.run(
                [sys.executable, str(HERE/'inputs/wp_verify.py'), str(cert),
                 '--procs', '1', *args], text=True, capture_output=True,
                timeout=30)
            false_accept = run.returncode == 0 and '\nVERIFIED:' in run.stdout
            assert false_accept, (args, run.returncode, run.stdout, run.stderr)
            cases.append({'options':args, 'returncode':run.returncode,
                          'false_acceptance':True,
                          'stdout':re.sub(r'time [0-9.]+s', 'time <elapsed>', run.stdout)})
    # The promised single-square coverage is false: [0,1]^2 contains weight 0.
    # This directly refutes the printed universal coverage assertion. No
    # packing construction is needed for that counterexample.
    out = {'status':'FOUR_CLI_FALSE_ACCEPTANCES_REPRODUCED',
           'certificate':'1 10 1 0',
           'exact_counterexample':'The contained closed square [0,1]^2 has weight 0 < W0=1.',
           'scope':'Invalid CLI options break the unconditional verifier proposition. The recorded default-grid 4.59375 run is not refuted.',
           'cases':cases}
    (HERE/'cli_objection.json').write_text(json.dumps(out, indent=2)+'\n')
    print(out['status'])

if __name__ == '__main__':
    main()
