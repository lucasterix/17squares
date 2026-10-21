#!/usr/bin/env python3
"""Item 2 (wp1-repaired-check): WP-1 guards of Team B's repaired verifier wp_verify_v2.py.

Own harness (Team A).  The producer is the OBJECT UNDER ATTACK: it is executed only on a
sha256-checked copy extracted from 65d74da into ./object_under_attack/.  Its outputs are
information about the program, never evidence for the 147/32 certificate.

ACCEPT := exit code 0 AND a stdout line starting with 'VERIFIED'.
A row 'must reject' conforms iff NOT ACCEPT and the exit code is nonzero.
A row 'must accept' conforms iff ACCEPT.
A row 'info' is recorded (its mathematical status is argued in REPORT.md).

Section A: the nine WP-1 false-acceptance cases found by Team A (run 02).
Section B: own fuzzing of options.  Section C: own fuzzing of certificates.
Section D: exit-0-without-VERIFIED probes (help), log-file state.

Mathematical status of the tiny certificates (L' = Lint/2^K):
  tiny_true  "2 6 1 1 / 3 3 1": L'=3/2, point (3/4,3/4), W0=1. TRUE: a closed unit square in
             [0,3/2]^2 has centre c in [1/2,1]^2 (containment of the inscribed disc's centre
             requires c_i >= 1/2 and c_i <= 1), so |c-p|_inf <= 1/4, |c-p|_2 <= sqrt2/4 < 1/2,
             and the inscribed disc of radius 1/2 contains p.
  tiny_true_w17 "2 6 1 1 / 3 3 16": TRUE (weight 16 >= W0 = 1, total 16 < 17).
  tot_eq     "2 6 1 1 / 3 3 17": total 17 = 17 W0, violates (b): must be rejected.
  empty5     "1 10 1 0": L'=5, no points: FALSE ([0,1]^2 has weight 0 < 1); the printed
             conclusion s_17 >= 5 also contradicts E1 (actual packing at U < 5).
  tiny_false "2 12 1 1 / 6 6 1": L'=3, point (3/2,3/2): FALSE ([0,1]^2 misses it).
  tiny_heavy "2 6 2 1 / 3 3 1": W0=2 > every square's weight 1: FALSE.
  L1         "0 1 1 0": L'=1: FALSE ([0,1]^2 weight 0).
  n0_L32     "1 3 1 0": L'=3/2, no points: FALSE.
Replay (worktree root, <= 2 processes):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/wp1-repaired-check/v2_cli_attack.py
Expected final line: v2 CLI attack: <rows> rows, nonconforming 0
"""
import hashlib, json, os, signal, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
PY = '/opt/homebrew/bin/python3'
V2_SHA = '67d20201549a0e4d6aa48c2908c87d029b149b91eef8fc05caa2e73aba18f068'
SRC = 'teams/team-b/runs/20260922-01/wpoint/wp_verify_v2.py'
OBJ = os.path.join(HERE, 'object_under_attack')
CDIR = os.path.join(HERE, 'controls')

CERTS = {
    'tiny_true': b'2 6 1 1\n3 3 1\n',
    'empty5': b'1 10 1 0\n',
    'tiny_false': b'2 12 1 1\n6 6 1\n',
    'tiny_heavy': b'2 6 2 1\n3 3 1\n',
    'neg_W0': b'1 10 -1 0\n',
    'neg_W0_pt': b'2 12 -100 1\n6 6 1\n',
    'L1': b'0 1 1 0\n',
    'n0_L32': b'1 3 1 0\n',
    'tot_eq': b'2 6 1 1\n3 3 17\n',          # total 17 = 17*W0: boundary, must fail (b)
    'tiny_true_w17': b'2 6 1 1\n3 3 16\n',    # TRUE: weight 16 >= 1, total 16 < 17
    # grammar attacks
    'plus_tok': b'2 6 1 1\n+3 3 1\n',
    'dec_tok': b'2 6 1 1\n3.0 3 1\n',
    'exp_tok': b'2 6 1 1\n3e0 3 1\n',
    'hex_tok': b'2 6 1 1\n0x3 3 1\n',
    'under_tok': b'2 6 1 1\n3 3 1_0\n',
    'nonascii': '2 6 1 1\n٣ 3 1\n'.encode('utf-8'),
    'bom': b'\xef\xbb\xbf2 6 1 1\n3 3 1\n',
    'nul': b'2 6 1 1\n3 3 1\x00\n',
    'empty_file': b'',
    'ws_only': b'  \n\t\n',
    'three_tok': b'2 6 1\n',
    'extra_tok': b'2 6 1 1\n3 3 1 7\n',
    'missing_tok': b'2 6 1 1\n3 3\n',
    'neg_K': b'-1 10 1 0\n',
    'big_K': b'1025 10 1 0\n',
    'zero_Lint': b'0 0 1 0\n',
    'neg_Lint': b'1 -10 1 0\n',
    'zero_W0': b'2 6 0 1\n3 3 1\n',
    'neg_n': b'1 10 1 -1\n',
    'zero_w': b'2 6 1 2\n3 3 1\n0 0 0\n',
    'neg_w': b'2 6 1 1\n3 3 -1\n',
    'outside': b'2 6 1 1\n7 3 1\n',
    'dup_pt': b'2 6 1 2\n3 3 1\n3 3 1\n',
    'asym': b'2 6 1 1\n2 3 1\n',
    'huge_int': ('2 6 1 1\n3 3 ' + '1' * 5000 + '\n').encode(),
    'crlf_true': b'2 6 1 1\r\n3 3 1\r\n',
    'fs_sep_true': b'2\x1c6\x1d1\x1e1\x1f3\x0b3\x0c1\n',
    'oneline_true': b'2 6 1 1 3 3 1',
}

