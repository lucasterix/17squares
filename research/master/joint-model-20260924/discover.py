"""One floating LP followed by exact rational repair. Discovery only."""
from fractions import Fraction as F
from pathlib import Path
from itertools import combinations,product
import json,subprocess,sys,time
import numpy as np
from scipy.optimize import linprog
HERE=Path(__file__).resolve().parent
source=HERE.parent/'spatial-structure-20260924/inputs/e1v.json'
data=json.loads(source.read_text());poses=data['squares'];N=17
p=[(F(o['x']),F(o['y'])) for o in poses]
u=[(F(o['cos']),F(o['sin'])) for o in poses]
A={1,2,6,9,10,11,12,14,15,16};T=set(range(N))-A
SIG=F(3937,4000);EPS=F(1,64);CLOW=F(8191,8192)
def J(v):return -v[1],v[0]
def dot(v,w):return sum(x*y for x,y in zip(v,w))
def minus(v,w):return tuple(x-y for x,y in zip(v,w))
def support(i,n,dims=(F(1),F(1))):return (dims[0]*abs(dot(u[i],n))+dims[1]*abs(dot(J(u[i]),n)))/2
rows=[];rhs=[];tags=[]
stronger='--stronger' in sys.argv
output=HERE/'stronger' if stronger else HERE
output.mkdir(exist_ok=True)
def add_pair(i,j,options,tag):
 n,b=max(options,key=lambda nb:dot(nb[0],minus(p[j],p[i]))-nb[1])
 assert dot(n,minus(p[j],p[i]))>=b,(tag,'reference fails')
 r=[F(0)]*35
 for k in range(2):r[2*j+k]+=n[k];r[2*i+k]-=n[k]
 rows.append(r);rhs.append(b);tags.append(tag)
def sep(i,j,dims=(F(1),F(1))):
 return [(tuple(s*x for x in n),support(i,n,dims)+support(j,n)) for n in (u[i],J(u[i]),u[j],J(u[j])) for s in (-1,1)]
for i in range(N):
 for k in range(2):
  h=(abs(u[i][0])+abs(u[i][1]))/2
  r=[F(0)]*35;r[2*i+k]=1;rows.append(r);rhs.append(h);tags.append(['wall',i,k,'low'])
  r=[F(0)]*35;r[-1]=1;r[2*i+k]=-1;rows.append(r);rhs.append(h);tags.append(['wall',i,k,'high'])
for i in sorted(A):
 assert u[i]==(1,0)
 for j in range(N):
  if i==j:continue
  for name,dims in [('V',(SIG,F(1))),('H',(F(1),SIG))]:add_pair(i,j,sep(i,j,dims),['bar',i,j,name])
for i,j in combinations(sorted(T),2):add_pair(i,j,sep(i,j),['T-pair',i,j])
axis_eps=[(s,t*EPS) for s,t in product((-1,1),repeat=2)]+[(s*EPS,t) for s,t in product((-1,1),repeat=2)]
for i,j in combinations(sorted(A),2):add_pair(i,j,[(n,F(1)) for n in axis_eps],['S1',i,j])
for i in sorted(A):
 for j in sorted(T):
  c,s=u[j];w=abs(c)+abs(s);k=(1+w*CLOW-abs(abs(c)-abs(s))*EPS)/2
  ns=axis_eps+[tuple(sign*x for x in n) for n in (u[j],J(u[j])) for sign in (-1,1)]
  add_pair(i,j,[(n,k) for n in ns],['S2',i,j])
if stronger:
 for i,j in combinations(range(N),2):
  if (i,j) not in [(3,15),(7,15)]:add_pair(i,j,sep(i,j),['stronger_full_pair',i,j])
# New necessary pair-distance information; fixed rational directed witnesses.
from math import hypot
for i,j in combinations(range(N),2):
 dx,dy=minus(p[j],p[i]);xx,yy=float(dx),float(dy)
 if dy==0:
  n=(F(1 if dx>0 else -1),F(0))
 else:
  q=F(yy/(hypot(xx,yy)+xx)).limit_denominator(10**8)
  n=((1-q*q)/(1+q*q),2*q/(1+q*q))
 cc=dot(u[i],u[j]);ss=dot(J(u[i]),u[j]);threshold=(1+abs(cc)+abs(ss))/2
 assert dot(n,n)==1
 add_pair(i,j,[(n,threshold)],['orientation_distance',i,j])
cost=np.zeros(35);cost[-1]=1
start=time.monotonic()
sol=linprog(cost,A_ub=-np.array(rows,dtype=float),b_ub=-np.array(rhs,dtype=float),bounds=[(None,None)]*35,method='highs',options={'time_limit':50})
result={'status':int(sol.status),'message':sol.message,'seconds':time.monotonic()-start,'rows':len(rows)}
if sol.success:
 v=[F(round(float(x)*10**10),10**10) for x in sol.x]
 assert all(dot(r,v)>0 for r in rows)
 scale=max([F(1)]+[b/dot(r,v) for r,b in zip(rows,rhs)])+F(1,10**11)
 v=[x*scale for x in v]
 assert all(dot(r,v)>=b for r,b in zip(rows,rhs))
 result.update({'float_L':float(sol.fun),'rational_L':str(v[-1]),'rational_L_float':float(v[-1]),'below_4_6755':v[-1]<F(9351,2000),'repair_scale':str(scale)})
 out={'L':str(v[-1]),'near_indices':sorted(A),'sigma':str(SIG),'squares':[dict(o,x=str(v[2*i]),y=str(v[2*i+1])) for i,o in enumerate(poses)],'note':'Core-line relaxation witness, NOT an actual square packing.'}
 (output/'WITNESS.json').write_text(json.dumps(out,indent=2)+'\n')
 (output/'SELECTED_ROWS.json').write_text(json.dumps({'rows':[[str(x) for x in r] for r in rows],'rhs':list(map(str,rhs)),'tags':tags},indent=2)+'\n')
(output/'DISCOVERY_RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
