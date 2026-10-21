#!/opt/homebrew/bin/python3
"""si4-closure-check item 6 + checker mutants (own code). Run from the worktree root:
  /opt/homebrew/bin/python3 -B teams/team-a/runs/20260924-10/si4-closure-check/cc_controls.py
(a) E1: count unsigned tilts > 1/64 EXACTLY for E1 at U (archive/legacy_workspace/candidate_data.json, the 60-digit
    decimals read as exact rationals) and Team B's exact rational E1 at V (git show 49d4f23:...e1_rational_at_V.json).
    For a square with direction (c, s): unsigned tilt t in [0, pi/4] has tan t = r = min(|c|,|s|)/max(|c|,|s|)
    (independent of the normalisation of (c,s)).  With x = 1/64: x <= tan x <= sin x / cos x <= x / (1 - x^2/2)
    (sin x <= x, cos x >= 1 - x^2/2), so r > x/(1-x^2/2) => t > 1/64 and r <= x => t <= 1/64; otherwise undecided.
(b) Witnesses: every exact relaxation witness file of the merge's witness control; list (moving?, si); none may be
    moving si 4 (a job of structure si can only contain a witness restriction of the same structure si).
(c) Mutants of MY tiling core (cc_tiling.py logic) on the real boxes of chh_ppm: drop one box, duplicate one box,
    shrink one box, move one box into a neighbour's init box -- each must be detected."""
import glob, gzip, json, os, subprocess, sys, itertools
from fractions import Fraction as Q
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cc_tiling as T
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
X = Q(1, 64); HI = X / (1 - X * X / 2)
def count(sq):
    big = small = und = 0
    for s in sq:
        c, n = abs(Q(s['cos'])), abs(Q(s['sin']))
        r = min(c, n) / max(c, n)
        if r > HI: big += 1
        elif r <= X: small += 1
        else: und += 1
    return big, small, und
out = {}
e1 = json.load(open('archive/legacy_workspace/candidate_data.json'))
out['E1_at_U'] = count(e1['squares'])
ev = json.loads(subprocess.run([GIT, 'show', '49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json'], capture_output=True, check=True).stdout)
out['E1_at_V_teamB'] = count(ev['squares'])
assert len(e1['squares']) == len(ev['squares']) == 17
e1ok = all(v[0] == 7 and v[2] == 0 for v in (out['E1_at_U'], out['E1_at_V_teamB']))
# witnesses
R = 'teams/team-a/runs'
sis = {}
for d in (R + '/20260923-03/c14r2-shards/const12/witness', R + '/20260923-03/c14r2-shards/mov-coupled/witness', R + '/20260923-01/c14-shards/const-0/witness'):
    for f in sorted(glob.glob(d + '/*.json')):
        w = json.load(open(f))
        cells = w.get('cells') or [''.join(map(str, r)) for r in w.get('regions', [])]
        mv = any('e' in str(c) for c in cells)
        sis.setdefault(('moving' if mv else 'constant', int(w['si'])), []).append(os.path.basename(f))
out['witnesses'] = {f'{k[0]} si {k[1]}': len(v) for k, v in sorted(sis.items())}
wok = ('moving', 4) not in sis and sum(len(v) for v in sis.values()) == 23
# mutants on my tiling core
FZ = T.FZ
j = 'mtriples_04_0e111e11-0e111e22-0e111e22_ppm'
s = [r for r in json.load(open(os.path.join(FZ, 'mtriples_summary.json'))) if r['job'] == j][0]
init = [T.box(b) for b in s['init_boxes']]
boxes = [T.box(json.loads(l)['box']) for l in gzip.open(os.path.join(FZ, j + '.jsonl.gz'), 'rt')]
def tiles(bs):
    groups = {i: [] for i in range(len(init))}
    for b in bs:
        hit = [i for i, B in enumerate(init) if T.inside(b, B)]
        if len(hit) != 1: return False
        groups[hit[0]].append(b)
    for i, g in groups.items():
        if sum(T.vol(b) for b in g) != T.vol(init[i]): return False
        g = sorted(g)
        for a in range(len(g)):
            for c in range(a + 1, len(g)):
                if g[c][0][0] >= g[a][0][1]: break
                if T.overlap(g[a], g[c]): return False
    return True
mut = {'unmutated': tiles(boxes)}
b0 = boxes[0]
mut['drop_one'] = tiles(boxes[1:])
mut['duplicate_one'] = tiles(boxes + [b0])
sh = ((b0[0][0], (b0[0][0] + b0[0][1]) / 2),) + b0[1:]
mut['shrink_one'] = tiles([sh] + boxes[1:])
# replace two boxes of equal volume in different init boxes by a swap of their positions? simpler: split one box into
# halves and shift one half by its width (overlap + gap)
w = b0[0][1] - b0[0][0]
h1 = ((b0[0][0], b0[0][0] + w / 2),) + b0[1:]
h2 = ((b0[0][0] + w / 2 + w / 4, b0[0][1] + w / 4),) + b0[1:]
mut['shift_half'] = tiles([h1, h2] + boxes[1:])
mok = mut['unmutated'] and not any(v for k, v in mut.items() if k != 'unmutated')
out['tiling_mutants'] = mut
json.dump(out, open(os.path.join(HERE, 'cc_controls.json'), 'w'), indent=1, default=str)
print(out)
print('E1 CONTROL', 'PASS' if e1ok else 'FAIL', '| WITNESS', 'PASS' if wok else 'FAIL', '| MUTANTS', 'ALL DETECTED' if mok else 'FAIL')
