"""Independent exact re-check of Steps 1-4 of Theorem M5 (M5_THEOREM.tex), using ONLY the
knowledge the written proof uses.  Adversary m5-flow-adv-proof.  Stdlib only; imports nothing
from m5-flow.

Merged line order (Lemma 'interleaving'): 0..7 = q0 r3 q1 r2 q2 r1 q3 r0.
Windows (K_H(A), K_R(T)) are open intervals of length <= 1, so the set of lines they contain
is a run of consecutive lines containing a q and an r (F2), hence of size >= 2, and it cannot
contain two lines at distance >= 1.  Distances >= 1 used by the proof: (q0,r0), (q0,q3), (r3,r0),
(r3,q3) by (N2), and any two lines 4 apart in the merged order (span 2S >= 1).
Pinned: J(P1) contains {r3,q1}, J(P2) contains {r2,q2}, J(P3) contains {r1,q3}; pinned
H-chords: P1 on q1, P2 on r2 and q2, P3 on r1 (F3).
Capacity (F4): n A-chords (>=H), nH pinned H-chords, nR further T chords (>R):
H(n+nH) + R nR <= V, strict if nR > 0.  Checked for H in {1, 9759/10000} (all rows have
5H > V, R = V-4H in (1/2, H)); the capacity table is identical.
Every admissible A window contains an adjacent pair, and replacing it by that pair frees
capacity, so the maximal number of A squares is the pair-DP optimum (checked by brute force
over pair vectors).
Checks: m = 3, 4: no survivor.  m = 5: every survivor has all eight capacities = 3 (sum 24 =
2 * 12, so every A window is exactly an adjacent pair and every line is saturated), one extra
with J = {q0,r3} EXACTLY and one with J = {q3,r0} EXACTLY.
Also reproduces the producer's m = 6 control count with the producer's (weaker) window family
(all runs of 2-4 lines, ordered extras): expected 552 for row F1.
Replay: python indep_combinatorics.py   -> 'INDEP COMBINATORICS OK'
"""
from fractions import Fraction as F
from itertools import product

V = F(11689, 2500)
NAMES = ['q0', 'r3', 'q1', 'r2', 'q2', 'r1', 'q3', 'r0']
FORBID = {(0, 7), (0, 6), (1, 7), (1, 6)}


def runs(maxlen=8, forbid=True):
    out = []
    for i in range(8):
        for j in range(i + 1, min(8, i + maxlen)):
            I = tuple(range(i, j + 1))
            if forbid and (j - i >= 4 or any((x, y) in FORBID for x in I for y in I)):
                continue
            out.append(I)
    return out


PIN_MAND = [{1, 2}, {3, 4}, {5, 6}]
PIN_H = [{2}, {3, 4}, {5}]


def cap(H, nH, nR):
    R = V - 4 * H
    best = -1
    for n in range(0, 8):
        tot = H * (n + nH) + R * nR
        if (tot < V) if nR > 0 else (tot <= V):
            best = n
    return best


def caps_of(H, pins, extras):
    out = []
    for L in range(8):
        nH = sum(1 for k in range(3) if L in PIN_H[k])
        nR = sum(1 for k in range(3) if L in pins[k] and L not in PIN_H[k])
        nR += sum(1 for J in extras if L in J)
        out.append(cap(H, nH, nR))
    return out


def pair_vectors(caps, total, first_only=False):
    """all a in Z_{>=0}^7 with line loads a_{k-1}+a_k <= caps[k] (k=0..7), sum = total."""
    res = []
    if min(caps) < 0:
        return res
    def rec(k, prev, acc, tot):
        if first_only and res:
            return
        if k == 7:
            if tot == total and prev <= caps[7]:
                res.append(tuple(acc))
            return
        for x in range(0, caps[k] - prev + 1):
            if tot + x > total:
                break
            rec(k + 1, x, acc + [x], tot + x)
    rec(0, 0, [], 0)
    return res


def survivors(H, m, fam, ordered=False, first_only=False):
    pin_opts = [[I for I in fam if PIN_MAND[k] <= set(I)] for k in range(3)]
    out = []
    ex_iter = (product(fam, repeat=m - 3) if ordered else
               __import__('itertools').combinations_with_replacement(fam, m - 3))
    ex_list = list(ex_iter)
    for pins in product(*pin_opts):
        for ex in ex_list:
            c = caps_of(H, pins, ex)
            if min(c) < 0:
                continue
            pv = pair_vectors(c, 17 - m, first_only)
            if pv:
                out.append((pins, ex, c, pv))
    return out


if __name__ == '__main__':
    fam = runs()
    tabs = []
    for H in (F(1), F(9759, 10000)):
        tabs.append([[cap(H, nH, nR) for nR in range(5)] for nH in range(3)])
    assert tabs[0] == tabs[1], tabs
    print('capacity table (rows nH=0..2, cols nR=0..4):', tabs[0])
    H = F(1)
    for m in (3, 4):
        s = survivors(H, m, fam)
        assert not s, (m, s[:3])
        print('m=%d: no survivor' % m)
    s5 = survivors(H, 5, fam)
    pinsets = set()
    for pins, ex, c, pv in s5:
        assert c == [3] * 8, c
        assert sorted(ex) == [(0, 1), (6, 7)], ex
        for a in pv:
            assert a[0] + a[1] == 3 and a[5] + a[6] == 3
        pinsets.add(tuple(tuple(NAMES[j] for j in P) for P in pins))
    print('m=5: %d survivors, all split tails with J(Y)={q0,r3}, J(X)={q3,r0}, caps all 3; pinned J options:'
          % len(s5), sorted(pinsets))
    # producer's control count (weaker family: all runs of 2-4 lines; ordered extras)
    fam2 = runs(maxlen=4, forbid=False)
    s6 = survivors(H, 6, fam2, ordered=True, first_only=True)
    print('m=6 control with producer family (ordered extras):', len(s6), 'labelled patterns')
    assert len(s6) == 552
    print('INDEP COMBINATORICS OK')
