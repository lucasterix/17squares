"""as_controls.py -- negative/positive controls for the area-scope checkers (each line must print True)."""
from fractions import Fraction as Fr
from as_geom import in_int, in_diamond, rect_disjoint_diamond, rect_inside_int, rect_disjoint_int
import as_ug, as_map
V = Fr(11689, 2500); S = Fr(3937, 4000); D = V - 4 * S; H = S - D; O = D + H / 2
BAND = {(k, l): ((D + k * S, S + k * S), (D + l * S, S + l * S)) for k in range(4) for l in range(4)}
res = []
# C1: a 45-degree square at a band-cell centre meets band cells (the M1 checker must not accept it)
res.append(('C1 E45 at band centre meets a band cell', not all(rect_disjoint_diamond(BAND[k], (O, O)) for k in BAND)))
# C2: axis square centred at the band-cell centre covers 4 gap-centre points (so count 1 in M1 is a real property)
gp = [(D / 2 + a * S, D / 2 + b * S) for a in range(5) for b in range(5)]
res.append(('C2 axis square at (o,o) covers 4 gap-centre points', sum(1 for P in gp if in_int(P, ((O, O), Fr(1), Fr(0)))) == 4))
# C3: UG hypothesis is necessary: at the ZB period s (d > 1/sqrt2) the corner-probe lemma fails:
#     a 45-degree square at the gap-cell centre (s + d/2, s + d/2) contains no corner-phase probe of period s
lat = as_ug.corner_lattices(V, S)
res.append(('C3 period s: admissible() rejects (d > 1/sqrt2)', not as_ug.admissible(V, S)))
res.append(('C3 period s: E45 at gap centre has corner count 0', sum(as_ug.counts((S + D / 2, S + D / 2), lat, diamond=True)) == 0))
# C4: s' = 99/100 gives d' > 1/sqrt2 -> rejected
res.append(("C4 s'=99/100 rejected", not as_ug.admissible(V, Fr(99, 100))))
# C5: map rules: (21/2 ; 9^16) excluded by ZB60 only among candidates; (43/4 ; 9^16) not excluded (ZB negative control)
P1 = as_map.profile([Fr(21, 2)], 9, 16, 9); P2 = as_map.profile([Fr(43, 4)], 9, 16, 9)
h1, _ = as_map.classify(P1, as_map.RULES_ACC + as_map.RULES_CAND); h2, u2 = as_map.classify(P2, as_map.RULES_ACC + as_map.RULES_CAND)
res.append(('C5 (21/2;9^16) excluded by ZB60', 'ZB60' in h1))
res.append(('C5 (43/4;9^16) not excluded', h2 == [] and u2 == []))
# C6: (9;9^16) excluded by CM9 (accepted) ; (6,6,6;1/64rad^14) not excluded by H16R3 but ... sanity of H16: (45;5^16) excluded by H16R3
P3 = as_map.profile([9], 9, 16, 9); P4 = as_map.profile([45], 5, 16, 5)
res.append(('C6 (9;9^16) excluded by CM9', 'CM9' in as_map.classify(P3, as_map.RULES_ACC)[0]))
res.append(('C6 (45;5^16) excluded by H16R3', 'H16R3' in as_map.classify(P4, as_map.RULES_ACC)[0]))
for n, r in res: print(n, r)
print('AREA-SCOPE CONTROLS: ALL PASS' if all(r for _, r in res) else 'AREA-SCOPE CONTROLS: FAIL')
