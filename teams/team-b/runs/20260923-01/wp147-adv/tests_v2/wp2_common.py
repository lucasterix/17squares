"""wp2_common.py -- shared helpers for the WP-2 regression tests of wp_adv_check_v2.py.

Stdlib only.  Checkers are always run as subprocesses with `python -B` (no bytecode files
are written next to the pinned sources).  Nothing here imports the checker under test.
"""
import hashlib
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)                                   # .../wp147-adv
ROOT = os.path.normpath(os.path.join(TOP, '..', '..', '..', '..', '..'))
V1 = os.path.join(TOP, 'wp_adv_check.py')                     # pinned, byte-identical
V2 = os.path.join(TOP, 'wp_adv_check_v2.py')
V1_SHA256 = '0759458b734b37614c759b45a91be683b3d9ce6c3c425d324e182c6ee5c5f3d2'
CERT_147 = os.path.join(ROOT, 'research', 'master', 'wp-review-20260923', 'inputs', 'WP_L1176_256.txt')
CERT_147_SHA256 = 'b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f'
CERT_LEGACY = os.path.join(ROOT, 'archive', 'legacy_workspace', 'certificates', 'lower_bound_4.5625.txt')
CERT_LEGACY_SHA256 = 'd78fbf2167a8fa2cec2c8e73d91391fefd04a131c97c41130a6753c3889c2c0f'
MASTER_CONTROLS = os.path.join(ROOT, 'research', 'master', 'wp-master-audit-20260923', 'master_controls.json')
V2_FORMAT = 'wp_adv_check_v2/progress-record/1'

EMPTY_CERT = b'1 10 1 0\n'        # L = 5, W0 = 1, no points: FALSE ([0,1]^2 has weight 0)
TINY = ['--grid', '1', '--tgrid', '1', '--maxdepth', '3']   # the WP-2 parameters


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(path):
    with open(path, 'rb') as f:
        return sha256_bytes(f.read())


def empty_cert_task_volume():
    """Volume of the single top task of '1 10 1 0' with grid = tgrid = 1, computed here
    independently of the checker: K = 1, S = K + 30, H = Lint * 2^(S-K-1) = 10 * 2^29,
    TMAX at scale 2^(16+28) is 27146 * 2^28."""
    H = 10 << 29
    TMS = 27146 << 28
    return H * H * TMS


def forged_wp2_line(checker_sha, cert_sha=None, v2_format=True):
    """The WP-2 forged record (master_controls.json 'cache_record'), re-signed for the given
    checker hash; with v2_format the signature carries the v2 progress-record format tag."""
    vol = empty_cert_task_volume()
    sig = {'cert_sha256': cert_sha or sha256_bytes(EMPTY_CERT), 'checker_sha256': checker_sha,
           'grid': 1, 'tgrid': 1, 'maxdepth': 3}
    if v2_format:
        sig['format'] = V2_FORMAT
    rec = {'id': 0, 'status': 'DONE', 'nodes': 1, 'closed': 1, 'empty': 0, 'irrelevant': 0,
           'maxdepth': 0, 'vol_top': str(vol), 'vol_closed': str(vol), 'vol_empty': '0',
           'vol_irrel': '0', 'vol_clipped': '0', 'balanced': True, 'min_excess': 0}
    return {'sig': sig, 'rec': rec}


def master_record():
    """The literal record of the master's WP-2 counterexample (v1 signature)."""
    with open(MASTER_CONTROLS, encoding='utf-8') as f:
        return json.load(f)['cache_record']


def write_bytes(path, b):
    with open(path, 'wb') as f:
        f.write(b)
    return path


def write_jsonl(path, objs):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        for o in objs:
            f.write((o if isinstance(o, str) else json.dumps(o)) + '\n')
    return path


def run(checker, cert, args, timeout=1800):
    t0 = time.time()
    p = subprocess.run([sys.executable, '-B', checker, cert, *args],
                       capture_output=True, text=True, timeout=timeout)
    return {'exit_code': p.returncode, 'stdout': p.stdout, 'stderr': p.stderr,
            'elapsed_s': round(time.time() - t0, 1)}


def out_lines(r):
    return r['stdout'].splitlines()


def unconditional_verified(r):
    """True iff the output contains an unconditional VERIFIED line (v1 or v2 style)."""
    return any(ln.startswith('VERIFIED') for ln in out_lines(r))


def conditional(r):
    return any(ln.startswith('CONDITIONAL-ON-CACHE') for ln in out_lines(r))


def last_line(r):
    ls = [ln for ln in out_lines(r) if ln.strip()]
    return ls[-1] if ls else ''


def brief(r, keep=('exit_code', 'elapsed_s')):
    """Compact record of a run for result files: exit code, last line, key lines."""
    key = [ln for ln in out_lines(r) if ln.startswith(('resume mode', '  rejected', 'top tasks', 'tasks DONE',
                                                        'TASK FAILED', 'CONDITIONAL-ON-CACHE:', 'VERIFIED:',
                                                        'PROVENANCE', 'NOT VERIFIED', 'MALFORMED',
                                                        'DATA CHECK', 'EXCEPTION', 'resumed'))]
    d = {k: r[k] for k in keep}
    d['key_lines'] = [ln if len(ln) <= 300 else ln[:300] + '...' for ln in key]
    d['last_line'] = last_line(r)
    err = [ln for ln in r['stderr'].splitlines() if ln.strip()]
    if err:
        d['stderr_last'] = err[-1]
    return d


def dump_json(path, obj):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(obj, indent=2) + '\n')
