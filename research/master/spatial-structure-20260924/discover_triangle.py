"""Bounded floating-point falsification only, never a proof certificate."""
import json, math, time
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
start=time.time(); rng=np.random.default_rng(2419)
def geom(z):
    d,x,y,*aa=z
    p=np.array([[0.,0.],[d,0.],[x,y]])
    c=np.cos(aa); s=np.sin(aa)
    u=np.stack([c,s],axis=1); v=np.stack([-s,c],axis=1)
    return p,u,v
def constraints(z):
    p,u,v=geom(z); out=[]
    for i,j in [(0,1),(0,2),(1,2)]:
        diff=p[j]-p[i]; normals=np.array([u[i],v[i],u[j],v[j]])
        hi=(abs(normals@u[i])+abs(normals@v[i]))/2
        hj=(abs(normals@u[j])+abs(normals@v[j]))/2
        out.append(np.max(abs(normals@diff)-hi-hj))
        r2=diff@diff;out += [r2-1,2-r2]
    return np.array(out)
sols=[]
for k in range(48):
    z=np.array([1.2,.6,1.,*rng.uniform(0,math.pi/2,3)])
    ans=minimize(lambda z:z[0]*z[2]/2,z,method='SLSQP',bounds=[(1,math.sqrt(2)),(-.5,2),(.5,1.5)]+[(0,math.pi/2)]*3,constraints=[{'type':'ineq','fun':constraints}],options={'maxiter':450,'ftol':1e-11})
    margin=float(min(constraints(ans.x)))
    if margin>-1e-7:
        sols.append({'area':float(ans.fun),'z':ans.x.tolist(),'minimum_constraint':margin,'success':bool(ans.success)})
    if sols and min(s['area'] for s in sols)<.49999: break
    if time.time()-start>45:break
result={'kind':'numerical_falsification_only','attempts':k+1,'seconds':time.time()-start,'solutions':sorted(sols,key=lambda s:s['area'])[:8]}
Path(__file__).with_name('triangle_discovery.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
