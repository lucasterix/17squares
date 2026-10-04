"""rotarc-audit: INPUT-ELIGIBILITY screen for the proposed free-square extension
prototype (PROPOSAL.md section). This is NOT the extension test and decides no
packing question. For each cons-obst FROZEN raw exact record (17 rational squares
at L_t < U, commit e51c611d, all known infeasible), it computes the exact set of
violations (overlapping pairs by the separating-axis test; wall violations) and
asks whether ONE square r covers all of them. If so, the other 16 squares form an
exact admissible 16-packing in [0, L_t]^2, i.e. an eligible fixed-obstacle input.

Exact Fractions, explicit raises; reads the committed bytes with `git show`.
Replay: python screen_frozen.py   Expected last line: SCREEN DONE
"""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import json
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
COMMIT = 'e51c611d'
DIRP = 'teams/team-b/runs/20260924-04/cons-obst/exact/frozen'
U_LOWER = F(4675530, 10**6)  # U = 4.6755300936... (control/STATUS.md) > 4.675530, so L < U_LOWER implies L < U


def need(cond, msg):
    if not cond:
        raise RuntimeError('CHECK FAILED: ' + msg)


def git(*args):
    return subprocess.run(['git', '-C', str(ROOT)] + list(args), capture_output=True, check=True).stdout


def verts(sq):
    (x, y), (c, s) = sq
    return [(x + (sx*c - sy*s)/2, y + (sx*s + sy*c)/2) for sx in (-1, 1) for sy in (-1, 1)]


def compatible(A, B):
    va, vb = verts(A), verts(B)
    for n in (A[1], (-A[1][1], A[1][0]), B[1], (-B[1][1], B[1][0])):
        pa = [n[0]*z[0] + n[1]*z[1] for z in va]
        pb = [n[0]*z[0] + n[1]*z[1] for z in vb]
        if min(pb) >= max(pa) or min(pa) >= max(pb):
            return True
    return False


names = sorted(p for p in git('ls-tree', '--name-only', COMMIT, DIRP + '/').decode().split('\n')
               if p.endswith('_raw_exact.json'))
need(len(names) == 568, f'568 raw FROZEN records, got {len(names)}')
eligible = []
hist = {}
for name in names:
    d = json.loads(git('show', f'{COMMIT}:{name}'))
    L = F(d['L'])
    need(L < U_LOWER, 'L_t below U')
    sqs = [((F(q['x']), F(q['y'])), (F(q['cos']), F(q['sin']))) for q in d['squares']]
    need(len(sqs) == 17 and all(c*c + s*s == 1 for _, (c, s) in sqs), 'unit frames')
    bad_pairs = []
    for i, j in combinations(range(17), 2):
        (xi, yi), (xj, yj) = sqs[i][0], sqs[j][0]
        if (xi - xj)**2 + (yi - yj)**2 >= 2:
            continue
        if not compatible(sqs[i], sqs[j]):
            bad_pairs.append((i, j))
    bad_walls = [i for i in range(17) if any(t < 0 or t > L for z in verts(sqs[i]) for t in z)]
    culprits = [r for r in range(17)
                if all(r in p for p in bad_pairs) and all(w == r for w in bad_walls)]
    key = (len(bad_pairs), len(bad_walls))
    hist[str(key)] = hist.get(str(key), 0) + 1
    if culprits:
        eligible.append({'record': name.split('/')[-1], 'L_t': str(L), 'culprits': culprits,
                         'bad_pairs': bad_pairs, 'bad_walls': bad_walls})

out = {'commit': COMMIT, 'records': len(names), 'eligible_single_culprit': len(eligible),
       'violation_histogram_(pairs,walls)': hist, 'eligible': eligible}
with (HERE/'screen_frozen_out.json').open('w', encoding='utf-8', newline='\n') as fh:
    fh.write(json.dumps(out, indent=1) + '\n')
print(json.dumps({k: out[k] for k in ('records', 'eligible_single_culprit')}))
print('SCREEN DONE')
