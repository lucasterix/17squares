import time, numpy as np
from census_lib import *
t0=time.time()
data=load_all(which=('cat','bas','s6'))
print('loaded',len(data),'in %.1fs'%(time.time()-t0))
import collections
print(collections.Counter(d[0] for d in data))
data.sort(key=lambda d:d[3])
for src,key,X,L in data[:6]:
    f=features(X,L)
    lo=loose_squares(X,L)
    print(src,key,'%.9f'%L,'loose',np.where(lo)[0],'tau_loose',np.round(f['tau'][lo],2))
t0=time.time()
nl=[loose_squares(d[2],d[3]).sum() for d in data[:300]]
print('300 loose scans %.1fs'%(time.time()-t0), collections.Counter(nl))
