"""Standalone rational geometry / uniform-descent checker. No solver dependencies.
Shared geometry routine is used by the producer for candidate design; independent
review is still required. Its arithmetic acceptance never uses floats.
"""
if not __debug__:
 raise SystemExit("Refusing optimized Python: exact checker requires enabled validation asserts.")
from fractions import Fraction as F
from pathlib import Path
import json,sys,hashlib,time
class I:
 __slots__=('lo','hi')
 def __init__(self,a,b=None):
  if isinstance(a,I):self.lo,self.hi=a.lo,a.hi;return
  self.lo=F(a);self.hi=F(a if b is None else b);assert self.lo<=self.hi
 def __add__(a,b):
  b=I(b);return I(a.lo+b.lo,a.hi+b.hi)
 __radd__=__add__
 def __neg__(a):return I(-a.hi,-a.lo)
 def __sub__(a,b):return a+-I(b)
 def __rsub__(a,b):return I(b)+-a
 def __mul__(a,b):
  b=I(b);x=[a.lo*b.lo,a.lo*b.hi,a.hi*b.lo,a.hi*b.hi];return I(min(x),max(x))
 __rmul__=__mul__
 def arr(a):return [str(a.lo),str(a.hi)]
def trig(t):
 lo,hi=t.lo,t.hi;assert -1<=lo<=hi<=1
 c=lambda x:(1-x*x)/(1+x*x)
 s=lambda x:2*x/(1+x*x)
 cs=[c(lo),c(hi)];return I(min(cs),1 if lo<=0<=hi else max(cs)),I(s(lo),s(hi))
def dot(a,b):return a[0]*b[0]+a[1]*b[1]
def J(a):return (-a[1],a[0])
def geom(box):
 sq=box['sq'];n=len(sq);L=I(*box['L']); poses=[]; wall=[]; relevant=[];counts={'wall_rows':16*n,'pairs':n*(n-1)//2,'possible_pieces':0,'protected_rows':0,'uniformly_separated_pairs':0}
 for i,q in enumerate(sq):
  x,y,t=I(*q['x']),I(*q['y']),I(*q['t']);c,s=trig(t);u=(c,s);v=(-s,c)
  verts=[(u[0]*a+v[0]*b,u[1]*a+v[1]*b) for a,b in [(F(1,2),F(1,2)),(-F(1,2),F(1,2)),(-F(1,2),-F(1,2)),(F(1,2),-F(1,2))]]
  poses.append(((x,y),(u,v,(-c,-s),(s,-c)),verts))
  for k,w in enumerate(verts):
   for ax in (0,1):
    for right in (False,True):
     sg=-1 if right else 1;g=sg*((x,y)[ax]+w[ax])+(L if right else 0)
     desc=['wall',i,k,ax,int(right)]
     if g.hi<0:return {'kind':'EMPTY','reason':desc,'bound':g.arr(),'counts':counts},[]
     if g.lo<=0:
      grad={3*i+ax:I(sg),3*i+2:sg*J(w)[ax]}
      if right:grad[3*n]=I(1)
      relevant.append((desc,grad))
 for i in range(n):
  for j in range(i+1,n):
   poss=[]; strict=False
   for a,b in [(i,j),(j,i)]:
    ca,_,verts=poses[a];cb,norms,_=poses[b];d=(ca[0]-cb[0],ca[1]-cb[1])
    for edge,nrm in enumerate(norms):
     rows=[]
     for k,w in enumerate(verts):
      r=(d[0]+w[0],d[1]+w[1]);g=dot(nrm,r)-F(1,2)
      rows.append((g,k,w,r))
     if any(g.hi<0 for g,_,_,_ in rows):continue
     counts['possible_pieces']+=1
     if all(g.lo>0 for g,_,_,_ in rows):strict=True
     act=[]
     for g,k,w,r in rows:
      if g.lo<=0:
       grad={3*a:nrm[0],3*a+1:nrm[1],3*b:-nrm[0],3*b+1:-nrm[1],3*a+2:dot(nrm,J(w)),3*b+2:dot(J(nrm),r)}
       act.append((['pair',a,b,edge,k],grad))
     poss.append(act)
   if not poss:return {'kind':'EMPTY','reason':['all_pieces_impossible',i,j],'counts':counts},[]
   if strict:counts['uniformly_separated_pairs']+=1
   else:
    for act in poss:relevant.extend(act)
 counts['protected_rows']=len(relevant)
 return {'kind':'OPEN','counts':counts},relevant

def verify(box,cert):
 base,rows=geom(box)
 if cert['kind']=='EMPTY':
  return base['kind']=='EMPTY',{'baseline':base,'reason':'recomputed exact interval emptiness'}
 if cert['kind']=='OPEN':return True,{'baseline':base,'reason':'no mathematical closure claimed'}
 if cert['kind']!='NO_MINIMIZER':return False,{'reason':'unknown certificate kind'}
 if base['kind']=='EMPTY':return False,{'reason':'mislabelled already-empty box'}
 try:v=list(map(F,cert['v']))
 except Exception:return False,{'reason':'malformed direction'}
 if len(v)!=3*len(box['sq'])+1 or v[-1]!=-1:return False,{'reason':'wrong dimension or L derivative'}
 vals=[]
 for desc,g in rows:
  q=sum((a*v[k] for k,a in g.items()),I(0))
  if q.lo<=0:return False,{'reason':'nonpositive protected derivative','row':desc,'derivative':q.arr()}
  vals.append(q.lo)
 m=min(vals) if vals else None
 return True,{'reason':'all potentially active real constraints strictly increase while L decreases','rows':len(rows),'margin':str(m) if m is not None else 'unconstrained','counts':base['counts']}

def main():
 P=Path(__file__).resolve().parent;t0=time.process_time();w0=time.monotonic()
 fam=json.loads((P/'FAMILY.json').read_text());freeze=json.loads((P/'FREEZE.json').read_text())
 assert hashlib.sha256((P/'FAMILY.json').read_bytes()).hexdigest()==freeze['family_sha256']
 name=sys.argv[1] if len(sys.argv)>1 else 'certificates.jsonl'
 certs=[json.loads(l) for l in (P/name).read_text().splitlines() if l.strip()]
 boxes={b['id']:b for b in fam['boxes']}
 seen=[];out=[]
 for c in certs:
  if c['id'] not in boxes or c['id'] in seen:raise ValueError('unknown or duplicate box')
  seen.append(c['id']);ok,detail=verify(boxes[c['id']],c);out.append({'id':c['id'],'kind':c['kind'],'ok':ok,'detail':detail})
 complete=set(seen)==set(boxes)
 res={'complete_family':complete,'ok':complete and all(x['ok'] for x in out),'checked':len(out),'cpu_s':time.process_time()-t0,'wall_s':time.monotonic()-w0,'results':out}
 dest=P/('CHECK.json' if name=='certificates.jsonl' else name+'.check.json');dest.write_text(json.dumps(res,indent=2)+'\n')
 print(json.dumps({k:res[k] for k in ['complete_family','ok','checked','cpu_s','wall_s']}));sys.exit(0 if res['ok'] else 1)
if __name__=='__main__':main()
