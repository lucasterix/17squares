"""Bounded numerical falsification of a proposed three-square alignment lemma."""
import numpy as np, json, time
from pathlib import Path
rng=np.random.default_rng(3719);start=time.time();trials=0; feas=0;best=None
for batch in range(20):
 n=30000;d=rng.uniform(1,2**.5,n);r=rng.uniform(1,2**.5,n);phi=rng.uniform(.65,1.55,n)
 p=np.stack([np.zeros((n,2)),np.stack([d,np.zeros(n)],1),np.stack([r*np.cos(phi),r*np.sin(phi)],1)],1)
 aa=rng.uniform(0,np.pi/2,(n,3));u=np.stack([np.cos(aa),np.sin(aa)],2);v=np.stack([-np.sin(aa),np.cos(aa)],2)
 good=np.ones(n,bool);gap=np.ones(n)*10
 for i,j in [(0,1),(0,2),(1,2)]:
  delta=p[:,j]-p[:,i];ns=np.stack([u[:,i],v[:,i],u[:,j],v[:,j]],1)
  proj=abs(np.einsum('nkd,nd->nk',ns,delta))
  rad=sum(abs(np.einsum('nkd,nd->nk',ns,z)) for z in [u[:,i],v[:,i],u[:,j],v[:,j]])/2
  margin=np.max(proj-rad,axis=1);good &= (margin>1e-5)&((delta**2).sum(1)<2);gap=np.minimum(gap,margin)
 ids=np.nonzero(good)[0];feas+=len(ids);trials+=n
 if len(ids):
  cc=np.linspace(0,np.pi/2,721); un=np.stack([np.cos(cc),np.sin(cc)],1);vn=np.stack([-np.sin(cc),np.cos(cc)],1)
  for k in ids:
   score=np.ones(len(cc))*10
   for i,j in [(0,1),(0,2),(1,2)]:
    delta=p[k,j]-p[k,i]; score=np.minimum(score,np.maximum(abs(un@delta),abs(vn@delta))-1)
   m=float(max(score))
   if best is None or m<best['common_grid_margin']:
    best={'p':p[k].tolist(),'angles':aa[k].tolist(),'packing_min_gap':float(gap[k]),'common_grid_margin':m}
  if best['common_grid_margin']<-.001:break
 if time.time()-start>35:break
out={'kind':'discovery_only','trials':trials,'feasible_count':feas,'best':best,'seconds':time.time()-start}
Path(__file__).with_name('common_discovery.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
