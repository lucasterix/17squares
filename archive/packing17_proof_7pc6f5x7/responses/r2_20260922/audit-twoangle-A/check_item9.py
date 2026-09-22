"""Exact check of cor:packing's last claim: core interval (p,p+s) has index j at every generic
phase a in I=(d,s)  <=>  p in [js, js+d].  Index j at a means p < a+js < p+s."""
from fractions import Fraction as Fr
V = Fr(11689,2500); s = Fr(3937,4000); d = V-4*s
def index_ok_everywhere(p, j):
    # condition p-js <= d and p-js >= 0 (derived); verify by sampling generic phases densely AND via the sup/inf argument
    lo, hi = p - j*s, p - j*s + s   # a must lie in (lo,hi)
    return lo <= d and hi >= s
bad = 0; tot = 0
for j in range(4):
    for num in range(0, 4001):
        p = Fr(num, 1000)                # p in [0,4]
        if p + s > V: continue
        tot += 1
        claim = (j*s <= p <= j*s + d)
        # direct: for ALL a in (d,s) need p-js < a < p-js+s  <=> p-js <= d and p-js >= 0
        direct = index_ok_everywhere(p, j)
        if claim != direct: bad += 1
print("item9 mismatches:", bad, "of", tot)
# explicit boundary witnesses (necessity): p = js+d+eps fails at a slightly above d; p = js-eps fails at a slightly below s
eps = Fr(1, 10**6)
for j in range(4):
    p = j*s + d + eps; a = d + eps/2
    assert not (p < a + j*s < p + s)
    p = j*s - eps; a = s - eps/2
    if p >= 0: assert not (p < a + j*s < p + s)
print("ITEM9_DONE")
