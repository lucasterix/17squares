"""xa_negctl.py -- negative controls of the auditor's own tools (all must behave as stated).
 1. certifier: a small chunk around the exact [18,19] counterexample point (xa_witness_18_19.py) at
    theta = 81/250 must FAIL (no leaf containing the point can be accepted, since I_W(K) <= I_W(Q) < theta);
    the same chunk at theta = 39/125 must PASS.
 2. orthant checker: (43/4 ; 9^16) with WA (deficit 1.036) and (11, 11, 11, 11 ; 9^13) must NOT be excluded;
    lowering the WA [8,9] theta to 0.9 (hypothetical override) must break (21/2 ; 9^16)."""
import os
from fractions import Fraction as Fr
from xa_kernel import Band, load_weight, u_below, u_above
import xa_cert, xa_profile
HERE = os.path.dirname(os.path.abspath(__file__))
X, _ = load_weight(xa_profile.WEIGHTS['WA']); B = Band(X)
zx, zy = Fr(133795539, 10 ** 8), Fr(132157632, 10 ** 8)
u1, u2 = u_below(Fr(189, 10)), u_above(19)
r1 = xa_cert.certify_chunk(B, Fr(81, 250), u1, u2, zx, zy, Fr(1, 2000), max_nodes=20000)
r2 = xa_cert.certify_chunk(B, Fr(39, 125), u1, u2, zx, zy, Fr(1, 2000))
print(f'certifier at 81/250 around the counterexample: {r1["status"]} (nodes {r1["nodes"]}); at 39/125: {r2["status"]} (leaves {r2["leaves"]})')
ok = r1['status'] == 'FAIL' and r2['status'] == 'PASS'
bins, top = xa_profile.curve(xa_profile.own_bins('WA'))
def tot(ys, bins, top):
    ys = (ys + [ys[-1]] * 17)[:17]
    js = sum(1 for y in ys if y > Fr(25, 2))
    return sum(xa_profile.bound(bins, top, y) for y in ys[:min(17, 9 + js)])
t1 = tot([Fr(43, 4)] + [Fr(9)] * 16, bins, top)
t2 = tot([Fr(11)] * 4 + [Fr(9)] * 13, bins, top)
lowered = [(a, b, (Fr(9, 10) if a == 8 else th), n, w, s) for (a, b, th, n, w, s) in bins]
t3 = tot([Fr(21, 2)] + [Fr(9)] * 16, sorted(lowered), top)
print(f'(43/4; 9^16): {float(t1):.4f} (must be >= 1: {t1 >= 1});  (11^4; 9^13): {float(t2):.4f} (>= 1: {t2 >= 1});  '
      f'(21/2; 9^16) with WA[8,9] lowered to 0.9: {float(t3):.4f} (>= 1: {t3 >= 1})')
ok &= t1 >= 1 and t2 >= 1 and t3 >= 1
print('XA NEGATIVE CONTROLS:', 'PASS' if ok else 'FAIL')
