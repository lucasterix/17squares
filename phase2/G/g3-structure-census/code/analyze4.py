import numpy as np
U=4.675530093604551; N=17
T=np.load('../data/census_table.npz')
L=T['L']; tau=T['tau'].astype(float); wg=T['wg'].astype(float); key=T['key']; xy=T['xy'].astype(float)
M=len(L)
def mv(ok):
    v=~ok
    if not v.any(): return 'none<=U+0.05'
    k=np.argmin(np.where(v,L,9)); return '%.4f [%s]'%(L[k]-U,key[k])
mg=wg.min(1)
for ts in (20,30):
    for dl in (1e-6,0.05,0.1):
        c=((tau>ts)&(mg<=dl)).sum(1)
        for m in (0,1,2,3):
            print('STEEP-WALL tau>%d within %g: count<=%d  data margin %s'%(ts,dl,m,mv(c<=m)))
# steep squares within cheb 0.3 of any corner
CORN=((0,2),(1,2),(0,3),(1,3))
for dl in (0.05,0.1,0.3):
    cnt=np.zeros(M,int)
    for a,b in CORN:
        cnt+=((np.maximum(wg[:,a,:],wg[:,b,:])<=dl)&(tau>20)).any(1)
    print('NO-STEEP-IN-CORNER cheb<=%g: data margin %s'%(dl,mv(cnt==0)))
# centre point covered by a steep square?
from math import cos,sin
th=np.radians(T['sg'].astype(float))
cx=L/2
u=np.cos(th)*(cx[:,None]-xy[:,0])+np.sin(th)*(cx[:,None]-xy[:,1])
w=-np.sin(th)*(cx[:,None]-xy[:,0])+np.cos(th)*(cx[:,None]-xy[:,1])
d=np.hypot(np.maximum(np.abs(u)-0.5,0),np.maximum(np.abs(w)-0.5,0))
for r in (0.0,0.1,0.25):
    ok=((d<=r)&(tau>20)).any(1)
    print('CENTRE-POINT within %g of a steep square: data margin %s'%(r,mv(ok)))
    ok2=~((d<=r)&(tau<=10)).any(1)
    print('CENTRE-POINT not within %g of a near-axis(<=10) square: data margin %s'%(r,mv(ok2)))
