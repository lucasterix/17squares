"""Theorem leaves for the tied B&B (proposal of the solo lead, 29.09.2026, an_cloud/THEOREM_LEAVES_FUER_CLOUD.md).

MT23 (certificates/cert_maxtilt23.json): every packing of 17 unit squares in side <= T has a square
with half-angle tilt tan(theta/2) > 203453/10^6.
TT14 (certificates/cert_twotilt14.json): every such packing has at least two squares with
tan(theta/2) > 24557/200000.
A tied class with chain piece FULL[k0:k1] only contains squares with tan(theta/2) <= t1(k1), the
upper end of interval k1-1 (D4 images keep the tilt).  A node whose classes satisfy
  MT23: t1 < 203453/10^6 for every class with n >= 1, or
  TT14: sum of n over classes with t1 > 24557/200000 is <= 1, or
  FT4:  sum of n over classes with t1 >= x + x^3/3 (x = 8727/200000) is <= 3
contains no packing (the node's packings are packings at side T, FRAMEWORK section 0).  Pure integer /
rational comparison; the tree replay (tbnb_certify.py) re-checks it with its own exact chain."""
from fractions import Fraction as F

THEOREMS = {
    'thm_MT23': dict(cert='cert_maxtilt23.json', sha256='671604ae183f7140a4e4f14649c59cfabe6c566f0a092f474e9bc3bc0f4b4d3b', verify='verify_maxtilt23.json', key='tmax', t=F(203453, 10**6)),
    'thm_TT14': dict(cert='cert_twotilt14.json', sha256='e6ba0e993b8839bebed4f6dc8ffaf4720c15f4fe2f3ed955dc22068a93ef28ae', verify='verify_twotilt14.json', key='tlo', t=F(24557, 200000)),
    # FOUR-TILT (solo lead, an_cloud/FOURTILT_LEAF_FUER_CLOUD.md; certificate g2 class charge, side 11689/2500 > T):
    # every packing at side <= 11689/2500 has >= 4 squares with tilt > 8727/100000 rad.  With x = 8727/200000,
    # tan(x) > x + x^3/3, so t1 <= x + x^3/3 implies tilt 2 atan(t1) < 8727/100000 rad (rigorous rational bound).
    'thm_FT4': dict(cert='fourtilt_5deg_V.json', sha256='0d5ad2da35247851d5ecace2cb1145470799425872f4e4755464e7192ea47888', verify=None, key=None,
                    t=F(8727, 200000) + F(8727, 200000) ** 3 / 3),
}


def theorem_leaf(classes, t1):
    """classes: list of dicts with n, k0, k1; t1(k1) -> exact upper tan(theta/2) of the class chain.
    Returns the theorem name or None."""
    # the node claim puts each of the 17 squares in exactly one class (review S2): required here
    assert sum(c['n'] for c in classes) == 17, 'theorem leaf needs a complete profile (sum n_k = 17)'
    act = [c for c in classes if c['n'] >= 1]
    if act and all(t1(c['k1']) < THEOREMS['thm_MT23']['t'] for c in act):
        return 'thm_MT23'
    if sum(c['n'] for c in act if t1(c['k1']) > THEOREMS['thm_TT14']['t']) <= 1:
        return 'thm_TT14'
    if sum(c['n'] for c in act if t1(c['k1']) >= THEOREMS['thm_FT4']['t']) <= 3:
        return 'thm_FT4'
    return None
