import sys, math, numpy as np
from chart import *
LB,R=burns_ref()
for fn in [P2+'/F/fa-nearpack/burns_f10c4_exact.json', P2+'/F/fa-nearpack/burns_f11c3_exact.json']:
    L,P=load_exact(fn)
    for core,nm in [(WORD,'word'),(list(range(17)),'all17')]:
        v,g,m=chart_dist(P,L,R,core,1.0,1.0)   # rp=1 length unit, ra=1 rad -> unnormalised mixed
        # report separately pos/angle for this matching
        Pg=d4(P,L,g); dpos=[max(abs(R[c,0]-Pg[m[i],0]),abs(R[c,1]-Pg[m[i],1])) for i,c in enumerate(core)]
        dang=[abs(wrap90(R[c,2]-Pg[m[i],2])) for i,c in enumerate(core)]
        print(fn.split('/')[-1], nm, 'g=%d'%g, 'delta=%.5f'%v, 'maxpos=%.5f maxang=%.3fdeg'%(max(dpos),math.degrees(max(dang))))
        if nm=='word' or True:
            print('   match', {c:int(m[i]) for i,c in enumerate(core)})
            print('   dpos', ' '.join('%d:%.3f'%(c,d) for c,d in zip(core,dpos)))
            print('   dang', ' '.join('%d:%.2f'%(c,math.degrees(d)) for c,d in zip(core,dang)))
