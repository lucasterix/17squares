import numpy as np
U=4.675530093604551; N=17
T=np.load('../data/census_table.npz')
L=T['L']; tau=T['tau'].astype(float); wg=T['wg'].astype(float); key=T['key']; xy=T['xy'].astype(float)
M=len(L); mg=wg.min(1)
def mv(ok):
    v=~ok
    if not v.any(): return '   none'
    k=np.argmin(np.where(v,L,9)); return '%7.4f'%(L[k]-U)
print('AXIS-ON-FRAME(tau,delta): every square with tilt<=tau has min wall gap <= delta; rows tau, cols delta')
dls=(0.05,0.1,0.2,0.3,0.5,0.8)
print('      '+' '.join('%7.2f'%d for d in dls))
for tm in (1,5,10,20):
    print('%5g '%tm+' '.join(mv(~((tau<=tm)&(mg>dl)).any(1)) for dl in dls))
print('AXIS-ON-FRAME with one exception (<=1 near-axis square farther than delta)')
for tm in (1,5,10,20):
    print('%5g '%tm+' '.join(mv(((tau<=tm)&(mg>dl)).sum(1)<=1) for dl in dls))
print('CENTRAL-FAR(tau,rho): no square with tilt<=tau has centre within rho of the container centre')
rhos=(0.35,0.7,1.0,1.2,1.4,1.6)
d=np.hypot(xy[:,0]-(L/2)[:,None],xy[:,1]-(L/2)[:,None])
print('      '+' '.join('%7.2f'%r for r in rhos))
for tm in (5,10,20,30):
    print('%5g '%tm+' '.join(mv(~((tau<=tm)&(d<=r)).any(1)) for r in rhos))
print('STEEP-CORE count: #squares with centre within rho of the centre that are steep(>20) >= k')
for r in (1.0,1.2):
    for k in (2,3,4):
        print('rho=%.1f k=%d %s'%(r,k,mv(((tau>20)&(d<=r)).sum(1)>=k)))
