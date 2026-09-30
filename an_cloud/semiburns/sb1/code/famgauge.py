import json, math, sys, numpy as np
from gauge import *
T=4.675530093604551
fam=json.load(open('../data/family.json'))
rp=float(sys.argv[1]); ra=math.radians(float(sys.argv[2])); b0,b1=(math.radians(float(x)) for x in sys.argv[3].split(':'))
spec=pocket_spec(beta=(b0,b1))
rows=[]
for f in fam:
    lam,g,m,beta,pv,av=gauge(f['P'],f['L'],spec,rp,ra); rows.append((f['L']-T,lam,pv,av,math.degrees(beta),f['name']))
for lo,hi in [(0,0.0025),(0.0025,0.005),(0.005,0.01),(0.01,0.03),(0.03,1)]:
    S=[r for r in rows if lo<=r[0]<hi]
    if S: print('dL in [%.4f,%.4f): n=%d inside=%d  max lam=%.2f (pos %.2f ang %.2f)'%(lo,hi,len(S),sum(r[1]<=1 for r in S),max(r[1] for r in S),max(r[2] for r in S),max(r[3] for r in S)))
out=[r for r in rows if r[1]>1 and r[0]<0.01]
for r in sorted(out)[:8]: print('  outside: dL=%.5f lam=%.2f pos=%.2f ang=%.2f beta=%.2f %s'%(r[0],r[1],r[2],r[3],r[4],r[5][:40]))
