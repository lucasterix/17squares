#!/usr/bin/env python3
"""resolve/wp1-repaired-check-f0: static exact checks for the item-5 objection (W1, W2, W3, L1).

Own code.  Reads only git blobs of 65d74da (read-only `git show`) and the copies in pinned/.
Does NOT execute the producer's program (see run_counterexamples.py for that, disclosed there).
Exact arithmetic only (int, fractions.Fraction).  Never run with python -O.

Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/resolve/wp1-repaired-check-f0/resolve_check.py
Expected last line: "RESOLVE STATIC CHECK: <k> checks, 0 failures"
"""
import ast
import hashlib
import json
import os
import re
import subprocess
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *(['..'] * 6)))
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
COMMIT = '65d74da'
WP = 'teams/team-b/runs/20260922-01/wpoint/'
PIN = {
    'WP147_PROOF.tex': '6dec42b0f93853bfe52f7b272995577d51d13b1b55ed1529288740dc29431aa1',
    'wp_verify_v2.py': '67d20201549a0e4d6aa48c2908c87d029b149b91eef8fc05caa2e73aba18f068',
    'certs/WP_L1176_256.txt': 'b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f',
    'MANIFEST_WP147.json': '7c4269b46ec5ab0f5964952ebef7b8ba8b5a5e6e1cdd27a64914e433de894fe9',
}
LOCAL = {'WP147_PROOF.tex': 'pinned/WP147_PROOF.tex', 'wp_verify_v2.py': 'pinned/wp_verify_v2.py',
         'certs/WP_L1176_256.txt': 'pinned/WP_L1176_256.txt',
         'MANIFEST_WP147.json': 'pinned/MANIFEST_WP147.json'}

NCHK = 0
FAILS = []


def check(cond, label):
    global NCHK
    NCHK += 1
    if cond:
        print('OK   ' + label)
    else:
        print('FAIL ' + label)
        FAILS.append(label)


def blob(path):
    return subprocess.run([GIT, '-C', ROOT, 'show', f'{COMMIT}:{WP}{path}'],
                          capture_output=True, check=True).stdout


# ------------------------------------------------------------------ P: pins
print('== P: pins (git blobs at 65d74da, local copies, manifest)')
man = json.loads(blob('MANIFEST_WP147.json'))
mhash = {e['path'][len(WP):]: e['sha256'] for e in man['files'] if e['path'].startswith(WP)}
data = {}
for rel, h in PIN.items():
    b = blob(rel)
    data[rel] = b
    check(hashlib.sha256(b).hexdigest() == h, f'P blob {rel} sha256 {h[:8]}...')
    with open(os.path.join(HERE, LOCAL[rel]), 'rb') as f:
        check(f.read() == b, f'P local copy {LOCAL[rel]} equals blob')
    if rel != 'MANIFEST_WP147.json':
        check(mhash.get(rel) == h, f'P manifest entry for {rel} equals pinned sha256')

TEX = data['WP147_PROOF.tex'].decode('utf-8')
SRC = data['wp_verify_v2.py'].decode('utf-8')
CERT = data['certs/WP_L1176_256.txt'].decode('ascii')

# ------------------------------------------------------------------ C: certificate, exact
print('== C: certificate identity (exact integers / Fraction)')
tok = [int(t) for t in CERT.split()]
K, Lint, W0, n = tok[:4]
pts = [tuple(tok[4 + 3 * i:7 + 3 * i]) for i in range(n)]
check(len(tok) == 4 + 3 * n, 'C token count = 4 + 3n')
check((K, Lint, W0, n) == (14, 75264, 10 ** 9, 1848), 'C header K=14, Lint=75264, W0=10^9, n=1848')
Lp = Fraction(Lint, 2 ** K)
check(Lp == Fraction(147, 32), "C L' = 75264/2^14 = 147/32 exactly")
tot = sum(w for _, _, w in pts)
check(tot == 16973646912, 'C total weight 16,973,646,912')
check(17 * W0 - tot == 26353088, 'C slack 17 W0 - total = 26,353,088 > 0')
check(all(w >= 1 for _, _, w in pts), 'C all weights >= 1')
d = {(x, y): w for x, y, w in pts}
check(len(d) == n, 'C points distinct')
check(all(0 <= x <= Lint and 0 <= y <= Lint for x, y, _ in pts), 'C points inside [0,Lint]^2')
maps = [lambda x, y: (Lint - x, y), lambda x, y: (x, Lint - y), lambda x, y: (Lint - x, Lint - y),
        lambda x, y: (y, x), lambda x, y: (Lint - y, x), lambda x, y: (y, Lint - x),
        lambda x, y: (Lint - y, Lint - x)]
