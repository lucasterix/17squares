"""Independent interval geometry reconstruction. Does not import producer/core/vendor."""
from fractions import Fraction as F
from pathlib import Path
import json, hashlib, time, resource
if not __debug__: raise RuntimeError('Assertions must be enabled')
P=Path(__file__).resolve().parent
S=P.parent/'physical-filter'
def h(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def iv(a,b=None):
 if isinstance(a,tuple): return a
 return (F(a),F(a if b is None else b))
def add(a,b): a,b=iv(a),iv(b);return a[0]+b[0],a[1]+b[1]
def neg(a): a=iv(a);return -a[1],-a[0]
def sub(a,b): return add(a,neg(b))
def mul(a,b):
 a,b=iv(a),iv(b);p=[x*y for x in a for y in b];return min(p),max(p)
def dot(a,b): return add(mul(a[0],b[0]),mul(a[1],b[1]))
def J(a): return neg(a[1]),a[0]
def vecadd(a,b): return tuple(add(x,y) for x,y in zip(a,b))
def vecsub(a,b): return tuple(sub(x,y) for x,y in zip(a,b))
def pose(q):
 l,r=map(F,q['t']);assert -1<=l<=r<=1
 cs=[(1-z*z)/(1+z*z) for z in (l,r)];c=(min(cs),F(1) if l<=0<=r else max(cs));s=(2*l/(1+l*l),2*r/(1+r*r))
 u=(c,s);v=J(u)
 vs=[tuple(mul(add(mul(u[j],a),mul(v[j],b)),F(1,2)) for j in range(2)) for a,b in ((1,1),(-1,1),(-1,-1),(1,-1))]
 return (tuple(iv(*q[k]) for k in ('x','y')),(u,v,tuple(map(neg,u)),tuple(map(neg,v))),vs)
def geometry(box):
 n=len(box['sq']);L=iv(*box['L']);poses=list(map(pose,box['sq']));old={};physical={};removed=[]
 for a,(ca,_,va) in enumerate(poses):
  for k,w in enumerate(va):
   for axis in range(2):
    for right in (0,1):
     sign=1-2*right;g=add(mul(add(ca[axis],w[axis]),sign),L if right else 0)
     if g[1]<0:return 'EMPTY',{}, {},[]
     if g[0]<=0:
      desc=('wall',a,k,axis,right);grad={3*a+axis:iv(sign),3*a+2:mul(J(w)[axis],sign)}
      if right:grad[3*n]=iv(1)
      old[desc]=grad;physical[desc]=grad
 for i in range(n):
  for j in range(i+1,n):
   possible=[];strict=False
   for a,b in ((i,j),(j,i)):
    ca,_,va=poses[a];cb,nb,_=poses[b]
    for edge,normal in enumerate(nb):
     rr=[vecadd(vecsub(ca,cb),w) for w in va];gg=[sub(dot(normal,r),F(1,2)) for r in rr]
     if any(g[1]<0 for g in gg):continue
     strict |= all(g[0]>0 for g in gg)
     possible.append((a,b,edge,normal,rr,gg))
   if not possible:return 'EMPTY',{}, {},[]
   if strict:continue
   for a,b,edge,normal,rr,gg in possible:
    for k,g in enumerate(gg):
     if g[0]>0:continue
     w=poses[a][2][k];desc=('pair',a,b,edge,k)
     grad={3*a:normal[0],3*a+1:normal[1],3*b:neg(normal[0]),3*b+1:neg(normal[1]),3*a+2:dot(normal,J(w)),3*b+2:dot(J(normal),rr[k])}
     old[desc]=grad
     failures=[f for f,norm in enumerate(poses[b][1]) if dot(norm,rr[k])[0]>F(1,2)]
     if failures:removed.append(desc)
     else:physical[desc]=grad
 return 'OPEN',old,physical,removed

def verify(c,box,model):
 expected={'family_sha256':h(S/'FAMILY.json'),'box_sha256':hashlib.sha256(json.dumps(box,sort_keys=True,separators=(',',':')).encode()).hexdigest(),'theorem_sha256':freeze['sources']['physical_theorem']['sha256'],'core_sha256':h(S/'core.py')}
 assert c['binding']==expected
 status,old,physical,removed=model
 if c['kind']=='OPEN':return {'ok':True,'closed':False}
 if c['kind']=='EMPTY':assert status=='EMPTY';return {'ok':True,'closed':True}
 assert c['kind']=='NO_MINIMIZER_CONE' and status!='EMPTY'
 v=list(map(F,c['v']));assert len(v)==3*len(box['sq'])+1 and v[-1]==-1
 rows=old if c['stage']=='old_union' else physical
 bounds=[]
 for desc,grad in rows.items():
  z=iv(0)
  for k,coeff in grad.items():z=add(z,mul(coeff,v[k]))
  assert z[0]>=0,(desc,z)
  bounds.append(z[0])
 return {'ok':True,'closed':True,'rows':len(rows),'minimum_lower':str(min(bounds)) if bounds else None,'zero_rows':sum(z==0 for z in bounds)}
if __name__=='__main__':
 resource.setrlimit(resource.RLIMIT_CPU,(850,860));start=time.process_time();wall=time.monotonic()
 freeze=json.loads((S/'FREEZE.json').read_text());assert h(S/'FAMILY.json')==freeze['sources']['family']['sha256']
 for item in freeze['sources'].values():assert h(Path(item['path']))==item['sha256']
 boxes=json.loads((S/'FAMILY.json').read_text())['boxes'];assert [b['id'] for b in boxes]==freeze['primary_ids']+freeze['control_ids']
 certs=[json.loads(s) for s in (S/'certificates.jsonl').read_text().splitlines()];bykey={(c['id'],c['stage']):c for c in certs}
 assert len(certs)==len(bykey)==2*len(boxes)
 results=[]
 for b in boxes:
  model=geometry(b)
  row={'id':b['id'],'group':b['group'],'old_rows':len(model[1]),'physical_rows':len(model[2]),'removed_rows':len(model[3]),'stages':{}}
  for stage in ('old_union','physical'):
   c=bykey[b['id'],stage];row['stages'][stage]={'kind':c['kind'],**verify(c,b,model)}
  results.append(row)
 out={'ok':True,'complete':True,'boxes':len(boxes),'certificates':len(certs),'cpu_s':time.process_time()-start,'wall_s':time.monotonic()-wall,'sources':{str(p):h(p) for p in (Path(__file__),S/'FAMILY.json',S/'certificates.jsonl',S/'core.py')},'results':results,'scope':'Independent implementation of rational interval geometry and cone certificate arithmetic; not an independent formal proof of physical theorem.'}
 (P/'INDEPENDENT_PHYSICAL.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ('results','sources')}))
