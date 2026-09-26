import numpy as np
U=4.675530093604551; N=17
T=np.load('../data/census_table.npz')
L=T['L']; tau=T['tau'].astype(float); wg=T['wg'].astype(float); key=T['key']
M=len(L); mg=wg.min(1)
def mv(ok):
    v=~ok
    if not v.any(): return '   none'
    k=np.argmin(np.where(v,L,9)); return '%7.4f'%(L[k]-U)
dls=(0.05,0.1,0.2,0.3,0.5)
print('FRAME-ANY(k,delta): >=k squares (any tilt) within delta of the boundary; data margin')
for k in (8,9,10,11,12):
    print('k=%2d '%k+' '.join(mv((mg<=dl).sum(1)>=k) for dl in dls))
print('FRAME(k,tau=20,delta)')
for k in (7,8,9,10):
    print('k=%2d '%k+' '.join(mv(((mg<=dl)&(tau<=20)).sum(1)>=k) for dl in dls))
print('distribution of #squares within 0.2 of boundary at L<=U+0.01:',np.bincount((mg[L<=U+0.01]<=0.2).sum(1)))
