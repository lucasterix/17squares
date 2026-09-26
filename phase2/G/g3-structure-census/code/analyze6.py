import numpy as np
U=4.675530093604551; N=17
T=np.load('../data/census_table.npz')
L=T['L']; tau=T['tau'].astype(float); wg=T['wg'].astype(float); key=T['key']
M=len(L)
def mv(ok):
    v=~ok
    if not v.any(): return '   none'
    k=np.argmin(np.where(v,L,9)); return '%7.4f'%(L[k]-U)
dls=(0.05,0.1,0.2,0.3,0.5,1.0)
print('WALL-AXIS-MIN k=1 grid (rows tau, cols delta)')
for tm in (1,5,10,20):
    print('%4g '%tm+' '.join(mv((((wg<=dl)&(tau[:,None,:]<=tm)).sum(2)>=1).all(1)) for dl in dls))
CORN=((0,2),(1,2),(0,3),(1,3))
print('CORNERS-HELD >=3 grid (rows tau, cols delta)')
for tm in (5,10,20):
    print('%4g '%tm+' '.join(mv(np.sum([((np.maximum(wg[:,a,:],wg[:,b,:])<=dl)&(tau<=tm)).any(1) for a,b in CORN],0)>=3) for dl in dls))
print('CORNERS-HELD >=2 grid')
for tm in (5,10,20):
    print('%4g '%tm+' '.join(mv(np.sum([((np.maximum(wg[:,a,:],wg[:,b,:])<=dl)&(tau<=tm)).any(1) for a,b in CORN],0)>=2) for dl in dls))
