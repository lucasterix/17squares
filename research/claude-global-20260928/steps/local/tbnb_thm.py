"""Theorem leaves for the tied B&B (proposal of the solo lead, 29.09.2026, an_cloud/THEOREM_LEAVES_FUER_CLOUD.md).

MT23 (certificates/cert_maxtilt23.json): every packing of 17 unit squares in side <= T has a square
with half-angle tilt tan(theta/2) > 203453/10^6.
TT14 (certificates/cert_twotilt14.json): every such packing has at least two squares with
tan(theta/2) > 24557/200000.
A tied class with chain piece FULL[k0:k1] only contains squares with tan(theta/2) <= t1(k1), the
upper end of interval k1-1 (D4 images keep the tilt).  A node whose classes satisfy
  MT23: t1 < 203453/10^6 for every class with n >= 1, or
  TT14: sum of n over classes with t1 > 24557/200000 is <= 1
contains no packing (the node's packings are packings at side T, FRAMEWORK section 0).  Pure integer /
rational comparison; the tree replay (tbnb_certify.py) re-checks it with its own exact chain."""
from fractions import Fraction as F

THEOREMS = {
    'thm_MT23': dict(cert='cert_maxtilt23.json', sha256_prefix='671604ae', key='tmax', t=F(203453, 10**6)),
    'thm_TT14': dict(cert='cert_twotilt14.json', sha256_prefix='e6ba0e99', key='tlo', t=F(24557, 200000)),
}


def theorem_leaf(classes, t1):
    """classes: list of dicts with n, k0, k1; t1(k1) -> exact upper tan(theta/2) of the class chain.
    Returns the theorem name or None."""
    act = [c for c in classes if c['n'] >= 1]
    if act and all(t1(c['k1']) < THEOREMS['thm_MT23']['t'] for c in act):
        return 'thm_MT23'
    if sum(c['n'] for c in act if t1(c['k1']) > THEOREMS['thm_TT14']['t']) <= 1:
        return 'thm_TT14'
    return None
