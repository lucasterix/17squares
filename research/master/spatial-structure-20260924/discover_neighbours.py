"""Fixed bounded numerical test, not a geometric certificate."""
import numpy as np,json,time
from scipy.optimize import minimize
from pathlib import Path
rng=np.random.default_rng(717);start=time.time();records=[]
for n in (7,8):
 for k in range(7):
  phi=np.arange(n)*2*np.pi/n+rng.uniform(0,.2)
  xy=np.stack([1.45*np.cos(phi),1.45*np.sin(phi)],1)
  aa=rng.normal(0,.10,n)
  z=np.r_[xy.ravel(),aa,1.46]
  def unpack(z):
   p=np.vstack([[0,0],z[:2*n].reshape(n,2)]);a=np.r_[0,z[2*n:3*n]]
   u=np.stack([np.cos(a),np.sin(a)],1);v=np.stack([-np.sin(a),np.cos(a)],1)
   return p,u,v
  def constraints(z):
   p,u,v=unpack(z);out=[z[-1]**2-np.dot(x,x) for x in p[1:]]
   for i in range(n+1):
    for j in range(i):
     normals=np.array([u[i],v[i],u[j],v[j]])
     rad=(abs(normals@u[i])+abs(normals@v[i])+abs(normals@u[j])+abs(normals@v[j]))/2
     out.append(np.max(abs(normals@(p[i]-p[j]))-rad))
   return np.array(out)
  ans=minimize(lambda z:z[-1],z,method='SLSQP',bounds=[(-2,2)]*(2*n)+[(-np.pi/4,np.pi/4)]*n+[(1,2)],constraints=[{'type':'ineq','fun':constraints}],options={'maxiter':350,'ftol':1e-10})
  records.append({'n':n,'R':float(ans.fun),'min_constraint':float(min(constraints(ans.x))),'success':bool(ans.success),'z':ans.x.tolist()})
  if time.time()-start>48:break
 if time.time()-start>48:break
out={'kind':'discovery_only','seconds':time.time()-start,'records':records}
Path(__file__).with_name('neighbour_discovery.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({**out,'records':[{k:v for k,v in r.items() if k!='z'} for r in records]},indent=2))
