import json, math, numpy as np, collections
from chart import *
T=4.675530093604551
fam=json.load(open('../data/family.json')); LB,R=burns_ref()
POCKET=[3,14,11,10,16,13,9,4]
bB=R[1,2]   # block angle (rad, -39.632 deg)
cu=np.array([math.cos(bB),math.sin(bB)]); cv=np.array([-math.sin(bB),math.cos(bB)])  # block axes (world)
rows=[]
for f in fam:
    P=np.array(f['P']); L=f['L']
    v,g,m=chart_dist(P,L,R,POCKET,0.1,math.radians(2)); Pg=d4(P,L,g)
    d={}
    for i,c in enumerate(POCKET):
        q=Pg[m[i]]; dz=q[:2]-R[c,:2]
        d[c]=(dz[0],dz[1],dz@cu,dz@cv,math.degrees(wrap90(q[2]-R[c,2])))
    rows.append((f['name'],L-T,v,d,g,[int(x) for x in m]))
json.dump([(r[0],r[1],r[2],{str(k):v for k,v in r[3].items()},r[4],r[5]) for r in rows],open('../runs/pocketdev.json','w'))
for lab,lo,hi in [('dL<0.0025',0,0.0025),('dL<0.01',0.0025,0.01),('dL<0.03',0.01,0.03)]:
    S=[r for r in rows if lo<=r[1]<hi]
    print(lab,len(S))
    for c in POCKET:
        A=np.array([r[3][c] for r in S])
        print('  %2d dx[%+.3f,%+.3f] dy[%+.3f,%+.3f] du[%+.3f,%+.3f] dv[%+.3f,%+.3f] dth[%+.2f,%+.2f]'%(c,A[:,0].min(),A[:,0].max(),A[:,1].min(),A[:,1].max(),A[:,2].min(),A[:,2].max(),A[:,3].min(),A[:,3].max(),A[:,4].min(),A[:,4].max()))
print('block axes: u=(%.4f,%.4f) v=(%.4f,%.4f)'%(cu[0],cu[1],cv[0],cv[1]))
