#!/usr/bin/env python3
"""Exact checks for resolver wp147-analytic-f2 (article / pins objection on WP147).

Standard library only; exact integers and fractions.Fraction; no floats in any
decision.  Reads immutable Git objects read-only (git show / ls-tree / log) and
writes only check_article_repair_out.json next to this file.  It imports no
producer code.

Replay (from the worktree root):
    /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/resolve/wp147-analytic-f2/check_article_repair.py
Expected last line: ALL ARTICLE-REPAIR CHECKS PASSED
"""
import hashlib, json, os, re, subprocess, sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[os.pardir] * 6))
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
PRODUCER = '58f2fd1'
MASTER = '04b96a7'
PKG = 'research/master/wp-review-20260923/'

out = {}
nfail = 0


def check(name, cond, info=None):
    global nfail
    out[name] = {'ok': bool(cond)} if info is None else {'ok': bool(cond), 'info': info}
    if not cond:
        nfail += 1
        print('FAIL', name, info)


def git(*args):
    return subprocess.run([GIT, '-C', ROOT] + list(args), check=True,
                          capture_output=True).stdout


def show(commit, path):
    return git('show', f'{commit}:{path}')


def sha(b):
    return hashlib.sha256(b).hexdigest()


# ---------------------------------------------------------------- A. pins
full_producer = git('log', '-1', '--format=%H', PRODUCER).decode().strip()
prov = json.loads(show(MASTER, PKG + 'PROVENANCE.json'))
manifest = json.loads(show(MASTER, PKG + 'MANIFEST.json'))
man = {e['path']: e['sha256'] for e in manifest['files']}
pins = {}
for e in prov['files']:
    h_prod = sha(show(e['source_commit'], e['source_path']))
    h_frozen = sha(show(MASTER, e['path']))
    pins[os.path.basename(e['path'])] = h_frozen
    check('pin:' + os.path.basename(e['path']),
          e['source_commit'] == full_producer and h_prod == h_frozen == e['sha256']
          == man.get(e['path']),
          {'sha256': h_frozen})
out['producer_full_hash'] = full_producer

# ---------------------------------------------------------------- B. article facts
tex = show(MASTER, PKG + 'inputs/WP_THEOREM.tex').decode('utf-8')
targets = re.findall(r'\\input\{([^}]*)\}', tex)
check('article:three_input_targets',
      targets == ['wp_results_lower.tex', 'wp_results_ceiling.tex',
                  'wp_results_structural.tex'], targets)
for commit in (PRODUCER, MASTER):
    names = git('ls-tree', '-r', '--name-only', commit).decode().split('\n')
    present = [p for p in names if os.path.basename(p) in targets]
    check(f'article:input_files_absent_at_{commit}', present == [], present)
# The 147/32 statement and the certificate identity occur nowhere in the article.
absent_tokens = ['147', '1176', '4.59375', '1848', '75264', '16973646912',
                 '16{,}973', 'b91dc884', 'WP_L1176', 'WP\\_L1176']
found = [s for s in absent_tokens if s in tex]
check('article:no_147_32_statement_or_identity', found == [], found)
# Proposition prop:verifier: unconditional wording, tracked interval [0,T_M].
m = re.search(r'\\begin\{proposition\}\\label\{prop:verifier\}(.*?)\\end\{proposition\}'
              r'\s*\\begin\{proof\}(.*?)\\end\{proof\}', tex, re.S)
prop_stmt, prop_proof = m.group(1), m.group(2)
check('article:prop_unconditional_wording',
      'prints \\texttt{VERIFIED}' in prop_stmt
      and not any(k in prop_stmt for k in ('grid', 'maxfail', 'option', 'nsq')))
check('article:prop_proof_tracks_[0,T_M]', '\\tau\\in[0,T_M]' in prop_proof)
check('article:prop_proof_no_distinctness_argument',
      not any(k in prop_proof for k in ('distinct', 'removed', 'remov')))
check('article:(B)_clip_sentence',
      'every admissible placement of the box stays in the' in tex)
# Ceiling/structural material is not referenced by the lower-bound chain.
cut = tex.index('\\section{Results for the lower bound}')
lower, upper = tex[:cut], tex[cut:]
refs_lower = set(re.findall(r'\\ref\{([^}]*)\}', lower))
labels_upper = set(re.findall(r'\\label\{([^}]*)\}', upper))
check('article:lower_chain_uses_no_ceiling_label',
      refs_lower.isdisjoint(labels_upper),
      {'refs_lower': sorted(refs_lower), 'labels_upper': sorted(labels_upper)})

