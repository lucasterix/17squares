"""Independent exact E1V control for CM9X (adversary cm9-evade-adv).

Input: teams/team-b/runs/20260922-01/struct-extremal/e1v_certificate.json at commit 8788a6b
(read with `git show`, local repository only).  Exact Fractions only.

Replay (repository root):  python teams/team-b/runs/20260923-01/cm9-evade-adv/adv_e1v.py
Checks: E1V admissible at L = V (which orientation convention), m, all five-chains in x and y,
pinned-square widths, narrow five-chains, CM9-type probe order and gaps, four-probe masses,
Theorem 1(i) (incl. wall refinement) on every square/chain incidence, counts of mass < 1 and
of narrow squares with mass 0; and the line-capacity kernels on E1V (positive control).
"""
import itertools
import json
import os
import subprocess
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from adv_kernel import (Sq, W, V, K, contained, sat_overlap, proj_disjoint, max_disjoint,
                        chord_axis, cm9_probes, phi, family_check, boxes_disjoint, ffmt)

PATH = 'teams/team-b/runs/20260922-01/struct-extremal/e1v_certificate.json'
raw = subprocess.run(['git', 'show', '8788a6b:' + PATH], capture_output=True, check=True).stdout
d = json.loads(raw.decode('utf-8'))
assert F(d['V']) == V
rows = d['squares_E1V']

res = {}
for sgn in (1, -1):
    sqs = [Sq(r['half_angle_tangent'], r['cx'], r['cy'], sgn, r['i']) for r in rows]
    cont = all(contained(s, V) for s in sqs)
    ov = [(i, j) for i in range(17) for j in range(i + 1, 17) if sat_overlap(sqs[i], sqs[j])]
    res[sgn] = (cont, ov)
    print(f'convention sgn={sgn:+d}: contained={cont}, overlapping pairs={len(ov)}')
good = [s for s in (1, -1) if res[s][0] and not res[s][1]]
assert good == [1], good
sqs = [Sq(r['half_angle_tangent'], r['cx'], r['cy'], 1, r['i']) for r in rows]
FAILS = []


def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c:
        FAILS.append(m)


wide = [s.idx for s in sqs if s.w > W]
narrow = [s for s in sqs if s.w <= W]
ok(len(wide) == 7, f'E1V admissible under sgn=+1 only; m = {len(wide)} wide squares {wide}')
ok(all(boxes_disjoint(sqs[i], sqs[j]) for i in range(17) for j in range(i + 1, 17)), 'boxes pairwise disjoint')
ok(max_disjoint(narrow, 0) <= 4 and max_disjoint(narrow, 1) <= 4,
   f'narrow squares contain no five-chain (max disjoint x/y = {max_disjoint(narrow, 0)}/{max_disjoint(narrow, 1)})')

chains = []
for axis in (0, 1):
    for comb in itertools.combinations(range(17), 5):
        if all(proj_disjoint(sqs[i], sqs[j], axis) for i, j in itertools.combinations(comb, 2)):
            chains.append((axis, sorted(comb, key=lambda i: sqs[i].C[axis])))
nx = sum(1 for a, _ in chains if a == 0)
ok(len(chains) == 144, f'five-chains: {len(chains)} total ({nx} along x, {len(chains) - nx} along y)')
ok(all(any(sqs[i].w > W for i in ch[1:4]) for _, ch in chains), 'every five-chain has a wide pinned square')

n_inc = n_lt1 = n_zero_narrow = n_eq = 0
max_gap = F(0)
bad_order = 0
bad_thm = 0
min_narrow_mass = None
for axis, ch in chains:
    u1, u2, u3 = (sqs[i].C[axis] for i in ch[1:4])
    pr = cm9_probes(u1, u2, u3)
    if not (0 < pr[0] < pr[1] < pr[2] < pr[3] < V):
        bad_order += 1
        continue
    gaps = [pr[k + 1] - pr[k] for k in range(3)]
    max_gap = max(max_gap, max(gaps))
    cells = [(F(0), pr[0])] + [(pr[k], pr[k + 1]) for k in range(3)] + [(pr[3], V)]
    for s in sqs:
        n_inc += 1
        M = sum((chord_axis(s, axis, p) for p in pr), F(0))
        if s.w <= W:
            min_narrow_mass = M if min_narrow_mass is None else min(min_narrow_mass, M)
        if M < 1:
            n_lt1 += 1
            if s.w <= W and M == 0:
                n_zero_narrow += 1
            p = s.C[axis]
            ks = [k for k, (lo, hi) in enumerate(cells) if lo < p < hi]
            if len(ks) != 1:
                bad_thm += 1
                continue
            k = ks[0]
            lo, hi = cells[k]
            if 1 <= k <= 3:
                bd = phi(s.w, hi - lo)
            else:
                a = (p - s.w / 2) if k == 0 else (V - p - s.w / 2)
                bd = (2 * s.w - 2 * (hi - lo) + 2 * a) / (s.w ** 2 - 1)
                bad_thm += not (bd >= phi(s.w, hi - lo))
            bad_thm += not (M >= bd)
            n_eq += (M == bd)
ok(bad_order == 0, 'CM9-type probes ordered 0<q0<q1<q2<q3<V for every chain')
ok(n_inc == 2448 and bad_thm == 0,
   f'Theorem 1(i) on all {n_inc} incidences: {n_lt1} with M<1, {n_eq} with equality, {n_zero_narrow} narrow with M=0')
ok(F(10280, 10 ** 4) < max_gap < F(10282, 10 ** 4), f'max consecutive probe gap {ffmt(max_gap, 5)}')
print(f'INFO min four-probe mass of a narrow square over all chains: {min_narrow_mass}')

for fam in ('V', 'H', 'D+', 'D-'):
    sl, where, sup = family_check(sqs, fam, V)
    ok(sl >= 0, f'E1V line family {fam}: min slack {ffmt(sl, 8)} (sup chord sum {ffmt(sup, 6)})')

print('ADV E1V: ALL CHECKS PASS' if not FAILS else f'ADV E1V: FAILURES {FAILS}')
