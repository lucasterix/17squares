import numpy as np, sys
from fractions import Fraction as F
from kload import load, build
from sweep import min_charge
c, xy, weights, triggers, tw, Ln, A = load()
fs, W = build(xy, weights, triggers, tw)
ents = c['entries']
idx = int(sys.argv[1])
a, b, t, B = [F(x) for x in ents[idx]]
th = 2*np.arctan(float(t)); ths=[2*np.arctan(float(a)), 2*np.arctan(float(b))]
r = min(0.5*(np.cos(x)+np.sin(x)) for x in ths)
bn = float(B/A)/2
val, p = min_charge(fs, W, Ln, th, bn, r)
print('sweep min', val, 'at', p, 'r', r, 'Ln', Ln)
# direct evaluation
x0, y0, _ = p
cth, sth = np.cos(th), np.sin(th)
def direct(x0, y0):
    dx = xy[:,0]-x0; dy = xy[:,1]-y0
    u = cth*dx+sth*dy; v = -sth*dx+cth*dy
    cap = (np.abs(u)<=bn)&(np.abs(v)<=bn)
    tot = sum(w for i,w in enumerate(weights) if w and cap[i])
    for (tri,k,co,rules),w in zip(triggers,tw):
        if not w: continue
        m = [bool(cap[s]) for s in tri]
        if rules:
            f = any(all((not (mk>>i)&1) or m[i] for i in range(len(tri))) for mk in rules)
        else:
            f = sum(cc for cc,mm in zip(co,m) if mm) >= k
        if f: tot += w
    return tot, cap.sum()
print('direct at argmin', direct(x0,y0))
print('legal?', r <= x0 <= Ln-r, r <= y0 <= Ln-r)
# scan small neighbourhood
best=None
for dxx in np.linspace(-0.002,0.002,9):
    for dyy in np.linspace(-0.002,0.002,9):
        v_=direct(x0+dxx,y0+dyy)[0]
        if best is None or v_<best[0]: best=(v_,dxx,dyy)
print('local direct min', best)