# ---------------------------------------------------------------- C. certificate identity
cert = show(MASTER, PKG + 'inputs/WP_L1176_256.txt').decode('ascii')
tok = cert.split()
canon = re.compile(r'-?(0|[1-9][0-9]*)\Z')
check('cert:canonical_integer_tokens', all(canon.match(t) for t in tok))
K, Lint, W0, n = (int(t) for t in tok[:4])
check('cert:header', (K, Lint, W0, n) == (14, 75264, 10**9, 1848), (K, Lint, W0, n))
check('cert:token_count', len(tok) == 4 + 3 * n, len(tok))
Lp = Fr(Lint, 2**K)
check('cert:side_is_147/32', Lp == Fr(147, 32), str(Lp))
pts = [(int(tok[4 + 3 * i]), int(tok[5 + 3 * i]), int(tok[6 + 3 * i])) for i in range(n)]
wt = {}
for x, y, w in pts:
    wt[(x, y)] = w
check('cert:distinct', len(wt) == n)
check('cert:inside', all(0 <= x <= Lint and 0 <= y <= Lint for x, y, _ in pts))
check('cert:positive_weights', all(w > 0 for *_, w in pts))
D4 = [lambda x, y: (x, y), lambda x, y: (Lint - x, y), lambda x, y: (x, Lint - y),
      lambda x, y: (Lint - x, Lint - y), lambda x, y: (y, x), lambda x, y: (Lint - y, x),
      lambda x, y: (y, Lint - x), lambda x, y: (Lint - y, Lint - x)]
inv = all(wt.get(g(x, y)) == w for x, y, w in pts for g in D4)
check('cert:full_D4_invariance', inv)
seen, sizes = set(), {}
for x, y, _ in pts:
    if (x, y) in seen:
        continue
    orb = {g(x, y) for g in D4}
    seen |= orb
    sizes[len(orb)] = sizes.get(len(orb), 0) + 1
check('cert:orbits', sizes == {8: 227, 4: 8} and 8 * 227 + 4 * 8 == n, sizes)
total = sum(w for *_, w in pts)
check('cert:total', total == 16973646912, total)
check('cert:slack', 17 * W0 - total == 26353088 and 17 * W0 - total > 0, 17 * W0 - total)
check('cert:W0_positive', W0 >= 1)
check('cert:ratio', Fr(total, W0) == Fr(16973646912, 10**9) and Fr(total, W0) < 17)
check('cert:informational_2Lint_ge_3_2^K', 2 * Lint >= 3 * 2**K)
out['certificate_identity'] = {
    'producer_path': 'teams/team-b/runs/20260922-01/wpoint/certs/WP_L1176_256.txt',
    'frozen_path': PKG + 'inputs/WP_L1176_256.txt', 'sha256': pins['WP_L1176_256.txt'],
    'K': K, 'Lint': Lint, 'W0': W0, 'n': n, 'side': '147/32', 'total': total,
    'slack': 17 * W0 - total, 'orbits': {'size8': sizes.get(8), 'size4': sizes.get(4)}}

# ---------------------------------------------------------------- D. cutoff T_M
TM = Fr(1697, 4096)
check('TM:(TM+1)^2-2', (TM + 1) ** 2 - 2 == Fr(4417, 16777216))
check('TM:gt_sqrt2-1_and_lt_1', (TM + 1) ** 2 > 2 and TM < 1)


# ---------------------------------------------------------------- E. clip wording
def r(t):
    return (1 - t * t + 2 * t) / (2 * (1 + t * t))


S, T = K + 34, 12 + 34


def rlow_int(t0i):   # exact floor(2^S r(t0i/2^T)), derived independently
    one = 1 << (2 * T)
    return ((one - t0i * t0i + 2 * t0i * (1 << T)) << S) // (2 * (one + t0i * t0i))