R, A, I = 'reject', 'accept', 'info'
CASES = [
    # ---- Section A: the nine Team A WP-1 cases (run 02), plus the 10th variant of resolver f1
    ('A1 master WP-1 grid 0', 'empty5', ['--grid', '0'], R),
    ('A2 master WP-1 grid -1', 'empty5', ['--grid', '-1'], R),
    ('A3 master WP-1 tgrid 0', 'empty5', ['--tgrid', '0'], R),
    ('A4 master WP-1 maxfail 0', 'empty5', ['--maxfail', '0'], R),
    ('A5 tgrid -1', 'empty5', ['--tgrid', '-1'], R),
    ('A6 maxfail -1', 'empty5', ['--maxfail', '-1'], R),
    ('A7 maxfail 0 on non-empty false cert', 'tiny_false', ['--maxfail', '0'], R),
    ('A8 nsq -1 with W0 -1 (empty)', 'neg_W0', ['--nsq', '-1'], R),
    ('A9 nsq -1 with W0 -100 (1 point)', 'neg_W0_pt', ['--nsq', '-1'], R),
    ('A10 (f1 variant) grid 0 on tiny_false', 'tiny_false', ['--grid', '0'], R),
    # ---- positive controls
    ('P1 tiny_true defaults', 'tiny_true', [], A),
    ('P2 tiny_true grid 1 tgrid 1', 'tiny_true', ['--grid', '1', '--tgrid', '1'], A),
    ('P3 tiny_true_w17 (weight 16)', 'tiny_true_w17', [], A),
    ('P4 tiny_true CRLF', 'crlf_true', [], A),
    ('P5 tiny_true one line', 'oneline_true', [], A),
    ('P6 tiny_true FS/GS/RS/US/VT/FF separators', 'fs_sep_true', [], I),
    ('P7 tiny_true node-budget 1', 'tiny_true', ['--node-budget', '1'], I),
    # ---- false certificates with defaults
    ('F1 empty5 defaults', 'empty5', [], R),
    ('F2 tiny_false defaults', 'tiny_false', [], R),
    ('F3 tiny_heavy defaults', 'tiny_heavy', [], R),
    ('F4 L=1 no points', 'L1', [], R),
    ('F5 L=3/2 no points', 'n0_L32', [], R),
    ('F6 total == 17 W0', 'tot_eq', [], R),
    ('F7 tiny_false maxfail 2', 'tiny_false', ['--maxfail', '2'], R),
    ('F8 tiny_false maxfail 10^9', 'tiny_false', ['--maxfail', '1000000000'], R),
    ('F9 tiny_false grid 1 tgrid 1', 'tiny_false', ['--grid', '1', '--tgrid', '1'], R),
    ('F10 tiny_false grid 64 tgrid 1', 'tiny_false', ['--grid', '64', '--tgrid', '1'], R),
    ('F11 tiny_false minw 1e9 (give-up everywhere)', 'tiny_false', ['--minw', '1e9'], R),
    ('F12 tiny_false minw 1e-400', 'tiny_false', ['--minw', '1e-400'], R),
    ('F13 empty5 node-budget 1', 'empty5', ['--node-budget', '1'], R),
    ('F14 tiny_false test-interrupt-after 1', 'tiny_false', ['--test-interrupt-after', '1'], R),
    ('F15 tiny_true test-interrupt-after 1', 'tiny_true', ['--test-interrupt-after', '1'], R),
    # ---- Section B: option fuzzing
    ('B1 grid 1e3', 'empty5', ['--grid', '1e3'], R),
    ('B2 grid 0x10', 'empty5', ['--grid', '0x10'], R),
    ('B3 grid +0', 'empty5', ['--grid', '+0'], R),
    ('B4 grid -0', 'empty5', ['--grid', '-0'], R),
    ('B5 grid 00', 'empty5', ['--grid', '00'], R),
    ('B6 grid fullwidth 16', 'tiny_false', ['--grid', '１６'], R),
    ('B7 grid arabic-indic 0', 'empty5', ['--grid', '٠'], R),
    ('B8 grid 1_6', 'tiny_false', ['--grid', '1_6'], R),
    ('B9 grid=0 form', 'empty5', ['--grid=0'], R),
    ('B10 grid 16 then grid 0', 'empty5', ['--grid', '16', '--grid', '0'], R),
    ('B11 abbrev --gr 0', 'empty5', ['--gr', '0'], R),
    ('B12 abbrev --maxf 0', 'empty5', ['--maxf', '0'], R),
    ('B13 abbrev --tg 0', 'empty5', ['--tg', '0'], R),
    ('B14 ambiguous --n 0', 'empty5', ['--n', '0'], R),
    ('B15 grid " 0 "', 'empty5', ['--grid', ' 0 '], R),
    ('B16 grid 2.0', 'empty5', ['--grid', '2.0'], R),
    ('B17 tgrid 0 on tiny_false', 'tiny_false', ['--tgrid', '0'], R),
    ('B18 maxfail 0 on tiny_heavy', 'tiny_heavy', ['--maxfail', '0'], R),
    ('B19 nsq 0', 'empty5', ['--nsq', '0'], R),
    ('B20 nsq -1 on tiny_false', 'tiny_false', ['--nsq', '-1'], R),
    ('B21 procs 0', 'empty5', ['--procs', '0'], R),
    ('B22 procs -1', 'empty5', ['--procs', '-1'], R),
    ('B23 procs 62', 'empty5', ['--procs', '62'], R),
    ('B24 minw nan', 'empty5', ['--minw', 'nan'], R),
    ('B25 minw inf', 'empty5', ['--minw', 'inf'], R),
    ('B26 minw -1', 'empty5', ['--minw', '-1'], R),
    ('B27 minw 0', 'empty5', ['--minw', '0'], R),
    ('B28 minw -0', 'empty5', ['--minw', '-0'], R),
    ('B29 minw 1/0', 'empty5', ['--minw', '1/0'], R),
    ('B30 minw 1/3 on tiny_false', 'tiny_false', ['--minw', '1/3'], R),
    ('B31 minw -inf', 'empty5', ['--minw', '-inf'], R),
    ('B32 node-budget 0', 'empty5', ['--node-budget', '0'], R),
    ('B33 node-budget -1', 'empty5', ['--node-budget', '-1'], R),
    ('B34 test-interrupt-after 0', 'empty5', ['--test-interrupt-after', '0'], R),
    ('B35 unknown option', 'empty5', ['--bogus', '1'], R),
    ('B36 two certificates', 'empty5', [os.path.join('controls', 'tiny_true.txt')], R),
    ('B37 missing certificate file', '__missing__', [], R),
    ('B38 certificate is a directory', '__dir__', [], R),
    ('B39 nsq 18 on tiny_true w=16 (prints s_18)', 'tiny_true_w17', ['--nsq', '18'], I),
    ('B40 nsq 1 on tiny_true (total 1 not < 1)', 'tiny_true', ['--nsq', '1'], R),
    ('B41 nsq 10^6 on empty5', 'empty5', ['--nsq', '1000000'], R),
    ('B42 grid 16 tgrid 1 maxfail 1 on empty5', 'empty5', ['--tgrid', '1'], R),
    # W1: article sentence "prints VERIFIED ... only if ... total < 17 W0"; literal counterexample
    # (TRUE printed claim about s_18; harmless for s_17, whose proof uses nsq = 17)
    ('B43 W1 nsq 18, total = 17 W0 (prints s_18)', 'tot_eq', ['--nsq', '18'], I),
    # W2: article sentence "... and no interrupt signal ... occurred"; the hook fires after ALL
    # tasks returned (sound: every task complete)
    ('B44 W2 tiny_true test-interrupt-after 2048', 'tiny_true', ['--test-interrupt-after', '2048'], I),
    ('B45 tiny_true test-interrupt-after 2047', 'tiny_true', ['--test-interrupt-after', '2047'], I),
    # ---- Section C: certificate fuzzing
] + [('C ' + k, k, [], R) for k in ('plus_tok', 'dec_tok', 'exp_tok', 'hex_tok', 'under_tok', 'nonascii',
                                     'bom', 'nul', 'empty_file', 'ws_only', 'three_tok', 'extra_tok',
                                     'missing_tok', 'neg_K', 'big_K', 'zero_Lint', 'neg_Lint', 'zero_W0',
                                     'neg_n', 'zero_w', 'neg_w', 'outside', 'dup_pt', 'asym', 'huge_int',
                                     'neg_W0', 'neg_W0_pt')] + [
    # ---- Section D: exit 0 without VERIFIED (help) -- ACCEPT requires VERIFIED, so these are
    # recorded as info with their exit code
    ('D1 -h', 'empty5', ['-h'], I),
    ('D2 --help', 'empty5', ['--help'], I),
    ('D3 --he (abbrev of help)', 'empty5', ['--he'], I),
    ('D4 grid 0 and -h', 'empty5', ['--grid', '0', '-h'], I),
]


