"""sanity check of check_tree_v2's rigorous endpoint trigonometry (mpmath.iv) against numpy/libm and against
python-flint arb on 20000 random floats in [-0.001, 1.5708]: every enclosure must contain the arb midpoint,
have width <= 4 ulp, and contain numpy's value within 1 ulp. Exit 0 iff all hold."""
import sys, numpy as np
sys.path.insert(0, '.')
import check_tree_v2 as V
from flint import arb, ctx
ctx.prec = 120
rng = np.random.default_rng(5)
x = np.unique(rng.uniform(-0.001, 1.5708, 20000))
T = V.TRIG.lookup(x)
bad = 0; maxw = 0
for i, xi in enumerate(x):
    a = arb(float(xi)); c = a.cos(); s = a.sin()
    for (lo, hi), ref, npv in (((T[i, 0], T[i, 1]), c, np.cos(xi)), ((T[i, 2], T[i, 3]), s, np.sin(xi))):
        mid = float(ref.mid())
        ulp = np.spacing(abs(mid))
        ok = (lo <= mid <= hi) and (hi - lo <= 4*ulp) and (np.nextafter(lo, -np.inf) <= npv <= np.nextafter(hi, np.inf))
        # arb enclosure strictly inside [lo, hi] as a check of rigor
        ok &= bool(ref.lower() >= lo) and bool(ref.upper() <= hi)
        maxw = max(maxw, (hi - lo)/ulp)
        bad += (not ok)
print(f"{len(x)} points, {2*len(x)} enclosures; failures {bad}; max width {maxw:.1f} ulp")
sys.exit(0 if bad == 0 else 1)
