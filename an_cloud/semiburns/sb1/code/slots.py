"""Slots of the free squares: after matching the pocket core, cluster the poses of the 9 free squares over the family."""
import json, math, numpy as np
from gauge import *
from chart import d4, wrap90
T=4.675530093604551
fam=json.load(open('../data/family.json'))
spec=pocket_spec(beta=(math.radians(-6),math.radians(3)))
pts=[]; nm=0
for f in fam:
    if f['L']-T>=0.01: continue
    lam,g,m,beta,pv,av=gauge(f['P'],f['L'],spec,0.15,math.radians(2))
    if lam>1: continue
    Pg=d4(np.array(f['P']),f['L'],g); nm+=1
    for j in range(17):
        if j not in m: pts.append((nm,Pg[j,0],Pg[j,1],math.degrees(wrap90(Pg[j,2])),f['name']))
# greedy clustering by centre distance 0.35 around the Burns F2 free squares, then leftovers
FREE=[0,1,2,5,6,7,8,12,15]
cl={q:[] for q in FREE}; left=[]
for p in pts:
    d=[(max(abs(p[1]-REF[q,0]),abs(p[2]-REF[q,1])),q) for q in FREE]; dm,q=min(d)
    (cl[q] if dm<0.4 else left).append(p)
print('members used:',nm)
for q in FREE:
    A=np.array([[p[1],p[2],p[3]] for p in cl[q]]) if cl[q] else None
    if A is None: print(' slot %2d: empty'%q); continue
    print(' slot %2d (F2 %.3f,%.3f,%.1f): count %3d/%d  x[%.3f,%.3f] y[%.3f,%.3f] th[%.1f,%.1f]'%(q,REF[q,0],REF[q,1],math.degrees(REF[q,2]),len(set(p[0] for p in cl[q])),nm,A[:,0].min(),A[:,0].max(),A[:,1].min(),A[:,1].max(),A[:,2].min(),A[:,2].max()))
print(' unassigned free-square poses:',len(left))
import collections
if left:
    C=collections.Counter((round(p[1]*2)/2,round(p[2]*2)/2) for p in left)
    print('  left clusters (0.5 grid):',C.most_common(10))