check(all(d.get(g(x, y)) == w for x, y, w in pts for g in maps), 'C invariant under all 7 maps of G')
seen, sizes = set(), {}
for (x, y) in d:
    if (x, y) in seen:
        continue
    orb = {(x, y)} | {g(x, y) for g in maps}
    seen |= orb
    sizes[len(orb)] = sizes.get(len(orb), 0) + 1
check(sizes == {8: 227, 4: 8}, f'C orbit structure {sizes} = 227 of size 8, 8 of size 4')
check(2 * Lint >= 3 * 2 ** K, "C 2 Lint >= 3 * 2^K (L' >= 3/2)")
check((1697 + 4096) ** 2 > 2 * 4096 ** 2 and 1697 < 4096, 'C sqrt2-1 < 1697/4096 < 1')
V = Fraction(11689, 2500)
check(Lp < Fraction(46755, 10000) < V, "C 147/32 < 4.6755 < V; E1 at U in (4.6755,4.6756) is not excluded")

# ------------------------------------------------------------------ T: article text
print('== T: article text (structure only; no TeX engine)')
flat = re.sub(r'\s+', ' ', TEX)
acc_start = flat.index('The verifier prints \\tv{VERIFIED} and exits with code $0$ only if')
acc_end = flat.index('only on the way to a rejection.', acc_start)
ACC = flat[acc_start:acc_end]
check('total $<17W_0$' in ACC, 'T W1 site: acceptance paragraph lists "total $<17W_0$" (literal 17)')
check('nsq' not in ACC, 'T W1 site: acceptance paragraph never mentions nsq')
check('no interrupt signal, worker exception or dead worker occurred' in ACC,
      'T W2 site: acceptance paragraph says "no interrupt signal, worker exception or dead worker occurred"')
check('Any other outcome prints \\tv{NOT VERIFIED: <reason>} and exits with a nonzero code' in ACC,
      'T W3 site: "Any other outcome prints NOT VERIFIED: <reason> and exits with a nonzero code"')
check('a worker that dies) $\\to$ \\tv{worker-failure}' in flat,
      'T L1 site: control bullet "(an exception in one task; a worker that dies) -> worker-failure"')
pv = flat[flat.index('\\begin{proposition}[verifier soundness]'):]
pv = pv[:pv.index('\\section{Proof of Theorem')]
check('$n=$\\,\\tv{nsq} (default $17$)' in pv, 'T prop:verifier concludes with n = nsq (default 17)')
check('(b) is the exact check $\\sum w_i<\\text{nsq}\\cdot W_0$' in pv,
      'T prop:verifier (b) uses the code check with nsq, not the paragraph\'s 17')
check('The acceptance rule guarantees that the task of $B_0$ returned status \\tv{complete} for this very box' in pv,
      'T prop:verifier (a) uses only: task of B_0 returned complete for its own box')
for word in ('interrupt', 'dead', 'dies', 'worker exception', '17W_0'):
    check(word not in pv, f'T prop:verifier statement+proof does not use "{word}"')
