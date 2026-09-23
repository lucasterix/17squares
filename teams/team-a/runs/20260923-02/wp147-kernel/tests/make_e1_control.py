"""Build the E1 negative-control certificate: the frozen points shifted by delta = 670/2^14 in a
container of side L'' = 76604/2^14 = 4.675537109375 > U = 4.67553009360455... (E1).
(A) still passes (the shift commutes with all eight symmetries; the total weight is unchanged), so if
the continuum check (B) also passed, Theorem W would give s_17 >= L'' > U, contradicting the exact
construction E1 (s_17 <= U).  Hence a sound checker MUST report NOT VERIFIED for this input.
The comparison U < L'' uses U < 4.6756 from E1's recorded bracket (4.6755, 4.6756) only if needed;
here we check 76604/16384 > 46755301/10^7 > U with U < 4.67553010 from the 60-digit value."""
import os, sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__)); KDIR = os.path.dirname(HERE)
sys.path.insert(0, KDIR)
import wp_indep as W
K, Lint, W0, pts, sha = W.load(os.path.join(KDIR, "inputs", "WP_L1176_256.txt"))
Lnew = 76604
d = (Lnew - Lint) // 2
assert 2 * d == Lnew - Lint and d == 670
out = os.path.join(KDIR, "controls", "E1_shift_L76604.txt")
with open(out, "w") as f:
    f.write("%d %d %d %d\n" % (K, Lnew, W0, len(pts)))
    for (x, y, w) in pts:
        f.write("%d %d %d\n" % (x + d, y + d, w))
Lpp = F(Lnew, 2 ** K)
U_upper = F(467553010, 10 ** 8)       # U = 4.67553009360455... < 4.67553010
print("L'' =", Lpp, "=", float(Lpp), "; L'' > 4.67553010 > U:", Lpp > U_upper)
ok, det = W.exact_checks(K, Lnew, W0, [(x + d, y + d, w) for (x, y, w) in pts])
print("exact checks (A) on the shifted certificate:", "PASS" if ok else "FAIL", det["errors"][:2])
print("written", out, W.file_sha256(out))
