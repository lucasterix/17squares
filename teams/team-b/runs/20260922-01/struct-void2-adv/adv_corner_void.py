"""A8c (exact): at a sample corner point of every E1V / E1R corner class found by adv_corner_scan.py,
re-verify the literal Cor. 8 clean-corner definition and measure the covered area of K' (and of the
kappa_s region).  Repaired-clean corners must give 0; literal-only ('bogus') corners show the defect
of Theorem 3 (i)/(ii) on an actual admissible packing at L = V.
Replay: python teams/team-b/runs/20260922-01/struct-void2-adv/adv_corner_void.py
"""
from fractions import Fraction as F
from adv_kernel import load_e1v, load_e1r, verts, inter_area, area, V, fl
from adv_regions import KPL, to_glob, local_orientation, tri_region
import adv_corner_scan as SCAN
from adv_cor8_family import verify_corner

FAIL = []
for label, loader in (('E1V', load_e1v), ('E1R', load_e1r)):
    sq = loader()
    print(f'A8c {label}: covered area of K\' at a sample point of each literal clean-corner class')
    for cl in SCAN.scan(sq, V, label, verbose=False):
        pc = max(cl['pieces'], key=area)
        c = (sum(p[0] for p in pc) / len(pc), sum(p[1] for p in pc) / len(pc))
        ok, meet, hm = verify_corner(sq, V, c, cl['sx'], cl['sy'], cl['A'], cl['B'])
        Kg = to_glob(KPL, c, cl['sx'], cl['sy'])
        cov = sum(inter_area(verts(q), Kg) for q in sq)
        ors = {local_orientation(q, cl['sx'], cl['sy']) for q in sq if q['i'] in meet}
        covs = None
        if len(ors) == 1 and None not in ors:
            cp, sp = ors.pop()
            Tg = to_glob(tri_region(cp, sp), c, cl['sx'], cl['sy'])
            covs = sum(inter_area(verts(q), Tg) for q in sq)
        legit = not hm
        if not ok or (legit and (cov != 0 or (covs is not None and covs != 0))) or (not legit and cov == 0):
            FAIL.append((label, cl['A'], cl['B']))
        print(f'    ({cl["sx"]:+d},{cl["sy"]:+d}) R1 in {cl["A"]!s:>4}, R2 in {cl["B"]!s:>4}, c=({float(c[0]):.5f},{float(c[1]):.5f}):'
              f' literal-clean={ok}, box met by {meet}, holders in box {hm}; covered area of K\' {fl(cov)}'
              f' (kappa {fl(F(537289, 2867200))}), of the kappa_s region {fl(covs) if covs is not None else "-"}'
              f' -> {"valid, void" if legit else "DEFECT: certified kappa/kappa_s exceeds actual void"}')
print('A8c', 'PASS (repaired corners void, literal-only corners covered)' if not FAIL else f'FAIL {FAIL}')
