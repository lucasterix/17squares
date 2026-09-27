import sys, json, math, numpy as np
sys.path.insert(0, 'code')
from nlp import *
from scipy.optimize import linprog
R = [json.loads(l) for l in open('runs/census.jsonl')]
r = [x for x in R if abs(x['Lpol'] - 4.680125) < 1e-5][0]
Xp = np.array(r['Xpol']); W = [a[:3] for a in contacts(Xp)]
v, ds, dw = lp_fixed(Xp, W)
Ws = [a for a, y in zip(W, ds) if y > 1e-9]
walls_s = [(i // 4, i % 4) for i in np.where(dw > 1e-9)[0]]
print('stressed seps', Ws); print('stressed walls (sq, kind)', walls_s)
def lp_rows(X, typ, wallset=None):
    t = X[2*n:]; h = hfun(t); nv = 2*n+1; rows=[]; rhs=[]
    for (q,o,k) in typ:
        ang=t[q]+k*np.pi/2; nx,ny=math.cos(ang),math.sin(ang); D=t[o]-t[q]; hh=0.5*(abs(math.cos(D))+abs(math.sin(D)))
        rr=np.zeros(nv); rr[o]=-nx; rr[n+o]=-ny; rr[q]=nx; rr[n+q]=ny; rows.append(rr); rhs.append(-(0.5+hh))
    for i in range(n):
        for kind in range(4):
            if wallset is not None and (i,kind) not in wallset: continue
            ax = kind//2; rr=np.zeros(nv)
            if kind%2==0: rr[ax*n+i]=-1.0
            else: rr[ax*n+i]=1.0; rr[2*n]=-1.0
            rows.append(rr); rhs.append(-h[i])
    c=np.zeros(nv); c[2*n]=1.0
    res=linprog(c,A_ub=np.array(rows),b_ub=np.array(rhs),bounds=[(None,None)]*nv,method='highs')
    return res.fun if res.status==0 else -np.inf
sq = sorted(set([a[0] for a in Ws]+[a[1] for a in Ws]))
print('word squares', sq, 'angles(deg)', np.round(np.degrees(Xp[2*n:][sq]),3))
base_all = lp_rows(Xp, Ws); base_s = lp_rows(Xp, Ws, set(walls_s))
print('base all-walls %.6f  stressed-walls %.6f' % (base_all-U, base_s-U))
for i in sq:
    for dd in (-0.6, 0.6, -2.0, 2.0):
        X2 = Xp.copy(); X2[2*n+i] += math.radians(dd)
        print(' sq %2d rot %+.1f deg: all-walls %.6f  stressed-walls %.6f   full-contacts+allwalls %.6f' % (i, dd, lp_rows(X2, Ws)-U, lp_rows(X2, Ws, set(walls_s))-U, lp_rows(X2, W)-U))
