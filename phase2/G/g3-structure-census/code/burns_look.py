import json, numpy as np, sys
from census_lib import *
from census_lib import _loose_scan
recs=[json.loads(l) for l in open(WS+'/phase1/C/catalogue.jsonl')]
B=[r for r in recs if abs(r['L']-4.6776483)<1e-6]
print('Burns-level catalogue entries',len(B))
for r in B[:6]:
    X,L=normalize(np.array(r['X']),17)
    tau,sg=tilts(X)
    alive=np.ones(17,np.int64)
    lo=_loose_scan(X,17,L,alive,DIRS,1e-4,1e-10)
    # free-direction fraction per loose square
    fr=[]
    for i in np.where(lo)[0]:
        cnt=0
        for d in range(DIRS.shape[0]):
            a=np.zeros(17,np.int64); a[:]=1
            pass
        fr.append(i)
    print('L=%.6f'%L,'tilts',sorted(np.round(tau,1).tolist(),reverse=True)[:9],'loose(round1)',[(int(i),round(float(tau[i]),1),round(float(X[i]),2),round(float(X[17+i]),2)) for i in np.where(lo)[0]])
