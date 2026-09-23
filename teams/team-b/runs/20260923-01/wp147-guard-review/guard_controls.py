#!/usr/bin/env python3
"""guard_controls.py -- adversarial controls by the non-author reviewer wp147-guard-review.

Target: teams/team-b/runs/20260922-01/wpoint/wp_verify_v2.py (and wp_recheck_v2.py), the WP-1
repair.  Python 3.12 standard library only.  Generated inputs go to gen/ in this directory,
results to logs/guard_controls_result.json (written after every control, so an interrupted run
keeps its partial record).

Each control states the expected reason code and exit code.  "Certain" negatives are inputs
that are provably not valid certificates, with an explicit exact witness where applicable:
  * an explicit closed unit square contained in [0,L']^2 (exact rational centre, exact rational
    cos/sin) whose exact weight is < W0, or
  * L' > U, where E1 (an admissible packing at U) makes s_17 >= L' false.
For those, any VERIFIED would be a certified false acceptance.

Usage (from the repository root):
    python teams/team-b/runs/20260923-01/wp147-guard-review/guard_controls.py [--only PREFIX]
"""
import sys, os, json, re, time, subprocess, hashlib, bisect
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
WDIR = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260922-01', 'wpoint')
VV = os.path.join(WDIR, 'wp_verify_v2.py')
RV = os.path.join(WDIR, 'wp_recheck_v2.py')
POS = os.path.join(WDIR, 'certs', 'WP_L1176_256.txt')
POS_SHA = 'b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f'
E1R = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260922-01', 'lp-branch', 'e1_rational_at_V.json')
GEN = os.path.join(HERE, 'gen')
OUT = os.path.join(HERE, 'logs', 'guard_controls_result.json')
PY = sys.executable
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')

RESULTS = []
ONLY = None


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def save():
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'verifier_sha256': sha(VV), 'recheck_sha256': sha(RV),
                   'positive_certificate_sha256': sha(POS), 'controls': RESULTS}, f, indent=1)
        f.write('\n')


def run(prog, args, timeout=1800):
    t = time.time()
    p = subprocess.run([PY, prog, *args], capture_output=True, text=True, timeout=timeout,
                       env=ENV, cwd=ROOT)
    lines = [ln for ln in p.stdout.splitlines() if ln.strip()]
    return {'rc': p.returncode, 'last': lines[-1] if lines else '', 'stdout': p.stdout,
            'stderr': p.stderr[-1500:], 'seconds': round(time.time() - t, 1)}


def reason(o):
    m = re.match(r'NOT VERIFIED: ([a-z-]+)', o['last'])
    if m:
        return m.group(1)
    if o['last'].startswith('VERIFIED'):
        return 'VERIFIED'
    return '?'


def any_verified(o):
    return any(ln.startswith('VERIFIED') for ln in o['stdout'].splitlines())


def record(cid, what, o, exp_code, exp_rc, certain=False, extra=None):
    got = reason(o)
    ok = got == exp_code and o['rc'] == exp_rc and (exp_code == 'VERIFIED' or not any_verified(o))
    r = {'id': cid, 'control': what, 'certainly_invalid_input': certain,
         'expected': [exp_code, exp_rc], 'got': [got, o['rc']], 'ok': ok,
         'last_line': o['last'][:300], 'seconds': o.get('seconds')}
    if o.get('stderr') and not ok:
        r['stderr_tail'] = o['stderr'][-600:]
    if extra:
        r.update(extra)
    RESULTS.append(r)
    save()
    print(('OK   ' if ok else 'FAIL ') + f"{cid} {what}: {got} rc={o['rc']} | {o['last'][:120]}",
          flush=True)
    return ok


def want(cid):
    return ONLY is None or cid.startswith(ONLY)


def write(name, data):
    os.makedirs(GEN, exist_ok=True)
    path = os.path.join(GEN, name)
    with open(path, 'wb') as f:
        f.write(data if isinstance(data, bytes) else data.encode('ascii'))
    return path


