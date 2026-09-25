from pathlib import Path
from fractions import Fraction as F
from itertools import combinations
import numpy as np
from scipy.optimize import minimize
import time,json
HERE=Path(__file__).resolve().parent
S=3.27;n=17;pairs=list(combinations(range(n),2));ii=np.array([p[0] for p in pairs]);jj=np.array([p[1] for p in pairs]);rng=np.random.default_rng(2462026)
def con(z):
 p=z[:-1].reshape(n,2);v=p[ii]-p[jj];return np.sum(v*v,axis=1)-z[-1]
def jac(z):
 p=z[:-1].reshape(n,2);v=p[ii]-p[jj];a=np.zeros((len(pairs),35));k=np.arange(len(pairs));a[k,2*ii]=2*v[:,0];a[k,2*ii+1]=2*v[:,1];a[k,2*jj]=-2*v[:,0];a[k,2*jj+1]=-2*v[:,1];a[:,-1]=-1;return a
obj=np.zeros(35);obj[-1]=-1;rows=[]
for seed in range(4):
 if seed<2:
  p=np.array([(S*i/3,S*j/3) for i in range(4) for j in range(4)]+[(S/2,S/2)])
  p=np.clip(p+rng.normal(0,.05,p.shape),0,S)
 else:p=rng.uniform(0,S,(n,2))
 z=np.r_[p.reshape(-1),.1];start=time.monotonic()
 res=minimize(lambda v:-v[-1],z,jac=lambda v:obj,method='SLSQP',bounds=[(0,S)]*34+[(0,2)],constraints={'type':'ineq','fun':con,'jac':jac},options={'maxiter':1200,'ftol':1e-12})
 p=res.x[:-1].reshape(n,2);rational=[(F(round(float(x)*10**9),10**9)+F(7,10),F(round(float(y)*10**9),10**9)+F(7,10)) for x,y in p]
 ds=min((x-u)**2+(y-v)**2 for (x,y),(u,v) in combinations(rational,2));L=F(467,100)
 ok=ds>=1 and all(F(7,10)<=x<=L-F(7,10) and F(7,10)<=y<=L-F(7,10) for x,y in rational)
 row={'seed':seed,'seconds':time.monotonic()-start,'optimizer_success':bool(res.success),'squared_minimum_float':float(ds),'exact_geometric_model':ok};rows.append(row);print(row,flush=True)
 if ok:
  d={'L':str(L),'frame':['3/5','4/5'],'centres':[[str(x),str(y)] for x,y in rational],'minimum_squared_distance':str(ds),'note':'Distance-angle model witness, not a square packing.'};(HERE/'WITNESS.json').write_text(json.dumps(d,indent=2)+'\n');break
(HERE/'DISCOVERY.json').write_text(json.dumps(rows,indent=2)+'\n')