def obj_copy():
    os.makedirs(OBJ, exist_ok=True)
    p = os.path.join(OBJ, 'wp_verify_v2.py')
    raw = subprocess.run([GIT, '-C', ROOT, 'show', '65d74da:' + SRC], check=True, capture_output=True).stdout
    if not os.path.exists(p):
        with open(p, 'wb') as f:
            f.write(raw)
    with open(p, 'rb') as f:
        h = hashlib.sha256(f.read()).hexdigest()
    if h != V2_SHA or hashlib.sha256(raw).hexdigest() != V2_SHA:
        raise SystemExit('object copy hash mismatch')
    return p


def run(ver, cert, opts, log=None):
    if cert == '__missing__':
        cp = os.path.join(CDIR, 'does_not_exist.txt')
    elif cert == '__dir__':
        cp = CDIR
    else:
        cp = os.path.join(CDIR, cert + '.txt')
    cmd = [PY, ver, cp]
    if not any(o.startswith('--procs') for o in opts):
        cmd += ['--procs', '1']
    cmd += opts
    if log:
        cmd += ['--log', log]
    # own session so that a timeout kills the whole group: v2's pool workers ignore
    # SIGINT/SIGTERM by design and would otherwise be orphaned (observed in the first run)
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=HERE,
                         start_new_session=True)
    try:
        so, se = p.communicate(timeout=300)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        so, se = p.communicate()
        return 'timeout', so.decode('utf-8', 'replace'), se.decode('utf-8', 'replace')
    return p.returncode, so.decode('utf-8', 'replace'), se.decode('utf-8', 'replace')