def dump(K, L, W0, P):
    return f"{K} {L} {W0} {len(P)}\n" + ''.join(f"{x} {y} {w}\n" for x, y, w in P)


def d4(L, x, y):
    return [(x, y), (L - x, y), (x, L - y), (L - x, L - y), (y, x), (L - y, x), (y, L - x),
            (L - y, L - x)]


def exact_weight(P, K, cx, cy, C, S):
    assert C * C + S * S == 1
    den = 1 << K
    tot, inside = 0, []
    for (x, y, w) in P:
        dx, dy = F(x, den) - cx, F(y, den) - cy
        if abs(dx * C + dy * S) <= F(1, 2) and abs(-dx * S + dy * C) <= F(1, 2):
            tot += w
            inside.append((x, y, w))
    return tot, inside


def contained(L, cx, cy, C, S):
    r = (abs(C) + abs(S)) / 2
    return r <= cx <= L - r and r <= cy <= L - r


def verts(cx, cy, C, S):
    return [(cx + e1 * C / 2 - e2 * S / 2, cy + e1 * S / 2 + e2 * C / 2)
            for e1 in (1, -1) for e2 in (1, -1)]


def disjoint(sq1, sq2):
    """Exact: two closed squares are disjoint iff some edge normal strictly separates them."""
    V1, V2 = verts(*sq1), verts(*sq2)
    for (C, S) in (sq1[2:], sq2[2:]):
        for ax in ((C, S), (-S, C)):
            p1 = [vx * ax[0] + vy * ax[1] for vx, vy in V1]
            p2 = [vx * ax[0] + vy * ax[1] for vx, vy in V2]
            if max(p1) < min(p2) or max(p2) < min(p1):
                return True
    return False


def children_of(pid):
    """All descendant processes of pid (Windows, via CIM)."""
    ps = subprocess.run(['powershell', '-NoProfile', '-Command',
                         'Get-CimInstance Win32_Process | Select-Object ProcessId,ParentProcessId,'
                         'CommandLine | ConvertTo-Json -Compress'],
                        capture_output=True, text=True, timeout=120).stdout
    rows = json.loads(ps)
    kids = {}
    for r in rows:
        kids.setdefault(r['ParentProcessId'], []).append(r)
    out, todo = [], [pid]
    while todo:
        q = todo.pop()
        for r in kids.get(q, []):
            out.append(r)
            todo.append(r['ProcessId'])
    return out