pm = flat[flat.index('\\section{Proof of Theorem'):]
pm = pm[:pm.index('\\paragraph{Consistency')]
check('--nsq' not in pm.split('\\end{verbatim}')[0], 'T thm:main command passes no --nsq (default applies)')
check('\\tv{--nsq 17}' in pm and '$n=17$' in pm, 'T thm:main states nsq 17 and applies prop:verifier with n=17')
occ = [m.start() for m in re.finditer(r'17W_0', flat)]
ctx = [flat[max(0, i - 60):i + 8] for i in occ]
print('   info: occurrences of 17W_0:', len(occ))
for c in ctx:
    print('     ...' + c)
check(len(occ) == 4, 'T exactly 4 occurrences of 17W_0 (abstract, input bullet, acceptance paragraph, controls)')

# ------------------------------------------------------------------ S: source facts
print('== S: source facts of wp_verify_v2.py (AST / text of the pinned blob)')
tree = ast.parse(SRC)
fn = {nd.name: nd for nd in ast.walk(tree) if isinstance(nd, ast.FunctionDef)}
lines = SRC.splitlines()


def seg(name):
    return ast.get_source_segment(SRC, fn[name])


nsq_default = None
for nd in ast.walk(fn['main']):
    if (isinstance(nd, ast.Call) and getattr(nd.func, 'attr', '') == 'add_argument'
            and nd.args and isinstance(nd.args[0], ast.Constant) and nd.args[0].value == '--nsq'):
        for kw in nd.keywords:
            if kw.arg == 'default':
                nsq_default = kw.value.value
check(nsq_default == 17, 'S --nsq default is 17')
check('if not tot < nsq * W0:' in seg('exact_checks'), 'S exact_checks tests total < nsq * W0 (not 17)')
check('bad, tot = exact_checks(K, Lint, W0, pts, a.nsq)' in seg('main'), 'S main passes a.nsq to exact_checks')
vline = [i + 1 for i, l in enumerate(lines) if 'print(f"VERIFIED:' in l]
check(len(vline) == 1, f'S exactly one VERIFIED print, at line {vline}')
mseg = seg('main')
check(mseg.index('verdict, code, detail, stats, fails = decide(boxes, results, error)')
      < mseg.index('if not verdict:') < mseg.index('print(f"VERIFIED:'),
      'S VERIFIED print follows traverse() -> decide() -> "if not verdict: return"')
tseg = seg('traverse')
check('while pending:\n            if INTERRUPTED:' in tseg,
      'S traverse checks INTERRUPTED only at the top of "while pending" ...')
check('if not error and INTERRUPTED and pending:' in tseg, 'S ... and after the loop only if tasks are still pending')
check('INTERRUPTED' not in seg('decide'), 'S decide() never reads INTERRUPTED')
check("signal.signal(sig, _on_signal)" in mseg and 'SIG_DFL' not in SRC,
      'S parent handlers (_on_signal: append only) stay installed through decide() and printing')
check("for name in ('SIGINT', 'SIGBREAK', 'SIGTERM'):" in seg('worker_init')
      and 'signal.signal(sig, signal.SIG_IGN)' in seg('worker_init'),
      'S worker_init sets SIGTERM (and SIGINT, SIGBREAK) to SIG_IGN')
check('ex.shutdown(wait=True, cancel_futures=True)' in tseg, 'S traverse ends with shutdown(wait=True) in finally')
dseg = seg('decide')
check("ok = (not problems and missing == 0 and stats['tasks_complete'] == N and N >= 1\n"
      "          and stats['failures'] == 0 and error is None)" in dseg,
      'S decide(): ok needs no problems, missing 0, complete = N >= 1, failures 0, error None')
check("if seen[tid]:" in dseg and "!= tuple(boxes[tid])" in dseg,
      'S decide(): duplicate id and box mismatch are problems')
check("int(v) for v in toks[:4]" in seg('parse_cert_bytes') and 'except ValueError' not in seg('parse_cert_bytes'),
      'S parse_cert_bytes: int() of a matched token is not guarded (over-long token -> uncaught ValueError)')

print(f'RESOLVE STATIC CHECK: {NCHK} checks, {len(FAILS)} failures')
sys.exit(1 if FAILS else 0)
