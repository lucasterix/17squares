"""E1 (legacy 60-digit data at U) five-chain structure, for the CM9X negative control.
Decimal data are read as exact Fractions; chain membership uses box side 1/(|cos|+|sin|)
of the stored (60-digit) cos/sin.  Reports the smallest |margin| of any projection
disjointness test so that the conclusion is robust to 60-digit rounding (margin >> 1e-50).
Replay: python teams/team-b/runs/20260923-01/cm9-evade-adv/adv_e1_chains.py
"""
import itertools, json, subprocess
from fractions import Fraction as F
W = F(2289, 2000)
raw = subprocess.run(['git', 'show', 'HEAD:archive/legacy_workspace/candidate_data.json'], capture_output=True, check=True).stdout
d = json.loads(raw.decode('utf-8'))
L = F(d['L'])
sq = []
for r in d['squares']:
    c, s = abs(F(r['cos'])), abs(F(r['sin']))
    sq.append((F(r['x']), F(r['y']), c + s))
wide = [i for i, t in enumerate(sq) if t[2] > W]
print('E1 L =', float(L), ' wide squares:', wide, ' m =', len(wide))
minmargin = None
chains = []
for ax in (0, 1):
    for comb in itertools.combinations(range(17), 5):
        good = True
        for i, j in itertools.combinations(comb, 2):
            m = abs(sq[i][ax] - sq[j][ax]) - (1 / sq[i][2] + 1 / sq[j][2]) / 2
            minmargin = abs(m) if minmargin is None else min(minmargin, abs(m))
            if m < 0:
                good = False
        if good:
            chains.append((ax, sorted(comb, key=lambda i: sq[i][ax])))
print('E1 five-chains:', len(chains), ' (x:', sum(a == 0 for a, _ in chains), ')')
print('chains with three narrow pinned squares:', sum(all(sq[i][2] <= W for i in ch[1:4]) for _, ch in chains))
print('smallest |projection margin| over all tested pairs: %.3e' % float(minmargin))
narrow = [i for i in range(17) if sq[i][2] <= W]
for ax in (0, 1):
    iv = sorted(((sq[i][ax] - 1 / (2 * sq[i][2]), sq[i][ax] + 1 / (2 * sq[i][2])) for i in narrow), key=lambda p: p[1])
    n, last = 0, None
    for lo, hi in iv:
        if last is None or lo >= last:
            n, last = n + 1, hi
    print('axis', ax, 'max narrow disjoint projections:', n)
