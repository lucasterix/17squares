import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
from pathlib import Path
from fractions import Fraction as F
import time,json,resource
import numpy as np
import sympy as sp
from scipy.optimize import linprog
from scipy.linalg import qr
from checker import geom
P=Path(__file__).resolve().parent;resource.setrlimit(resource.RLIMIT_CPU,(240,245))
def midpoint(box):
 return [{'x':sum(map(F,q['x']))/2,'y':sum(map(F,q['y']))/2,'t':sum(map(F,q['t']))/2} for q in box['sq']]
def grad(box,desc):
 p=midpoint(box);n=len(p)
 def uv(i):
  t=p[i]['t'];c=(1-t*t)/(1+t*t);s=2*t/(1+t*t);return (c,s),(-s,c)
 def vert(i,k):
  u,v=uv(i);aa,bb=[(1,1),(-1,1),(-1,-1),(1,-1)][k];return tuple((aa*u[j]+bb*v[j])/2 for j in (0,1))
 def jj(a):return -a[1],a[0]
 def dot(a,b):return a[0]*b[0]+a[1]*b[1]
 z=[F(0)]*(3*n+1)
 if desc[0]=='wall':
  _,i,k,ax,right=desc;sg=-1 if right else 1;w=vert(i,k);z[3*i+ax]=F(sg);z[3*i+2]=sg*jj(w)[ax];z[-1]=F(right)
 else:
  _,a,b,edge,k=desc;u,v=uv(b);nm=[u,v,tuple(-q for q in u),tuple(-q for q in v)][edge];w=vert(a,k);r=(p[a]['x']-p[b]['x']+w[0],p[a]['y']-p[b]['y']+w[1]);z[3*a]=nm[0];z[3*a+1]=nm[1];z[3*b]=-nm[0];z[3*b+1]=-nm[1];z[3*a+2]=dot(nm,jj(w));z[3*b+2]=dot(jj(nm),r)
 return z

def check(box,c):
 base,rows=geom(box);available={tuple(desc) for desc,_ in rows};s=[F(0)]*(3*len(box['sq'])+1)
 for term in c['terms']:
  if tuple(term['row']) not in available:return False
  lam=F(term['lambda'])
  if lam<0:return False
  g=grad(box,term['row']);s=[a+lam*b for a,b in zip(s,g)]
 return s==[F(0)]*(len(s)-1)+[F(1)]
if __name__=='__main__':
 fam=json.loads((P/'FAMILY.json').read_text())['boxes'];res=[];t0=time.process_time();w0=time.monotonic()
 with (P/'obstructions.jsonl').open('w') as out:
  for b in fam:
   if not b['group'].startswith('primary'):continue
   tb=time.process_time();base,rows=geom(b);gs=[grad(b,d) for d,_ in rows];aa=np.array([[float(x) for x in g] for g in gs]).T;e=np.zeros(aa.shape[0]);e[-1]=1
   r=linprog(np.ones(len(gs)),A_eq=aa,b_eq=e,bounds=[(0,None)]*len(gs),method='highs');rec={'id':b['id'],'lp_status':int(r.status),'exact_obstruction':False}
   if r.success:
    ids=np.flatnonzero(r.x>1e-9);sub=aa[:,ids];_,_,piv=qr(sub.T,pivoting=True,mode='economic');rowids=list(piv[:len(ids)])
    M=sp.Matrix([[sp.Rational(gs[j][i].numerator,gs[j][i].denominator) for j in ids] for i in rowids]);E=sp.Matrix([int(i==len(e)-1) for i in rowids])
    try:
     sol=M.inv()*E
     cert={'id':b['id'],'kind':'UNIFORM_ROW_COVER_OBSTRUCTION','terms':[{'row':rows[int(j)][0],'lambda':str(v)} for j,v in zip(ids,sol) if v!=0]}
     if check(b,cert):rec['exact_obstruction']=True;rec['support']=len(cert['terms']);out.write(json.dumps(cert)+'\n');out.flush()
     else:rec['reconstruction']='rejected'
    except Exception as exc:rec['reconstruction']=type(exc).__name__
   rec['cpu_s']=time.process_time()-tb;res.append(rec);print(json.dumps(rec),flush=True)
 metrics={'complete':len(res)==32,'cpu_s':time.process_time()-t0,'wall_s':time.monotonic()-w0,'records':res};(P/'OBSTRUCTION_METRICS.json').write_text(json.dumps(metrics,indent=2)+'\n')
