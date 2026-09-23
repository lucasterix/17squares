"""DISCOVERY ONLY: m = 7 (and m = 6 re-run) with unordered extras and the tightened
refined check of refined_m6_float.py (row F1 unless ROW given).
usage: python refined_m7_float.py M [ROWINDEX]"""
import sys
from itertools import product, combinations_with_replacement
from fractions import Fraction as F
import refined_m6_float as RF
import certify_m5 as C

m = int(sys.argv[1])
nA = 17 - m
H, R = F(RF.row['H']), C.V - 4 * F(RF.row['H'])
pin_opts = {P: [I for I in C.INTS if C.PIN_R[P] <= set(I)] for P in C.PIN_R}
pats = []
for J1, J2, J3 in product(pin_opts['P1'], pin_opts['P2'], pin_opts['P3']):
    for ex in combinations_with_replacement(C.INTS, m - 3):
        caps = []
        for L in range(8):
            nH = sum(1 for P in C.PIN_H if L in C.PIN_H[P])
            nR = sum(1 for P, J in (('P1', J1), ('P2', J2), ('P3', J3)) if L in J and L not in C.PIN_H[P])
            nR += sum(1 for J in ex if L in J)
            caps.append(C.line_cap(H, R, nH, nR))
        if C.max_A(caps) >= nA:
            pats.append({'P1': J1, 'P2': J2, 'P3': J3, 'extras': ex, 'caps': caps})
print('m', m, 'combinatorial survivors (extras unordered):', len(pats), flush=True)
dead = 0; alive = []
for p in pats:
    Js = [set(p['P1']), set(p['P2']), set(p['P3'])] + [set(J) for J in p['extras']]
    res_all = []
    for n in RF.pair_vectors(p['caps'], nA):
        res, bx = RF.feasible_pattern(Js, [0, 1, 2], n, max_nodes=300000)
        res_all.append((res, n, bx))
    if all(r[0] == 'INFEASIBLE' for r in res_all):
        dead += 1
    else:
        alive.append((p, [r for r in res_all if r[0] != 'INFEASIBLE']))
print('refined-dead', dead, 'alive/undecided', len(alive), flush=True)
for p, rs in alive[:25]:
    print([C.NAMES[j] for j in p['P1']], [C.NAMES[j] for j in p['P2']], [C.NAMES[j] for j in p['P3']],
          [[C.NAMES[j] for j in J] for J in p['extras']], p['caps'],
          [(r[0], r[1], ['%.4f-%.4f' % t for t in r[2]] if r[2] else None) for r in rs[:2]])
