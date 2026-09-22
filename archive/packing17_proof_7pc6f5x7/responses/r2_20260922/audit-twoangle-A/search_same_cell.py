"""COMPUTED (eye only, float): search for two unit squares with w(t_i) <= 1.21 whose fat intervals
(vertical AND horizontal chords > gamma) both lie inside one D x D cell [0,D]^2 (translating k=r=0),
with disjoint interiors (SAT).  The theorem says this is impossible; the margin is ~5e-5 in the
inf-norm centre distance, so we report the best (least-overlapping) configuration found."""
import math, random
V = 11689/2500; s = 3937/4000; d = V - 4*s; g = V - 4; D = s + d; W = 1.21
tW = math.asin(W/math.sqrt(2)) - math.pi/4
def w(t): return math.cos(t) + math.sin(t)
def f(t): return w(t) - g*(w(t)**2 - 1)
def sep_margin(z1, th1, z2, th2):
    # max over the 4 edge normals of (|n.dz| - halfwidth sum); >=0 means interiors disjoint
    dz = (z2[0]-z1[0], z2[1]-z1[1]); best = -1e9
    for th, oth in ((th1, th2), (th2, th1)):
        for n in ((math.cos(th), math.sin(th)), (-math.sin(th), math.cos(th))):
            dl = th - oth
            hw = 0.5 + 0.5*(abs(math.cos(dl)) + abs(math.sin(dl)))
            best = max(best, abs(n[0]*dz[0] + n[1]*dz[1]) - hw)
    return best
random.seed(7)
best = -1e9; bestcfg = None
for it in range(400000):
    t1 = random.uniform(0, tW) if it % 3 else tW
    t2 = random.uniform(0, tW) if it % 5 else tW
    th1 = random.choice([t1, -t1]); th2 = random.choice([t2, -t2])
    f1, f2 = f(t1), f(t2)
    # centres: fat intervals inside [0,D] in both coordinates
    x1 = random.uniform(f1/2, D - f1/2); y1 = random.uniform(f1/2, D - f1/2)
    x2 = random.uniform(f2/2, D - f2/2); y2 = random.uniform(f2/2, D - f2/2)
    if it % 2 == 0:  # push to corners
        x1, y1 = f1/2, f1/2; x2, y2 = D - f2/2, D - f2/2
        if it % 4 == 0: y1, y2 = D - f1/2, f2/2
    m = sep_margin((x1, y1), th1, (x2, y2), th2)
    if m > best: best = m; bestcfg = (t1, t2, th1, th2, x1, y1, x2, y2)
print("best separation margin found (must be < 0 if theorem holds): %.3e" % best)
print("best cfg (deg, coords):", [round(math.degrees(bestcfg[0]),4), round(math.degrees(bestcfg[1]),4)], [round(v,6) for v in bestcfg[2:]])
# analytic extreme: both at tW, same orientation, diagonal placement
t = tW; f0 = f(t)
print(" analytic: 1/W - (D - f0) = %.3e  (needed minus available inf-distance)" % (1/W - (D - f0)))
print("SEARCH_DONE 400000/400000")