def main():
    ver = obj_copy()
    os.makedirs(CDIR, exist_ok=True)
    for k, v in CERTS.items():
        with open(os.path.join(CDIR, k + '.txt'), 'wb') as f:
            f.write(v)
    rows = []
    nonconf = []
    for name, cert, opts, exp in CASES:
        log = os.path.join(HERE, 'out_logs', 'row.json')
        os.makedirs(os.path.dirname(log), exist_ok=True)
        if os.path.exists(log):
            os.remove(log)
        rc, so, se = run(ver, cert, opts, log=None if name.startswith('D') else log)
        accepted = rc == 0 and any(l.startswith('VERIFIED') for l in so.splitlines())
        verified_anywhere = any(l.startswith('VERIFIED') for l in so.splitlines())
        reason = next((l[:70] for l in so.splitlines() if l.startswith('NOT VERIFIED')), '')
        if not reason and 'Traceback' in se:
            reason = 'CRASH ' + (se.strip().splitlines()[-1][:60])
        logstatus = None
        if os.path.exists(log):
            try:
                logstatus = json.load(open(log)).get('status')
            except Exception as e:
                logstatus = 'unreadable'
        if exp == R:
            conf = (not accepted) and rc != 0 and not verified_anywhere and logstatus != 'VERIFIED'
        elif exp == A:
            conf = accepted and logstatus == 'VERIFIED'
        else:
            conf = True
        if not conf:
            nonconf.append(name)
        stat = next((l.split(', time')[0] for l in so.splitlines() if l.startswith('top-level')), None)
        rows.append({'case': name, 'cert': cert, 'opts': opts, 'expect': exp, 'rc': rc,
                     'accepted': accepted, 'reason': reason, 'log_status': logstatus,
                     'stats': stat, 'conforms': conf})
        print(f"{name[:46]:46s} rc={str(rc):7s} {'ACCEPT' if accepted else 'no-accept':9s} "
              f"{exp:6s} {'ok' if conf else 'NONCONFORMING'}  {reason[:60]}")
    out = {'verifier_copy': os.path.relpath(ver, ROOT), 'verifier_sha256': V2_SHA,
           'label': 'information about the object under attack (Team B v2); not evidence for 147/32',
           'python': sys.version.split()[0], 'nonconforming': nonconf, 'rows': rows}
    with open(os.path.join(HERE, 'v2_cli_attack_out.json'), 'w') as f:
        json.dump(out, f, indent=1)
        f.write('\n')
    print(f'v2 CLI attack: {len(rows)} rows, nonconforming {len(nonconf)}')
    return 1 if nonconf else 0


if __name__ == '__main__':
    sys.exit(main())
