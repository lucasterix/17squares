#!/usr/bin/env python3
"""negative_controls.py -- negative controls for wp_adv_check.py (wp147-adv audit).

Deterministic.  Builds modified certificates from the FROZEN 147/32 certificate into
controls/, runs the independent checker on each (subprocess), and records the outcome.

Mathematical controls (D4 invariance kept, so the data checks pass and the continuum
traversal itself must fail); for each failure an explicit exact witness is extracted:
a closed unit square S(c, 2 atan t) contained in [0,L']^2 whose exact weight is < W0.
  N1  W0 raised by 0.5 %                          (total still < 17 W0)
  N2  one D4 orbit (8 heaviest points) lowered to half weight
  N3  one D4 orbit moved by 1/4 in x (orbit re-generated, still D4-invariant)
  N4  L' increased: Lint + 2*256, all points shifted by 256 (L' = 4.625)
  (I1 L' increased minimally, Lint + 2 / shift 1, is recorded as INFORMATIONAL only: it is
   not a failing control, and no larger-L claim is made; run with --only I1_...)
Data controls (must be rejected before traversal):
  D1  one weight lowered by 1 (single point)      -> invariance fails
  D2  one point moved by 64 units (single point)  -> invariance fails
  D3  malformed: header n too large / trailing token / negative token / non-integer
Coverage / option controls:
  C1  --max-tasks 100 (truncated traversal)       -> exit 3
  C2  --grid 0, --grid -1, --tgrid 0, --procs 0, --procs 9, --maxdepth 0 -> exit 2
  C3  --fault-task 7 (a task raises)              -> exit 1
  C4  empty task list (import harness, make_tasks patched to return []) -> not verified
Mutation controls (source mutants of the checker in a temp dir, run on the VALID cert):
  M1  gap between bisection children              -> must fail (children volume check)
  M2  second child never pushed                   -> must fail (task volume balance)
  M3  task loop stops after 1000 nodes            -> must fail (stack/volume)
  M4  children inherit counted points (double counting), run on N1:
      expected FALSE ACCEPTANCE -> shows N1 detects double counting (a math-only bug)
  M5  main loop drops the first task silently     -> must fail (task accounting)
  M6  second child silently not pushed (children volume check still passes)
                                                  -> must fail (end-of-task volume balance)
Usage: python negative_controls.py [--only NAME,...]
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
CERT = os.path.join(ROOT, 'research', 'master', 'wp-review-20260923', 'inputs', 'WP_L1176_256.txt')
CHECKER = os.path.join(HERE, 'wp_adv_check.py')
CDIR = os.path.join(HERE, 'controls')
sys.path.insert(0, HERE)
import wp_adv_check as chk   # noqa: E402  (own code; only parse_cert and constants are used here)


def load():
    return chk.parse_cert(open(CERT, 'rb').read())


def write_cert(name, K, Lint, W0, pts, raw_lines=None):
    path = os.path.join(CDIR, name + '.txt')
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        if raw_lines is not None:
            f.write('\n'.join(raw_lines) + '\n')
        else:
            f.write(f'{K} {Lint} {W0} {len(pts)}\n')
            for (X, Y, w) in pts:
                f.write(f'{X} {Y} {w}\n')
    return path


def orbit(X, Y, Lint):
    s = set()
    for (a, b) in ((X, Y), (Y, X)):
        for (c, d) in ((a, b), (Lint - a, b), (a, Lint - b), (Lint - a, Lint - b)):
            s.add((c, d))
    return s


def member(px, py, cx, cy, t):
    den = 1 + t * t
    cs = (1 - t * t) / den
    sn = 2 * t / den
    dx, dy = px - cx, py - cy
    return abs(dx * cs + dy * sn) <= F(1, 2) and abs(-dx * sn + dy * cs) <= F(1, 2)


def exact_weight(cert_path, cx, cy, t):
    K, Lint, W0, pts = chk.parse_cert(open(cert_path, 'rb').read())
    sc = 1 << K
    L = F(Lint, sc)
    den = 1 + t * t
    r = ((1 - t * t) + 2 * t) / (2 * den)          # half-extent of the square, 0 <= t < 1
    contained = r <= cx <= L - r and r <= cy <= L - r and 0 <= t < 1
    wsum = sum(w for (X, Y, w) in pts if member(F(X, sc), F(Y, sc), cx, cy, t))
    return contained, wsum, W0


def witness_from_fail(cert_path, fail, S, T):
    """fail = [kind, cx0, x1, cy0, y1, s0, s1, tot] (strings).  Search the failing box for an
    exact contained square with weight < W0 (centre, corners, a few interior points)."""
    kind = fail[0]
    x0, x1, y0, y1, s0, s1 = (int(v) for v in fail[1:7])
    sc, tc = 1 << S, 1 << T
    cands = []
    for fx in (F(1, 2), F(0), F(1), F(1, 4), F(3, 4)):
        for fy in (F(1, 2), F(0), F(1), F(1, 4), F(3, 4)):
            for ft in (F(1, 2), F(0), F(1)):
                cands.append((F(x0, sc) + fx * F(x1 - x0, sc), F(y0, sc) + fy * F(y1 - y0, sc),
                              F(s0, tc) + ft * F(s1 - s0, tc)))
    for (cx0, cy0, t) in cands:
        # project onto the contained set: c >= r(t) (the clipped box may contain only
        # placements with c slightly below r(t) because of the dyadic floor)
        r = ((1 - t * t) + 2 * t) / (2 * (1 + t * t))
        cx, cy = max(cx0, r), max(cy0, r)
        contained, wsum, W0 = exact_weight(cert_path, cx, cy, t)
        if contained and wsum < W0:
            return {'kind': kind, 'centre': [str(cx), str(cy)], 't': str(t),
                    'theta_note': 'theta = 2*atan(t)', 'contained': True,
                    'weight': wsum, 'W0': W0, 'deficit': W0 - wsum}
    return {'kind': kind, 'witness': None, 'box': fail}


def run_checker(cert, extra=(), checker=CHECKER, jname=None, timeout=3600):
    jpath = os.path.join(CDIR, (jname or 'tmp') + '.json')
    if os.path.exists(jpath):
        os.remove(jpath)
    t0 = time.time()
    p = subprocess.run([sys.executable, checker, cert, '--json', jpath, *extra],
                       capture_output=True, text=True, timeout=timeout)
    el = round(time.time() - t0, 1)
    js = json.load(open(jpath)) if os.path.exists(jpath) else None
    last = [ln for ln in p.stdout.strip().split('\n') if ln][-1:] if p.stdout.strip() else []
    err = [ln for ln in p.stderr.strip().split('\n') if ln][-1:] if p.stderr.strip() else []
    return {'returncode': p.returncode, 'verified': p.returncode == 0 and 'VERIFIED (exit 0' in p.stdout,
            'last_stdout': last, 'last_stderr': err, 'elapsed_s': el, 'summary': js}


def build_math_controls():
    K, Lint, W0, pts = load()
    out = {}
    # N1: W0 raised by 0.5 %
    W1 = W0 + W0 // 200
    out['N1_W0_raised'] = write_cert('N1_W0_raised', K, Lint, W1, pts)
    # N2: heaviest orbit lowered to half
    rep = max(pts, key=lambda p: (p[2], -p[0], -p[1]))
    orb = orbit(rep[0], rep[1], Lint)
    pts2 = [(X, Y, (w // 2 if (X, Y) in orb else w)) for (X, Y, w) in pts]
    out['N2_orbit_lowered'] = write_cert('N2_orbit_lowered', K, Lint, W0, pts2)
    # N3: heaviest orbit moved by 1/4 in x of the representative (orbit regenerated)
    dX = 1 << (K - 2)
    newrep = (rep[0] + dX, rep[1])
    norb = orbit(newrep[0], newrep[1], Lint)
    keep = [(X, Y, w) for (X, Y, w) in pts if (X, Y) not in orb]
    occupied = {(X, Y) for (X, Y, _) in keep}
    assert not (norb & occupied), 'moved orbit collides with existing points'
    pts3 = keep + [(X, Y, rep[2]) for (X, Y) in sorted(norb)]
    out['N3_orbit_moved'] = write_cert('N3_orbit_moved', K, Lint, W0, pts3)
    # N4: L' = 4.625 (Lint + 512), points shifted by 256
    out['N4_L_increased_4.625'] = write_cert('N4_L_increased_4.625', K, Lint + 512, W0,
                                             [(X + 256, Y + 256, w) for (X, Y, w) in pts])
    return out, rep


def build_informational():
    """Not a negative control: a minimal enlargement (Lint + 2, shift 1).  Recorded only
    because it was tried as a control and did NOT fail (the certificate has slack); no
    claim about a larger side is made or pursued in this audit."""
    K, Lint, W0, pts = load()
    return {'I1_L_increased_min_informational':
            write_cert('I1_L_increased_min_informational', K, Lint + 2, W0,
                       [(X + 1, Y + 1, w) for (X, Y, w) in pts])}


def build_data_controls():
    K, Lint, W0, pts = load()
    out = {}
    p0 = list(pts)
    X, Y, w = p0[0]
    p0[0] = (X, Y, w - 1)
    out['D1_single_weight_lowered'] = write_cert('D1_single_weight_lowered', K, Lint, W0, p0)
    p1 = list(pts)
    p1[0] = (X + 64, Y, w)
    out['D2_single_point_moved'] = write_cert('D2_single_point_moved', K, Lint, W0, p1)
    lines = [f'{K} {Lint} {W0} {len(pts)}'] + [f'{a} {b} {c}' for (a, b, c) in pts]
    out['D3a_n_too_large'] = write_cert('D3a_n_too_large', 0, 0, 0, [],
                                        raw_lines=[f'{K} {Lint} {W0} {len(pts) + 1}'] + lines[1:])
    out['D3b_trailing_token'] = write_cert('D3b_trailing_token', 0, 0, 0, [], raw_lines=lines + ['7'])
    out['D3c_negative_token'] = write_cert('D3c_negative_token', 0, 0, 0, [],
                                           raw_lines=[lines[0]] + ['-' + lines[1]] + lines[2:])
    out['D3d_noninteger'] = write_cert('D3d_noninteger', 0, 0, 0, [],
                                       raw_lines=[lines[0]] + [lines[1] + '.5'] + lines[2:])
    out['D3e_total_too_big'] = write_cert('D3e_total_too_big', K, Lint, (sum(w for *_, w in pts)) // 17, pts)
    return out


MUTANTS = {
    'M1_child_gap': ("kids = ((cx0, m, cy0, y1, s0, s1), (m, x1, cy0, y1, s0, s1))",
                     "kids = ((cx0, m - 1, cy0, y1, s0, s1), (m, x1, cy0, y1, s0, s1))"),
    'M2_drop_second_child': ("            stack.append((a, b, c, d, e, f, und, tot, depth + 1))",
                             "            stack.append((a, b, c, d, e, f, und, tot, depth + 1))\n            break"),
    'M3_stop_after_1000_nodes': ("        nodes += 1\n", "        nodes += 1\n        if nodes > 1000:\n            break\n"),
    'M4_double_count': ("            stack.append((a, b, c, d, e, f, und, tot, depth + 1))",
                        "            stack.append((a, b, c, d, e, f, cand, tot, depth + 1))"),
    'M6_silent_child_drop': ("            stack.append((a, b, c, d, e, f, und, tot, depth + 1))",
                             "            if (a, b, c, d, e, f) != kids[1]:\n"
                             "                stack.append((a, b, c, d, e, f, und, tot, depth + 1))"),
    'M5_drop_first_task': ("    if a.max_tasks is not None:\n        todo = todo[:a.max_tasks]",
                           "    if a.max_tasks is not None:\n        todo = todo[:a.max_tasks]\n    todo = todo[1:]"),
}


def make_mutant(tmpdir, name):
    src = open(CHECKER, encoding='utf-8').read()
    old, new = MUTANTS[name]
    assert src.count(old) == 1, name
    path = os.path.join(tmpdir, f'{name}.py')
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(src.replace(old, new))
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', default=None)
    a = ap.parse_args()
    only = set(a.only.split(',')) if a.only else None
    os.makedirs(CDIR, exist_ok=True)
    K, Lint, W0, pts = load()
    S, T = K + chk.EXX, chk.TM_LOG + chk.EXT
    res_path = os.path.join(CDIR, 'controls_result.json')
    results = json.load(open(res_path)) if os.path.exists(res_path) else {}

    def want(name):
        return only is None or name in only

    def save():
        with open(res_path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps(results, indent=2) + '\n')

    math_c, rep = build_math_controls()
    for name, path in math_c.items():
        if not want(name):
            continue
        r = run_checker(path, ['--procs', '8', '--maxdepth', '80'], jname=name)
        fail = None
        if r['summary'] and r['summary'].get('failed_tasks'):
            fail = r['summary']['failed_tasks'][0].get('fail')
        r['witness'] = witness_from_fail(path, fail, S, T) if fail else None
        r['expected'] = 'NOT VERIFIED by traversal failure, with exact witness square of weight < W0'
        r['pass'] = (not r['verified']) and r['returncode'] == 1 and bool(r['witness']) \
            and r['witness'].get('contained') is True
        results[name] = r
        print(name, 'rc', r['returncode'], 'witness' if r['pass'] else 'NO-WITNESS', r['last_stdout'], flush=True)
        save()

    for name, path in build_informational().items():
        if only is None or name not in only:
            continue
        r = run_checker(path, ['--procs', '8'], jname=name)
        r['expected'] = 'informational only (not a negative control; no larger-L claim)'
        r['pass'] = None
        results[name] = r
        print(name, 'rc', r['returncode'], r['last_stdout'], flush=True)
        save()

    data_c = build_data_controls()
    for name, path in data_c.items():
        if not want(name):
            continue
        r = run_checker(path, ['--procs', '2'], jname=name)
        r['expected'] = 'rejected before traversal (exit 1 data check or exit 2 malformed)'
        r['pass'] = (not r['verified']) and r['returncode'] in (1, 2) and \
            (r['summary'] is None or r['summary'].get('tasks_done') in (None, 0))
        results[name] = r
        print(name, 'rc', r['returncode'], r['last_stdout'], flush=True)
        save()

    opt_cases = {
        'C1_max_tasks_100': (['--procs', '8', '--max-tasks', '100'], 3),
        'C2a_grid_0': (['--grid', '0'], 2), 'C2b_grid_-1': (['--grid', '-1'], 2),
        'C2c_tgrid_0': (['--tgrid', '0'], 2), 'C2d_procs_0': (['--procs', '0'], 2),
        'C2e_procs_9': (['--procs', '9'], 2), 'C2f_maxdepth_0': (['--maxdepth', '0'], 2),
        'C2g_grid_float': (['--grid', '1.5'], 2),
        'C3_fault_task_7': (['--procs', '4', '--fault-task', '7'], 1),
    }
    for name, (extra, code) in opt_cases.items():
        if not want(name):
            continue
        r = run_checker(CERT, extra, jname=name)
        r['expected'] = f'NOT VERIFIED with exit code {code}'
        r['pass'] = (not r['verified']) and r['returncode'] == code
        results[name] = r
        print(name, 'rc', r['returncode'], r['last_stdout'] or r['last_stderr'], flush=True)
        save()

    if want('C4_empty_task_list'):
        code = ("import sys; sys.path.insert(0, %r); import wp_adv_check as c\n"
                "orig = c.make_tasks\n"
                "def empty(*a, **k):\n    t, H, TMS, ok = orig(*a, **k)\n    return [], H, TMS, ok\n"
                "c.make_tasks = empty\n"
                "sys.exit(c.main([%r, '--procs', '1']))\n") % (HERE, CERT)
        p = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True, timeout=600)
        results['C4_empty_task_list'] = {'returncode': p.returncode,
                                         'last_stdout': p.stdout.strip().split('\n')[-1:],
                                         'expected': 'NOT VERIFIED (empty or invalid grid), exit 1',
                                         'pass': p.returncode == 1 and 'VERIFIED (exit 0' not in p.stdout}
        print('C4_empty_task_list rc', p.returncode, p.stdout.strip().split('\n')[-1:], flush=True)
        save()

    with tempfile.TemporaryDirectory(prefix='wp147adv-mut-') as tmp:
        # mutants import nothing from HERE; they are self-contained copies
        for name in MUTANTS:
            if not want(name):
                continue
            mpath = make_mutant(tmp, name)
            if name == 'M4_double_count':
                r = run_checker(math_c['N1_W0_raised'], ['--procs', '8'], checker=mpath, jname=name)
                r['expected'] = ('FALSE ACCEPTANCE of N1 (mutant double-counts); demonstrates that N1 '
                                 'catches a mathematical bug that no accounting check sees')
                r['pass'] = r['verified']
            else:
                r = run_checker(CERT, ['--procs', '8'], checker=mpath, jname=name)
                r['expected'] = 'NOT VERIFIED (accounting detects the coverage bug)'
                r['pass'] = (not r['verified']) and r['returncode'] in (1, 3)
            results[name] = r
            print(name, 'rc', r['returncode'], r['last_stdout'], flush=True)
            save()

    ctl = {k: v for k, v in results.items() if v.get('pass') is not None}
    allpass = all(v.get('pass') for v in ctl.values())
    print('NEGATIVE CONTROLS:', 'ALL AS EXPECTED' if allpass else 'SOME UNEXPECTED',
          f'({sum(1 for v in ctl.values() if v.get("pass"))}/{len(ctl)})')
    return 0 if allpass else 1


if __name__ == '__main__':
    sys.exit(main())
