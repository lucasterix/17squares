import numpy as np
U=4.675530093604551; N=17
T=np.load('../data/census_table.npz')
L=T['L']; tau=T['tau'].astype(float); wg=T['wg'].astype(float); src=T['src']; key=T['key']
M=len(L)
CORN=((0,2),(1,2),(0,3),(1,3))
def mv(ok):
    v=~ok
    return (np.min(np.where(v,L,9.0))-U) if v.any() else np.inf
print('CORNER-AXIS data margin grid: rows tau, cols delta')
dls=(0.05,0.1,0.15,0.2,0.3,0.4,0.5,0.7,1.0)
print('tau\\d '+' '.join('%7.2f'%d for d in dls))
for tm in (1,3,5,8,10,15,20,25,30):
    row=[]
    for dl in dls:
        ok=np.ones(M,bool)
        for a,b in CORN:
            ch=np.maximum(wg[:,a,:],wg[:,b,:])
            ok&=((ch<=dl)&(tau<=tm)).any(1)
        row.append(mv(ok))
    print('%5g '%tm+' '.join('%7.4f'%x for x in row))
print('WALL-AXIS-MIN k=2 data margin grid')
for tm in (1,3,5,8,10,15,20):
    row=[]
    for dl in dls:
        ok=(((wg<=dl)&(tau[:,None,:]<=tm)).sum(2)>=2).all(1)
        row.append(mv(ok))
    print('%5g '%tm+' '.join('%7.4f'%x for x in row))
print('FRAME(k) data margin grid (tau=10): rows k, cols delta')
mg=wg.min(1)
for k in (5,6,7,8,9):
    print('%5d '%k+' '.join('%7.4f'%mv((((mg<=dl)&(tau<=10)).sum(1)>=k)) for dl in dls))
print('CORNERS-HELD count >=3 (tau=10) grid over delta:', ' '.join('%7.4f'%mv(np.sum([(((np.maximum(wg[:,a,:],wg[:,b,:])<=dl)&(tau<=10)).any(1)) for a,b in CORN],0)>=3) for dl in dls))
