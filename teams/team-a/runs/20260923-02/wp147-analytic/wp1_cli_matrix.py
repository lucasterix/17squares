#!/usr/bin/env python3
"""wp1_cli_matrix.py -- WP-1 option/certificate matrix and guard harness.

FOR INFORMATION when run on the frozen producer (default): the producer is the
object under attack, executed on a hash-checked copy (./frozen/wp_verify.py of
04b96a7:research/master/wp-review-20260923/inputs/wp_verify.py).  Its output is
never used as evidence for the 147/32 certificate.

Later use (guard harness): pass --verifier PATH to a REPAIRED producer extracted
from a pinned Team B commit.  A conforming verifier must ACCEPT exactly the
positive controls and must NOT ACCEPT any malformed call or false certificate.

ACCEPT := exit code 0 and a line starting with 'VERIFIED' on stdout.

All tiny certificates are written to ./controls/.  Mathematical status:
  tiny_true   "2 6 1 1 / 3 3 1"  L'=3/2, one point at the centre: TRUE (every
              closed unit square in [0,3/2]^2 has centre within sup-distance 1/4
              of (3/4,3/4), hence Euclidean distance <= sqrt2/4 < 1/2, and the
              inscribed disc of radius 1/2 contains the point).
  empty5      "1 10 1 0"  L'=5, no points: FALSE ([0,1]^2 has weight 0); its
              printed conclusion s_17 >= 5 also contradicts E1 (U < 5).
  tiny_false  "2 12 1 1 / 6 6 1"  L'=3, centre point: FALSE ([0,1]^2 misses it).
  tiny_heavy  "2 6 2 1 / 3 3 1"  threshold W0=2 above every square's weight 1: FALSE.
  neg_W0      "1 10 -1 0" with --nsq -1: the program's printed claim 's_{-1} >= 5' is
              meaningless; Theorem weights needs n>=1 and W0>=1 (NEW row, not in WP-1).

Replay (from the worktree root; at most 2 processes per run):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/wp147-analytic/wp1_cli_matrix.py
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/wp147-analytic/wp1_cli_matrix.py --verifier PATH --out FILE
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
PY = '/opt/homebrew/bin/python3'
FROZEN_SHA = '30cd14c96c2ead20792467c635f6ed8ef86f6ecc28cc791c9f848c432b3f6836'

CERTS = {
    'tiny_true': '2 6 1 1\n3 3 1\n',
    'empty5': '1 10 1 0\n',
    'tiny_false': '2 12 1 1\n6 6 1\n',
    'tiny_heavy': '2 6 2 1\n3 3 1\n',
    'neg_K': '-1 10 1 0\n',
    'neg_n': '1 10 1 -1\n',
    'n_mismatch': '2 6 1 2\n3 3 1\n',
    'zero_W0': '2 6 0 1\n3 3 1\n',
    'neg_W0': '1 10 -1 0\n',
    'neg_W0_pt': '2 12 -100 1\n6 6 1\n',
}

# (name, certificate, extra options, must_accept)
CASES = [
    ('positive tiny_true defaults', 'tiny_true', [], True),
    ('false empty5 defaults', 'empty5', [], False),
    ('false tiny_false defaults', 'tiny_false', [], False),
    ('false tiny_heavy defaults', 'tiny_heavy', [], False),
    ('WP-1 grid 0', 'empty5', ['--grid', '0'], False),
    ('WP-1 grid -1', 'empty5', ['--grid', '-1'], False),
    ('WP-1 tgrid 0', 'empty5', ['--tgrid', '0'], False),
    ('extra tgrid -1', 'empty5', ['--tgrid', '-1'], False),
    ('WP-1 maxfail 0', 'empty5', ['--maxfail', '0'], False),
    ('extra maxfail -1', 'empty5', ['--maxfail', '-1'], False),
    ('extra maxfail 0 on tiny_false', 'tiny_false', ['--maxfail', '0'], False),
    ('extra maxfail 2 on tiny_false', 'tiny_false', ['--maxfail', '2'], False),
    ('extra procs 0', 'empty5', ['--procs', '0'], False),
    ('extra procs -1', 'empty5', ['--procs', '-1'], False),
    ('extra nsq 0', 'empty5', ['--nsq', '0'], False),
    ('extra minw nan', 'empty5', ['--minw', 'nan'], False),
    ('extra minw inf', 'empty5', ['--minw', 'inf'], False),
    ('extra minw -1', 'empty5', ['--minw', '-1'], False),
    ('extra minw 1e9', 'tiny_false', ['--minw', '1e9'], False),
    ('extra grid 1 tgrid 1 on tiny_false', 'tiny_false', ['--grid', '1', '--tgrid', '1'], False),
    ('positive tiny_true grid 1 tgrid 1', 'tiny_true', ['--grid', '1', '--tgrid', '1'], True),
    ('cert neg_K', 'neg_K', [], False),
    ('cert neg_n', 'neg_n', [], False),
    ('cert n_mismatch', 'n_mismatch', [], False),
    ('cert zero_W0', 'zero_W0', [], False),
    ('cert neg_W0 defaults', 'neg_W0', [], False),
    ('NEW nsq -1 with W0 -1 (empty)', 'neg_W0', ['--nsq', '-1'], False),
    ('NEW nsq -1 with W0 -100 (1 point)', 'neg_W0_pt', ['--nsq', '-1'], False),
]


def frozen_copy():
    d = os.path.join(HERE, 'frozen')
    p = os.path.join(d, 'wp_verify.py')
    if not os.path.exists(p):
        os.makedirs(d, exist_ok=True)
        raw = subprocess.run([GIT, '-C', ROOT, 'show',
                              '04b96a7:research/master/wp-review-20260923/inputs/wp_verify.py'],
                             check=True, capture_output=True).stdout
        with open(p, 'wb') as f:
            f.write(raw)
    with open(p, 'rb') as f:
        if hashlib.sha256(f.read()).hexdigest() != FROZEN_SHA:
            raise SystemExit('frozen copy hash mismatch')
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--verifier', default=None)
    ap.add_argument('--out', default=os.path.join(HERE, 'wp1_cli_matrix_out.json'))
    a = ap.parse_args()
    ver = a.verifier or frozen_copy()
    with open(ver, 'rb') as f:
        vsha = hashlib.sha256(f.read()).hexdigest()
    cdir = os.path.join(HERE, 'controls')
    os.makedirs(cdir, exist_ok=True)
    for k, v in CERTS.items():
        with open(os.path.join(cdir, k + '.txt'), 'w') as f:
            f.write(v)
    rows = []
    for name, cert, opts, must in CASES:
        cmd = [PY, ver, os.path.join(cdir, cert + '.txt')]
        if '--procs' not in opts:
            cmd += ['--procs', '1']
        cmd += opts
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            rc, so, se = r.returncode, r.stdout, r.stderr
        except subprocess.TimeoutExpired:
            rc, so, se = 'timeout', '', ''
        accepted = rc == 0 and any(l.startswith('VERIFIED') for l in so.splitlines())
        kind = ('ACCEPT' if accepted else
                'TIMEOUT' if rc == 'timeout' else
                'CRASH:' + (se.strip().splitlines()[-1][:80] if se.strip() else '?') if 'Traceback' in se else
                'REJECT')
        stat = [l for l in so.splitlines() if l.startswith('top-level')]
        rows.append({'case': name, 'options': opts, 'certificate': CERTS[cert].strip().replace('\n', ' / '),
                     'must_accept': must, 'outcome': kind, 'returncode': rc,
                     'stats': (stat[0].split(', time')[0] if stat else None),
                     'conforms': accepted == must})
        print(f"{name:40s} {kind[:60]:60s} {'ok' if accepted == must else 'NONCONFORMING'}")
    nonconf = [r['case'] for r in rows if not r['conforms']]
    out = {'verifier': ver.replace(ROOT + os.sep, ''), 'verifier_sha256': vsha,
           'label': 'information only for the frozen producer (object under attack)',
           'nonconforming': nonconf, 'rows': rows}
    with open(a.out, 'w') as f:
        json.dump(out, f, indent=1)
        f.write('\n')
    print('nonconforming:', len(nonconf))
    return 0


if __name__ == '__main__':
    sys.exit(main())
