#!/usr/bin/env python3
"""probe_producer_cli.py -- implementation audit probes of the FROZEN producer verifier.

Runs research/master/wp-review-20260923/inputs/wp_verify.py (sha256 30cd14c9...) as a
black box via subprocess (READ ONLY; nothing is imported from it; PYTHONDONTWRITEBYTECODE
set; working directory is a temporary directory; no --failout).  Records return code and
the final output line of each probe in probes/producer_probes.json.

Groups:
  P1  WP-1 and its extensions on the empty certificate "1 10 1 0" (L'=5, W0=1, no points;
      the contained square [0,1]^2 has weight 0, so any VERIFIED is a false acceptance).
  P2  malformed certificates (crash vs. clean rejection).
  P3  differential runs: the producer on this audit's mathematical negative controls
      (must be NOT VERIFIED) and on the legacy 4.5625 certificate (positive control).
  P4  (--with-default) the recorded default run of the frozen 147/32 certificate,
      compared with research/master/wp-review-20260923/default_replay.json.
Usage: python probe_producer_cli.py [--with-default] [--procs 8]
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
REV = os.path.join(ROOT, 'research', 'master', 'wp-review-20260923')
PROD = os.path.join(REV, 'inputs', 'wp_verify.py')
CERT = os.path.join(REV, 'inputs', 'WP_L1176_256.txt')
PROD_SHA = '30cd14c96c2ead20792467c635f6ed8ef86f6ecc28cc791c9f848c432b3f6836'
OUT = os.path.join(HERE, 'probes')


def run(cert, args, tmp, timeout=1800):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    t0 = time.time()
    try:
        p = subprocess.run([sys.executable, PROD, cert, *args], capture_output=True, text=True,
                           timeout=timeout, cwd=tmp, env=env)
    except subprocess.TimeoutExpired:
        return {'returncode': None, 'timeout': True, 'elapsed_s': round(time.time() - t0, 1)}
    out = p.stdout.strip().split('\n') if p.stdout.strip() else []
    err = p.stderr.strip().split('\n') if p.stderr.strip() else []
    stats = [ln for ln in out if ln.startswith('top-level boxes')]
    return {'returncode': p.returncode,
            'verified_printed': any(ln.startswith('VERIFIED:') for ln in out),
            'stats': [re.sub(r'time [0-9.]+s', 'time <elapsed>', s) for s in stats],
            'last_stdout': out[-1:], 'last_stderr': err[-1:],
            'elapsed_s': round(time.time() - t0, 1)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--with-default', action='store_true')
    ap.add_argument('--procs', default='8')
    a = ap.parse_args()
    sha = hashlib.sha256(open(PROD, 'rb').read()).hexdigest()
    if sha != PROD_SHA:
        print('producer file hash mismatch', sha)
        return 1
    os.makedirs(OUT, exist_ok=True)
    res = {'producer': os.path.relpath(PROD, ROOT).replace('\\', '/'), 'producer_sha256': sha, 'probes': {}}
    with tempfile.TemporaryDirectory(prefix='wp147adv-probe-') as tmp:
        empty = os.path.join(tmp, 'empty.txt')
        with open(empty, 'w', newline='\n') as f:
            f.write('1 10 1 0\n')
        p1 = {
            'grid_0': ['--grid', '0'], 'grid_-1': ['--grid', '-1'], 'tgrid_0': ['--tgrid', '0'],
            'tgrid_-3': ['--tgrid', '-3'], 'maxfail_0': ['--maxfail', '0'], 'maxfail_-1': ['--maxfail', '-1'],
            'procs_0': ['--procs', '0'], 'procs_-1': ['--procs', '-1'],
            'minw_nan': ['--minw', 'nan'], 'minw_inf': ['--minw', 'inf'], 'minw_-1': ['--minw', '-1'],
            'minw_1e9': ['--minw', '1e9'], 'nsq_0': ['--nsq', '0'],
            'defaults_grid1_tgrid1': ['--grid', '1', '--tgrid', '1'],
            'defaults': [],
        }
        for name, args in p1.items():
            extra = ['--procs', '1'] if not name.startswith('procs') else []
            r = run(empty, extra + args, tmp, timeout=300)
            r['false_acceptance'] = bool(r.get('verified_printed')) and r.get('returncode') == 0
            res['probes']['P1_empty_cert__' + name] = r
            print('P1', name, r.get('returncode'), 'FALSE-ACCEPT' if r['false_acceptance'] else 'ok',
                  (r.get('last_stdout') or r.get('last_stderr')), flush=True)
        malformed = {
            'n_too_large': '1 10 1 1\n',
            'trailing_token': '1 10 1 0\n5\n',
            'negative_K': '-1 10 1 0\n',
            'noninteger_W0': '1 10 1.0 0\n',
            'underscore_token': '1 1_0 1 0\n',
        }
        for name, text in malformed.items():
            path = os.path.join(tmp, name + '.txt')
            with open(path, 'w', newline='\n') as f:
                f.write(text)
            r = run(path, ['--procs', '1'], tmp, timeout=300)
            r['false_acceptance'] = bool(r.get('verified_printed')) and r.get('returncode') == 0
            res['probes']['P2_malformed__' + name] = r
            print('P2', name, r.get('returncode'), 'FALSE-ACCEPT' if r['false_acceptance'] else 'ok',
                  (r.get('last_stdout') or r.get('last_stderr')), flush=True)
        diffs = {
            'N1_W0_raised': os.path.join(HERE, 'controls', 'N1_W0_raised.txt'),
            'N2_orbit_lowered': os.path.join(HERE, 'controls', 'N2_orbit_lowered.txt'),
            'N3_orbit_moved': os.path.join(HERE, 'controls', 'N3_orbit_moved.txt'),
            'N4_L_increased_4.625': os.path.join(HERE, 'controls', 'N4_L_increased_4.625.txt'),
            'legacy_4.5625_positive': os.path.join(ROOT, 'archive', 'legacy_workspace', 'certificates',
                                                   'lower_bound_4.5625.txt'),
        }
        for name, path in diffs.items():
            r = run(path, ['--procs', a.procs], tmp)
            res['probes']['P3_differential__' + name] = r
            print('P3', name, r.get('returncode'), r.get('stats'), r.get('last_stdout'), flush=True)
        if a.with_default:
            r = run(CERT, ['--procs', a.procs], tmp, timeout=3600)
            ref = json.load(open(os.path.join(REV, 'default_replay.json')))
            want = (f"top-level boxes {ref['top_level_boxes']}, nodes {ref['nodes']}, closed {ref['closed']}, "
                    f"empty(inadmissible) {ref['empty']}, failures {ref['failures']}, time <elapsed>")
            r['matches_master_default_replay_counts'] = (r.get('stats') == [want])
            res['probes']['P4_default_run_147_32'] = r
            print('P4 default', r.get('returncode'), r.get('stats'), r['matches_master_default_replay_counts'],
                  r.get('elapsed_s'), flush=True)
    path = os.path.join(OUT, 'producer_probes.json')
    old = json.load(open(path)) if os.path.exists(path) else None
    if old and not a.with_default and 'P4_default_run_147_32' in old.get('probes', {}):
        res['probes']['P4_default_run_147_32'] = old['probes']['P4_default_run_147_32']
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(res, indent=2) + '\n')
    fa = [k for k, v in res['probes'].items() if v.get('false_acceptance')]
    print('false acceptances:', fa)
    return 0


if __name__ == '__main__':
    sys.exit(main())