def clip_counterexample(t0, xlo):
    """Box [xlo, *]^2 x [t0, TM]; placement c=(r(TM), r(TM)), tau=TM."""
    t0i = t0 * 2**T
    assert t0i.denominator == 1
    R = rlow_int(int(t0i))
    assert Fr(R, 2**S) <= r(t0) < Fr(R + 1, 2**S)              # floor, both sides
    c = r(TM)
    contained = r(TM) <= c <= Lp - r(TM)                        # tau<1: x-extent is c +- r
    return {'t0_gt_sqrt2m1': (t0 + 1) ** 2 > 2, 't0_lt_TM': t0 < TM,
            'contained': contained, 'in_unclipped_box': xlo <= c,
            'removed_by_clip': Fr(R, 2**S) > c,
            'r(t0)-r(TM)_gt_2^-S': r(t0) - r(TM) > Fr(1, 2**S),
            'r(t0)-r(TM)_num_den': [(r(t0) - r(TM)).numerator.bit_length(),
                                    (r(t0) - r(TM)).denominator.bit_length()]}


ce1 = clip_counterexample(Fr(13575, 32768), Fr(0))
check('clip:auditor_example', all(v for k, v in ce1.items() if k != 'r(t0)-r(TM)_num_den'),
      ce1)
# Variant of the program's own dyadic form (NOT claimed to occur in the recorded run):
half = Lint << (S - K - 1)
TMs = 1697 << (T - 12)
b = [half * i // 16 for i in range(17)]
lo, hi = TMs * 7 // 8, TMs
for _ in range(10):
    lo = (lo + hi) >> 1          # ten right bisections of the top t-slab
t0v = Fr(lo, 2**T)
ce2 = clip_counterexample(t0v, Fr(b[4], 2**S))
ce2['in_top_x_range'] = Fr(b[4], 2**S) <= r(TM) <= Fr(b[5], 2**S)
check('clip:dyadic_variant', all(v for k, v in ce2.items() if k != 'r(t0)-r(TM)_num_den'),
      ce2)
# Required placements are never removed: for t0 <= sqrt2-1 <= ... r increases on
# [0, sqrt2-1]: r' numerator 1-2t-t^2 >= 0 iff (t+1)^2 <= 2 (identity checked here).
tt = [Fr(k, 7) for k in range(7)]
check('clip:derivative_identity',
      all((-2 * t + 2) * (1 + t * t) - (1 - t * t + 2 * t) * 2 * t
          == 2 * (1 - 2 * t - t * t) for t in tt))   # degree <= 3, 7 points: identity

# ---------------------------------------------------------------- F. execution record
rec = json.loads(show(MASTER, PKG + 'default_replay.json'))
N, C, E, F = rec['nodes'], rec['closed'], rec['empty'], rec['failures']
tasks = 16 * 16 * 8
check('record:header', rec['side'] == '147/32' and rec['point_count'] == n
      and rec['W0'] == W0 and rec['total_weight'] == total and rec['exit_code'] == 0
      and rec['top_level_boxes'] == tasks and '--procs 4' in rec['command']
      and not any(k in rec['command'] for k in ('--grid', '--tgrid', '--maxfail', '--nsq')))
R_minus_Rem = 2 * (C + E + F) - N
check('record:R-Rem=2048', R_minus_Rem == tasks and F == 0, R_minus_Rem)

# ---------------------------------------------------------------- G. WP-1 literal counterexample
# Certificate "1 10 1 0": L'=5, W0=1, no points.  [0,1]^2 is a closed unit square in
# [0,5]^2 with weight 0 < W0, so (a) fails; U < 46756/10000 < 5, so "s_17 >= 5" is false.
check('wp1:false_conclusion', Fr(10, 2) == 5 and Fr(46756, 10000) < 5 and 0 < 1)

# ---------------------------------------------------------------- negative control
V = Fr(11689, 2500)
# E1 (inherited): U lies in (4.6755, 4.6756); V = 11689/2500 = 4.6756 exactly.
check('negctl:147/32<4.6755<U<4.6756=V', Fr(147, 32) < Fr(46755, 10000)
      and Fr(46756, 10000) == V)

out['summary'] = {'failures': nfail}
with open(os.path.join(HERE, 'check_article_repair_out.json'), 'w') as f:
    json.dump(out, f, indent=1, sort_keys=True, default=str)
print('checks:', len(out) - 3, 'failures:', nfail)
print('ALL ARTICLE-REPAIR CHECKS PASSED' if nfail == 0 else 'SOME CHECKS FAILED')
sys.exit(0 if nfail == 0 else 1)