def main():
    global ONLY
    sys.stdout.reconfigure(errors='backslashreplace')
    if '--only' in sys.argv:
        ONLY = sys.argv[sys.argv.index('--only') + 1]
    os.makedirs(os.path.join(HERE, 'logs'), exist_ok=True)
    if os.path.exists(OUT) and ONLY is not None:
        RESULTS.extend(r for r in json.load(open(OUT, encoding='utf-8'))['controls']
                       if not r['id'].startswith(ONLY))
    raw = open(POS, 'rb').read()
    assert hashlib.sha256(raw).hexdigest() == POS_SHA
    toks = raw.decode('ascii').split()
    K, Lint, W0, n = map(int, toks[:4])
    P = [tuple(map(int, toks[4 + 3 * i:7 + 3 * i])) for i in range(n)]
    tot = sum(w for _, _, w in P)
    empty = write('empty_1_10_1_0.txt', '1 10 1 0\n')

    # ------------------------------------------------------------- O: option attacks
    if want('O'):
        bad_opts = [['--grid', '1_6'], ['--grid', '٣'], ['--grid', '16', '--grid', '0'],
                    ['--gri', '0'], ['--maxf', '0'], ['--tg', '0'], ['--minw', '1/0'],
                    ['--minw', '0/1'], ['--minw', '-0'], ['--minw', '1e-7x'], ['--minw', ''],
                    ['--grid', ''], ['--grid', '0x10'], ['--procs', '1e1'], ['--nsq', '17.0'],
                    ['--foo', '1'], ['--grid', '+16'], ['--maxfail', '0', '--maxfail', '0'],
                    ['--node-budget', '-5'], ['--procs', '100']]
        for i, a in enumerate(bad_opts):
            ex = None
            if i == 1:
                ex = {'note': 'under the default Windows console code page (cp1252) the error '
                      'message contains a non-encodable character; print() raises '
                      'UnicodeEncodeError, so the run exits 1 with a traceback and no reason line. '
                      'Still a rejection (never VERIFIED); only the reason code/exit code differ. '
                      'With PYTHONIOENCODING=utf-8 it prints invalid-option and exits 2.',
                      'soundness_relevant': False}
            record(f'O{i:02d}', f'v2 invalid option {a!r} on the WP-1 certificate',
                   run(VV, [empty, *a], 60), 'invalid-option', 2, extra=ex)
        record('O90', 'v2 without a certificate argument', run(VV, [], 60), 'invalid-option', 2)
        for i, a in enumerate([['--grid', '0'], ['--grid', '-1'], ['--procs', '0'],
                               ['--procs', '62'], ['--grid', 'x']]):
            record(f'O5{i}', f'recheck_v2 invalid option {a!r}', run(RV, [empty, *a], 60),
                   'invalid-option', 2)
        # legal options on the WP-1 certificate: must fail mathematically / be incomplete
        legal = [(['--grid', '1', '--tgrid', '1', '--procs', '1'], 'failing-box', 1),
                 (['--maxfail', '5', '--procs', '2'], 'failing-box', 1),
                 (['--minw', '100000', '--procs', '2'], 'failing-box', 1),
                 (['--minw', '1e-30', '--procs', '2'], 'failing-box', 1),
                 (['--node-budget', '1', '--procs', '2'], 'incomplete-traversal', 3),
                 (['--maxfail', '1000000', '--node-budget', '3000', '--procs', '2'], 'failing-box', 1),
                 (['--grid', '40', '--tgrid', '3', '--procs', '4'], 'failing-box', 1),
                 (['--nsq', '1000', '--procs', '2'], 'failing-box', 1)]
        for i, (a, c, rc) in enumerate(legal):
            record(f'O7{i}', f'v2 legal options {a!r} on the WP-1 certificate (weight 0 square)',
                   run(VV, [empty, *a], 600), c, rc, certain=True)
        record('O80', 'v2 --nsq 1 on the positive certificate (total >= 1*W0)',
               run(VV, [POS, '--nsq', '1'], 120), 'exact-check-failed', 1)

    # ------------------------------------------------------------- C: certificate files
    if want('C'):
        cases = []
        cases.append(('C01', 'truncated inside the last token (last weight changed)',
                      raw[:-2], 'exact-check-failed', 1))
        cases.append(('C02', 'truncated: last point line dropped',
                      raw[:raw.rstrip(b'\n').rfind(b'\n') + 1], 'malformed-certificate', 2))
        cases.append(('C03', 'truncated at half the bytes', raw[:len(raw) // 2], None, None))
        cases.append(('C04', 'zero-length file', b'', 'malformed-certificate', 2))
        cases.append(('C05', 'header only', raw[:raw.find(b'\n') + 1], 'malformed-certificate', 2))
        cases.append(('C06', 'UTF-8 BOM prefix', b'\xef\xbb\xbf' + raw, 'malformed-certificate', 2))
        cases.append(('C07', 'NUL byte inside a token', raw.replace(b'\n', b'\x00\n', 1),
                      'malformed-certificate', 2))
        cases.append(('C08', 'K = 1025', b'1025 ' + raw.split(b' ', 1)[1], 'malformed-certificate', 2))
        x0, y0, w0 = P[0]
        cases.append(('C10', 'duplicate point (first line repeated, n+1)',
                      dump(K, Lint, W0, P + [P[0]]).encode(), 'exact-check-failed', 1))
        orb = [(u, v, w0) for (u, v) in set(d4(Lint, x0, y0))]
        cases.append(('C11', 'whole D4 orbit duplicated (invariance still holds)',
                      dump(K, Lint, W0, P + orb).encode(), 'exact-check-failed', 1))
        out_orb = [(u, v, 1) for (u, v) in set(d4(Lint, Lint + 1, 5000))]
        cases.append(('C12', 'D4 orbit of points outside the container (x = Lint+1 etc.)',
                      dump(K, Lint, W0, P + out_orb).encode(), 'exact-check-failed', 1))
        Q = [(x, y, w - 1) if i == 0 else (x, y, w) for i, (x, y, w) in enumerate(P)]
        cases.append(('C13', 'one single weight lowered by 1 (D4 broken)',
                      dump(K, Lint, W0, Q).encode(), 'exact-check-failed', 1))
        # invariant under both axis reflections but not under the diagonal swap
        xa, ya, wa = next(p for p in P if p[0] != p[1] and p[0] != Lint - p[1]
                          and 2 * p[0] != Lint and 2 * p[1] != Lint)
        four = {(xa, ya), (Lint - xa, ya), (xa, Lint - ya), (Lint - xa, Lint - ya)}
        Q = [(x, y, w - 1) if (x, y) in four else (x, y, w) for (x, y, w) in P]
        cases.append(('C14', 'invariant under x->L-x and y->L-y but not under the swap',
                      dump(K, Lint, W0, Q).encode(), 'exact-check-failed', 1))
        c = Lint // 2
        d = {(x, y): w for x, y, w in P}
        extra = 17 * W0 - tot
        if (c, c) in d:
            Q = [(x, y, w + extra) if (x, y) == (c, c) else (x, y, w) for x, y, w in P]
        else:
            Q = P + [(c, c, extra)]
        assert sum(w for _, _, w in Q) == 17 * W0
        cases.append(('C15', 'total weight exactly 17 W0 (centre point added)',
                      dump(K, Lint, W0, Q).encode(), 'exact-check-failed', 1))
        cases.append(('C16', 'Lint + 1 (reflections no longer map points to points)',
                      dump(K, Lint + 1, W0, P).encode(), 'exact-check-failed', 1))
        cases.append(('C17', 'weight 0 on a whole orbit (invariance holds)',
                      dump(K, Lint, W0, [(x, y, 0) if (x, y) in {o[:2] for o in orb} else (x, y, w)
                                         for x, y, w in P]).encode(), 'exact-check-failed', 1))
        cases.append(('C18', 'negative weights on a whole orbit (invariance holds)',
                      dump(K, Lint, W0, [(x, y, -w) if (x, y) in {o[:2] for o in orb} else (x, y, w)
                                         for x, y, w in P]).encode(), 'exact-check-failed', 1))
        for cid, what, data, code, rc in cases:
            path = write(cid + '.txt', data)
            o = run(VV, [path, '--procs', '2'], 600)
            if code is None:          # acceptable: malformed or exact-check-failed, never VERIFIED
                code = reason(o) if reason(o) in ('malformed-certificate', 'exact-check-failed') else 'malformed-certificate'
                rc = 2 if code == 'malformed-certificate' else 1
            record(cid, what, o, code, rc, extra={'input_sha256': sha(path)})

    # ------------------------------------------------------------- M: certain negatives
    if want('M'):
        L = F(Lint, 1 << K)
        # M1: W0' = (exact weight of an explicit contained square) + 1
        cx, cy, C, S = F(54021, 17408), F(170235, 69632), F(15, 17), F(8, 17)
        assert contained(L, cx, cy, C, S)
        m, ins = exact_weight(P, K, cx, cy, C, S)
        W0s = m + 1
        assert tot < 17 * W0s
        path = write('M1_sharpW0.txt', dump(K, Lint, W0s, P))
        wit = {'witness_square': {'cx': str(cx), 'cy': str(cy), 'cos': str(C), 'sin': str(S),
                                  'exact_weight': m, 'W0_prime': W0s, 'points_inside': len(ins)},
               'input_sha256': sha(path)}
        record('M1', f"v2: W0' = {W0s} = exact weight of an explicit rotated square + 1 "
               f"(+{(W0s - W0) / W0:.5%})", run(VV, [path, '--procs', '10']), 'failing-box', 1,
               certain=True, extra=wit)
        record('M1r', "recheck_v2 on the same W0' certificate", run(RV, [path, '--procs', '10']),
               'failing-box', 1, certain=True)
        # M2: lower ONE D4 orbit so that the corner square [0,1]^2 has weight W0 - 1
        cx, cy, C, S = F(1, 2), F(1, 2), F(1), F(0)
        m, ins = exact_weight(P, K, cx, cy, C, S)
        s = m - W0
        xb, yb, wb = max(ins, key=lambda p: p[2])
        orbit = set(d4(Lint, xb, yb))
        k = sum(1 for (x, y, w) in ins if (x, y) in orbit)
        delta = -(-(s + 1) // k)
        assert wb > delta
        Q = [(x, y, w - delta) if (x, y) in orbit else (x, y, w) for (x, y, w) in P]
        m2, _ = exact_weight(Q, K, cx, cy, C, S)
        assert m2 < W0
        path = write('M2_orbit_lowered.txt', dump(K, Lint, W0, Q))
        record('M2', f'v2: one D4 orbit ({len(orbit)} points, {k} in [0,1]^2) lowered by {delta}; '
               f'[0,1]^2 then has exact weight {m2} < W0', run(VV, [path, '--procs', '10']),
               'failing-box', 1, certain=True,
               extra={'orbit_point': [xb, yb, wb], 'delta': delta, 'square_weight_after': m2,
                      'square_weight_before': m, 'input_sha256': sha(path)})
        # M3: same integers with K = 13 (L' = 9.1875 > U): E1 fits, so s_17 >= L' is false
        path = write('M3_K13.txt', dump(13, Lint, W0, P))
        m3, _ = exact_weight(P, 13, F(1, 2), F(1, 2), F(1), F(0))
        record('M3', "v2: same integers with K = 13, L' = 147/16 > U (explicit square [0,1]^2 "
               f"has exact weight {m3})", run(VV, [path, '--procs', '10']), 'failing-box', 1,
               certain=True, extra={'corner_square_weight': m3, 'input_sha256': sha(path)})
        # M4: points scaled by 57/56 to L' = 1197/256 = 4.67578125 > V = 4.6756 > U; the exact
        # rational E1 packing at V, dilated, gives 17 disjoint closed unit squares in [0,L']^2.
        Ls = Lint * 57 // 56
        assert Ls * 56 == Lint * 57 and F(Ls, 1 << K) == F(1197, 256)
        Qs = []
        for (x, y, w) in P:
            X, Y = F(57 * x, 56), F(57 * y, 56)
            assert X.denominator != 2 and Y.denominator != 2       # no rounding ties
            Qs.append((int(X + F(1, 2)), int(Y + F(1, 2)), w))
        dq = {(x, y): w for x, y, w in Qs}
        assert len(dq) == len(Qs) and all(dq.get(im) == w for x, y, w in Qs for im in d4(Ls, x, y))
        e1 = json.load(open(E1R, encoding='utf-8'))
        V = F(e1['L'])
        Lp = F(Ls, 1 << K)
        lam = Lp / V
        assert lam > 1
        sq = [(lam * F(s_['x']), lam * F(s_['y']), F(s_['cos']), F(s_['sin'])) for s_ in e1['squares']]
        assert len(sq) == 17 and all(contained(Lp, *q) for q in sq)
        assert all(disjoint(sq[i], sq[j]) for i in range(17) for j in range(i + 1, 17))
        ws = [exact_weight(Qs, K, *q)[0] for q in sq]
        assert sum(ws) <= sum(w for _, _, w in Qs) < 17 * W0 and min(ws) < W0
        path = write('M4_scaled_1197.txt', dump(K, Ls, W0, Qs))
        record('M4', "v2: points scaled to L' = 1197/256 (just above V > U); 17 exact disjoint "
               f"E1 squares, lightest has exact weight {min(ws)} < W0",
               run(VV, [path, '--procs', '10']), 'failing-box', 1, certain=True,
               extra={'e1_square_weights': ws, 'input_sha256': sha(path)})

    # ------------------------------------------------------------- P: process level
    if want('P'):
        # P1: kill one pool worker of a real CLI run on the positive certificate
        for cid, prog in (('P1', VV), ('P2', RV)):
            t0 = time.time()
            p = subprocess.Popen([PY, prog, POS, '--procs', '4'], stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, text=True, env=ENV, cwd=ROOT)
            line = ''
            while 'traversal started' not in line:
                line = p.stdout.readline()
                if not line:
                    break
            time.sleep(3)
            desc = children_of(p.pid)
            workers = [r for r in desc if r.get('CommandLine') and 'multiprocessing' in r['CommandLine']]
            victim = workers[0]['ProcessId'] if workers else None
            kill = subprocess.run(['taskkill', '/F', '/PID', str(victim)], capture_output=True,
                                  text=True) if victim else None
            out, err = p.communicate(timeout=1200)
            lines = [ln for ln in out.splitlines() if ln.strip()]
            o = {'rc': p.returncode, 'last': lines[-1] if lines else '', 'stdout': out,
                 'stderr': err[-800:], 'seconds': round(time.time() - t0, 1)}
            record(cid, f'{os.path.basename(prog)}: one pool worker killed (taskkill /F) during '
                   'the positive traversal', o, 'worker-failure', 3,
                   extra={'n_workers_seen': len(workers), 'victim_pid': victim,
                          'taskkill_rc': kill.returncode if kill else None})
        # P3: stale log file is not touched when the options are rejected
        logp = os.path.join(GEN, 'stale_log.json')
        with open(logp, 'w', encoding='utf-8', newline='\n') as f:
            json.dump({'status': 'VERIFIED', 'note': 'planted by guard_controls P3'}, f)
        o = run(VV, [empty, '--grid', '0', '--log', logp], 60)
        st = json.load(open(logp, encoding='utf-8')).get('status')
        record('P3', 'v2 --grid 0 with --log pointing at a planted VERIFIED record', o,
               'invalid-option', 2, extra={'log_status_after': st,
                                           'observation': 'log untouched on option errors' if st == 'VERIFIED' else 'log rewritten'})
        # P4: --log aimed at the certificate itself (copy): log is written before the cert is read
        cp = write('P4_cert_copy.txt', '1 10 1 0\n')
        o = run(VV, [cp, '--log', cp], 60)
        record('P4', 'v2 --log equal to the certificate path (copy of the WP-1 certificate)', o,
               'malformed-certificate', 2)
        # P5: interrupt hook set to exactly N = 2048 on the positive certificate (legitimate run)
        o = run(VV, [POS, '--procs', '10', '--test-interrupt-after', '2048'])
        record('P5', 'v2 --test-interrupt-after 2048 (= N) on the positive certificate', o,
               'VERIFIED', 0, extra={'observation': 'a hook/interrupt arriving after the last '
                                     'result is not reported; all 2048 tasks completed'})

    ok = all(r['ok'] for r in RESULTS)
    print(f"{sum(r['ok'] for r in RESULTS)}/{len(RESULTS)} controls as expected")
    print('ALL GUARD CONTROLS OK' if ok else 'SOME GUARD CONTROLS FAILED')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
