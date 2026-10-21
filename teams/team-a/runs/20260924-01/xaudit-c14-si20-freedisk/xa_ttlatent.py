"""xa_ttlatent.py -- exact check of a LATENT defect in the producer's T-T separation bound (fd_core.phi_rel_low,
re-implemented here from its documented formula, not imported).  For OPPOSITE signs the relative angle is
D = t1 + t2, which reaches pi/2 when both tilts are near pi/4; the box formula takes the min of |cos D|+|sin D| over
the four tilt-box corners, but when a box extends to MMAX > sqrt2-1 the corner D exceeds pi/2, where
|cos|+|sin| has its minimum 1 at pi/2 in between.  Exhibits rational tilts m1 = m2 < sqrt2-1 (actual tilts in
(1/64, pi/4]) with |cos D|+|sin D| < the bound.  The final certificate has NO pair-tilt job (checked by
xa_verify.py cover), so this does not affect SI20FD."""
from fractions import Fraction as Fr
MMAX = Fr(41422, 100000)
cm = lambda m: (1 - m * m) / (1 + m * m)
am = lambda m: 2 * m / (1 + m * m)


def phi_rel_low_formula(b1, b2, g1, g2):
    vals, signs = [], []
    for m1 in b1:
        for m2 in b2:
            c1, a1, c2, a2 = cm(m1), am(m1), cm(m2), am(m2)
            cosD = c1 * c2 + g1 * g2 * a1 * a2
            sinD = g1 * a1 * c2 - g2 * c1 * a2
            vals.append(abs(cosD) + abs(sinD)); signs.append(sinD)
    if min(signs) <= 0 <= max(signs):
        return Fr(1)
    return max(Fr(1), min(vals))


b = (Fr(41, 100), MMAX)
low = phi_rel_low_formula(b, b, 1, -1)
m = Fr(4142135, 10 ** 7)
assert m * m + 2 * m < 1            # m < sqrt2 - 1: tilt 2 atan m < pi/4
c, a = cm(m), am(m)
cosD = c * c - a * a; sinD = 2 * a * c   # D = t1 + t2 (signs +,-: sg1 t1 - sg2 t2 = t1 + t2)
true = abs(cosD) + abs(sinD)
print("formula bound %.9f, actual |cos D|+|sin D| at m1=m2=%s: %.9f, violation %s" % (
    float(low), m, float(true), true < low))
assert true < low
print("XA TT-LATENT: bound exceeds an actual value (latent, unused in the certificate)")
