"""Exact verification of the numerical facts (N1)-(N7) used in the two-diamond lemma
(two 45-degree unit squares in interior cell (1,1), kappa == 1, r = 1, cannot satisfy R).
sqrt2 is enclosed by rationals: R_LO < sqrt2 < R_HI.  Every inequality is checked in the
direction that makes it valid for EVERY value of sqrt2 in the enclosure.
"""
from fractions import Fraction as F
import pairgeom as pg
L, s, d, g = pg.L, pg.S, pg.D, pg.G
D = s + d
R_LO, R_HI = F(141421356, 10**8), F(141421357, 10**8)
assert R_LO**2 < 2 < R_HI**2
checks = []
def chk(name, ok, margin_lo):
    checks.append((name, bool(ok), margin_lo)); print(("OK  " if ok else "FAIL"), name, " margin>=", float(margin_lo))
# f = sqrt2 - gamma in (R_LO-g, R_HI-g); alpha = s + f/2; beta = 2s + d - f/2; beta-alpha = D - f
# lambda_L = s + sqrt2/2 ; lambda_R = 2s + d - sqrt2/2 ; eta = lambda_L - 1 - gamma ; mu = sqrt2 - (D - f) = 2 sqrt2 - D - gamma
# (N1) D - f < sqrt2  <=  D - (R_LO - g) < R_LO
chk("N1: beta-alpha = D-f < sqrt2", D - (R_LO - g) < R_LO, R_LO - (D - (R_LO - g)))
# beta - mu = 2s+d - f/2 - (2 sqrt2 - D - g) ; upper bound uses f >= R_LO-g, sqrt2 >= R_LO
beta_mu_hi = 2*s + d - (R_LO - g)/2 - (2*R_LO - D - g)
lamR_lo = 2*s + d - R_HI/2
chk("N2a: beta-mu < lambda_R", beta_mu_hi < lamR_lo, lamR_lo - beta_mu_hi)
chk("N2b: beta-mu <= 2", beta_mu_hi <= 2, 2 - beta_mu_hi)
alpha_mu_lo = s + (R_LO - g)/2 + (2*R_LO - D - g)
lamL_hi = s + R_HI/2
chk("N3a: alpha+mu > lambda_L", alpha_mu_lo > lamL_hi, alpha_mu_lo - lamL_hi)
chk("N3b: alpha+mu > 1+gamma", alpha_mu_lo > 1 + g, alpha_mu_lo - 1 - g)
lamL_lo = s + R_LO/2
chk("N4: eta = lambda_L-1-gamma > 0", lamL_lo > 1 + g, lamL_lo - 1 - g)
beta_hi = 2*s + d - (R_LO - g)/2
chk("N5: 2(beta-lambda_L) < sqrt2", 2*(beta_hi - lamL_lo) < R_LO, R_LO - 2*(beta_hi - lamL_lo))
chk("N6: D+gamma < 1+sqrt2", D + g < 1 + R_LO, 1 + R_LO - D - g)
lamR_hi = 2*s + d - R_LO/2
chk("N7: 2(lambda_R-lambda_L) < sqrt2", 2*(lamR_hi - lamL_lo) < R_LO, R_LO - 2*(lamR_hi - lamL_lo))
# also record the tuned quantities
print("gamma+d =", g + d, " sqrt2-gamma-d in (", float(R_LO - g - d), ",", float(R_HI - g - d), ")")
print("eta in (", float(lamL_lo - 1 - g), ",", float(lamL_hi - 1 - g), ")")
print("ALL OK:", all(c[1] for c in checks))
