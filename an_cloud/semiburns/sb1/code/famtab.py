import json, math, numpy as np
from chart import *
T=4.675530093604551
fam=json.load(open('../data/family.json')); LB,R=burns_ref()
rows=[]
for f in fam:
    P=np.array(f['P']); L=f['L']
    v,g,m=chart_dist(P,L,R,WORD,0.1,math.radians(2))
    Pg=d4(P,L,g)
    # per F2 square: nearest square of Pg (pos sup) and its angle diff
    dp=[];da=[]
    for i in range(17):
        d=np.maximum(np.abs(Pg[:,0]-R[i,0]),np.abs(Pg[:,1]-R[i,1])); j=int(np.argmin(d))
        dp.append(d[j]); da.append(abs(math.degrees(wrap90(Pg[j,2]-R[i,2]))))
    rows.append(dict(name=f['name'],dL=L-T,g=g,v=v,dp=dp,da=da))
json.dump(rows,open('../runs/famtab.json','w'))
import collections
for lo,hi,lab in [(0,0.0022,'Burns-level (L-T<0.0022)'),(0.0022,0.0025,'<0.0025'),(0.0025,0.005,'<0.005'),(0.005,0.01,'<0.01'),(0.01,0.03,'<0.03'),(0.03,1,'>=0.03')]:
    S=[r for r in rows if lo<=r['dL']<hi]
    if not S: continue
    print('%s n=%d  groups %s'%(lab,len(S),dict(collections.Counter(r['name'].split(':')[0].split('_')[0] for r in S))))
    print('  maxdp:', ' '.join('%d:%.3f'%(i,max(r['dp'][i] for r in S)) for i in range(17)))
    print('  maxda:', ' '.join('%d:%.1f'%(i,max(r['da'][i] for r in S)) for i in range(17)))
