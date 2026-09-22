"""Controls for the exact test (R5): (a) positive control -- with the 24 pinned rectangles DISABLED, the test must FAIL at
(18 deg, 18 deg) in cell (1,1) (TA1 itself does not exclude this pair: slack ~0.069); (b) with rectangles enabled it must pass;
(c) at (0 deg, 45 deg) cell (0,0) with rectangles disabled and a tiny box the margin must be ~2e-5 (TA1's razor-thin axis case)."""
import exact_core as E
from fractions import Fraction as Fr
import math
def ubox(deg, h):
    u = Fr(math.tan(math.radians(deg)/2)).limit_denominator(10**5); return (u-h, u+h)
orig = E.class_rects
h = Fr(1, 200000)
for name, disable in (("rects DISABLED", True), ("rects ENABLED", False)):
    E.class_rects = (lambda k, r: []) if disable else orig
    for (k, r, t1, t2) in ((1, 1, 18.0, 18.0), (0, 0, 0.0, 45.0), (0, 1, 1.0, -44.0)):
        a, b = ubox(t1, h); c, e = ubox(t2, h)
        ok, info = E.robust_test(k, r, a, b, c, e)
        m = float(info['worst'][0]) if 'worst' in info else None
        print(f"{name}: cell ({k},{r}) angles ({t1},{t2}) box half-width {float(h):.1e}: excluded={ok} status={info['status']} margin={m}")
E.class_rects = orig
