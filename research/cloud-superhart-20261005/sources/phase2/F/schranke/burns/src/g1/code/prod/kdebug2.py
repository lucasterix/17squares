import numpy as np, sys
from fractions import Fraction as F
from kload import load, build
c, xy, weights, triggers, tw, Ln, A = load()
fs, W = build(xy, weights, triggers, tw)
ents = c['entries']; idx = 1940
a, b, t, B = [F(x) for x in ents[idx]]
th = 2*np.arctan(float(t)); bn = float(B/A)/2
cth, sth = np.cos(th), np.sin(th)
u0,u1,v0,v1,ww = fs.boxes(th, bn, W)
def boxcharge(x0,y0):
    cu = cth*x0+sth*y0; cv = -sth*x0+cth*y0
    m = (u0<=cu)&(cu<=u1)&(v0<=cv)&(cv<=v1)
    return ww[m].sum()
def direct(x0, y0):
    dx = xy[:,0]-x0; dy = xy[:,1]-y0
    u = cth*dx+sth*dy; v = -sth*dx+cth*dy
    cap = (np.abs(u)<=bn)&(np.abs(v)<=bn)
    tot = sum(w for i,w in enumerate(weights) if w and cap[i])
    bad=[]
    for j,((tri,k,co,rules),w) in enumerate(zip(triggers,tw)):
        if not w: continue
        m = [bool(cap[s]) for s in tri]
        if rules:
            f = any(all((not (mk>>i)&1) or m[i] for i in range(len(tri))) for mk in rules)
        else:
            f = sum(cc for cc,mm in zip(co,m) if mm) >= k
        if f: tot += w
    return tot
rng=np.random.default_rng(0)
for _ in range(10):
    x0,y0=rng.uniform(1,3.6,2)
    print(round(boxcharge(x0,y0)), direct(x0,y0))
from sweep import min_charge, legal_lines, sweep_min
ths=[2*np.arctan(float(a)), 2*np.arctan(float(b))]
r = min(0.5*(np.cos(x)+np.sin(x)) for x in ths)
val,p=min_charge(fs,W,Ln,th,bn,r)
print('sweep',val,p)
print('boxcharge at p',boxcharge(p[0],p[1]),'direct',direct(p[0],p[1]))
cu=cth*p[0]+sth*p[1]; cv=-sth*p[0]+cth*p[1]
print('cu,cv',cu,cv)
# brute force: evaluate boxcharge on a fine grid in (cu,cv) around
best=(1e30,)
for dcu in np.linspace(-0.01,0.01,201):
    for dcv in np.linspace(-0.01,0.01,201):
        CU=cu+dcu; CV=cv+dcv
        m=(u0<=CU)&(CU<=u1)&(v0<=CV)&(CV<=v1)
        s=ww[m].sum()
        if s<best[0]: best=(s,dcu,dcv)
print('local grid min',best)
