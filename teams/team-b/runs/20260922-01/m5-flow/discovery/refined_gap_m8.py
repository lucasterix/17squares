"""DISCOVERY ONLY: gap-probe refined check for m >= 8 with pinned J filtered by pins."""
import sys
from itertools import product, combinations_with_replacement
from fractions import Fraction as F
import refined_m6_float as RF, refined_gap_float as G, certify_m5 as C
m = int(sys.argv[1]); nAtot = 17 - m
H, R = F(RF.row['H']), C.V - 4 * F(RF.row['H'])
def pin_ok(k, I):
    lo, hi = RF.Pm[k], RF.Pp[k]
    for L in range(8):
        llo, lhi = RF.LINT[L]
        dmin = max(0, llo - hi, lo - lhi); dmax = max(abs(hi - llo), abs(lhi - lo))
        if L in I and dmin >= RF.lRin: return False
        if L not in I and dmax < RF.lRout: return False
    return True
pin_opts = {P: [I for I in C.INTS if C.PIN_R[P] <= set(I) and pin_ok(k, I)] for k, P in enumerate(['P1','P2','P3'])}
print({P: [[C.NAMES[j] for j in I] for I in v] for P, v in pin_opts.items()}, flush=True)
pats = []
for J1, J2, J3 in product(pin_opts['P1'], pin_opts['P2'], pin_opts['P3']):
    for ex in combinations_with_replacement(C.INTS, m - 3):
        caps = []
        for L in range(8):
            nH = sum(1 for P in C.PIN_H if L in C.PIN_H[P])
            nR = sum(1 for P, J in (('P1', J1), ('P2', J2), ('P3', J3)) if L in J and L not in C.PIN_H[P])
            nR += sum(1 for J in ex if L in J)
            caps.append(C.line_cap(H, R, nH, nR))
        if C.max_A(caps) >= nAtot:
            pats.append({'P1': J1, 'P2': J2, 'P3': J3, 'extras': ex, 'caps': caps})
print('m', m, 'combinatorial survivors', len(pats), flush=True)
alive = []; dead = 0
for p in pats:
    Js = [set(p['P1']), set(p['P2']), set(p['P3'])] + [set(J) for J in p['extras']]
    rs = []
    for a in G.pair_avecs(p['caps'], nAtot):
        res, bx = G.feasible(Js, a, max_nodes=2000000)
        if res != 'INFEASIBLE':
            rs.append((res, a, bx))
    if rs: alive.append((p, rs))
    else: dead += 1
print('dead', dead, 'alive/undecided', len(alive), flush=True)
for p, rs in alive[:30]:
    print([C.NAMES[j] for j in p['P1']], [C.NAMES[j] for j in p['P2']], [C.NAMES[j] for j in p['P3']],
          [[C.NAMES[j] for j in J] for J in p['extras']], p['caps'],
          [(r[0], r[1], ['%.4f-%.4f' % t for t in r[2]]) for r in rs[:2]], flush=True)
