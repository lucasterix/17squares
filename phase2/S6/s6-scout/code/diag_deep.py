import numpy as np, math, sys
from numba import njit
from bb_ring_loc import init_box, choose, setup
from bb_ring_loc2 import infeasible2
from bb_ring_loc3 import strong_choice
L=4.6756; eta=0.01; pat=sys.argv[1]
Px,Py,na,wm=setup(L,eta,pat)
rng=np.random.default_rng(1)
deep=[]
for r in range(3000):
    B=init_box(L,Px,Py,na); d=0; path=[]
    while True:
        C=B.copy()
        if infeasible2(C,L,1e-12,Px,Py,na,wm): break
        B=C
        k,dd,ps,small=strong_choice(B,L,1e-12,Px,Py,na,wm,1e-3)
        if small or ps==2: break
        mid=0.5*(B[k,2*dd]+B[k,2*dd+1])
        if ps==0: B[k,2*dd]=mid
        elif ps==1: B[k,2*dd+1]=mid
        else:
            if rng.random()<0.5: B[k,2*dd+1]=mid
            else: B[k,2*dd]=mid
        d+=1
    deep.append((d,B.copy()))
deep.sort(key=lambda z:-z[0])
for d,B in deep[:3]:
    print('depth',d)
    for k in range(5):
        print('  sq',k,'x[%.4f,%.4f] y[%.4f,%.4f] t[%.2f,%.2f]deg'%(B[k,0],B[k,1],B[k,2],B[k,3],math.degrees(B[k,4]),math.degrees(B[k,5])))
