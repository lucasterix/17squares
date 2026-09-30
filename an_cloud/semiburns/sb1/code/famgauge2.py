import json, math, sys, numpy as np
from gauge import *
T=4.675530093604551
fam=json.load(open('../data/family.json'))
rp=float(sys.argv[1]); ra=math.radians(float(sys.argv[2])); b0,b1=(math.radians(float(x)) for x in sys.argv[3].split(':'))
spec=pocket_spec(beta=(b0,b1))
rows=[]
for f in fam:
    lam,g,m,beta,pv,av=gauge(f['P'],f['L'],spec,rp,ra); rows.append((f['L']-T,lam,pv,av,math.degrees(beta),f['name']))
for nm in ('burns_F2','burns_f10c4','burns_f11c3'):
    r=[x for x in rows if x[5]==nm][0]; print('%-12s L-T=%.7f gauge=%.3f (pos %.3f, ang %.3f) beta*=%+.3f deg'%(nm,r[0],r[1],r[2],r[3],r[4]))
for grp in ('atlas','band10','band11','cen10','cen11','mirror'):
    S=[r for r in rows if r[5].startswith(grp)]
    for lo,hi in [(0,0.0025),(0.0025,0.01),(0.01,0.03),(0.03,1)]:
        SS=[r for r in S if lo<=r[0]<hi]
        if SS: print('%-7s L-T in [%.4f,%.2f): n=%3d inside=%3d max gauge=%.2f (pos %.2f ang %.2f) beta* in [%+.2f,%+.2f]'%(grp,lo,hi,len(SS),sum(r[1]<=1 for r in SS),max(r[1] for r in SS),max(r[2] for r in SS),max(r[3] for r in SS),min(r[4] for r in SS),max(r[4] for r in SS)))
