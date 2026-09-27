"""Independent exact scope reconstruction; no producer/checker imports."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from collections import defaultdict
import json,hashlib,time,resource
P=Path(__file__).resolve().parent;S=P.parents[1]/'wave1-20260927/minimizer'
def B(a,b=None): return (F(a),F(a if b is None else b))
def add(a,b):return a[0]+b[0],a[1]+b[1]
def neg(a):return -a[1],-a[0]
def sub(a,b):return add(a,neg(b))
def mul(a,b):
 z=[x*y for x in a for y in b];return min(z),max(z)
def scale(a,q):return mul(a,B(q))
def inner(a,b):return add(mul(a[0],b[0]),mul(a[1],b[1]))
def trig(t):
 lo,hi=map(F,t)
 if not -1<=lo<=hi<=1:raise ValueError('bad chart')
 c=lambda z:(1-z*z)/(1+z*z); s=lambda z:2*z/(1+z*z)
 return (min(c(lo),c(hi)),F(1) if lo<=0<=hi else max(c(lo),c(hi))),(s(lo),s(hi))
def poses(box):
 out=[]
 for q in box['sq']:
  c,s=trig(q['t']);u=(c,s);v=(neg(s),c)
  vv=[tuple(scale(add(scale(u[j],a),scale(v[j],b)),F(1,2)) for j in (0,1)) for a,b in ((1,1),(-1,1),(-1,-1),(1,-1))]
  out.append(((B(*q['x']),B(*q['y'])),(u,v,(neg(c),neg(s)),(s,neg(c))),vv))
 return out

def possible(ps,i,j):
 out=[]
 for a,b in ((i,j),(j,i)):
  for e,n in enumerate(ps[b][1]):
   vals=[sub(inner(n,tuple(add(sub(ps[a][0][h],ps[b][0][h]),w[h]) for h in (0,1))),B(F(1,2))) for w in ps[a][2]]
   if all(g[1]>=0 for g in vals):out.append(((a,b,e),vals))
 return out

def main():
 resource.setrlimit(resource.RLIMIT_CPU,(28,30));start=time.process_time()
 freeze=json.loads((P/'BRANCH_FREEZE.json').read_text())
 for rel,sha in freeze['source_sha256'].items():
  if hashlib.sha256((S/rel).read_bytes()).hexdigest()!=sha:raise ValueError('source changed')
 boxes={b['id']:b for b in json.loads((S/'FAMILY.json').read_text())['boxes']}
 ds=[json.loads(s) for s in (S/'obstructions.jsonl').read_text().splitlines()]
 cs=[json.loads(s) for s in (P/'branch_certificates.jsonl').read_text().splitlines()]
 prod={b['id']:b for b in json.loads((P/'BRANCH_PRODUCTION.json').read_text())['results']}
 out=[]
 for d in ds:
  ps=poses(boxes[d['id']]);mixed=defaultdict(set)
  for t in d['terms']:
   r=t['row']
   if r[0]=='pair' and F(t['lambda'])>0:mixed[tuple(sorted(r[1:3]))].add(tuple(r[1:4]))
  pairs=sorted(k for k,v in mixed.items() if len(v)>1)
  choices=[[piece for piece,_ in possible(ps,*p)] for p in pairs]
  expected=set(product(*choices));recs=[r for r in cs if r['id']==d['id']]
  got=[tuple(map(tuple,r['branch'])) for r in recs]
  assert len(got)==len(set(got)) and set(got)==expected
  assert [list(p) for p in pairs]==prod[d['id']]['split_pairs']
  assert [[list(p) for p in ch] for ch in choices]==prod[d['id']]['choices']
  assert all(r['kind']=='OPEN' for r in recs)
  # Reconstruct all protected row descriptors independently, before conditioning.
  protected=[];L=B(*boxes[d['id']]['L'])
  for i,(center,norms,vv) in enumerate(ps):
   for k,w in enumerate(vv):
    for ax in (0,1):
     for right in (0,1):
      z=add(center[ax],w[ax]);g=sub(L,z) if right else z
      assert g[1]>=0
      if g[0]<=0:protected.append(('wall',i,k,ax,right))
  for i in range(len(ps)):
   for j in range(i+1,len(ps)):
    poss=possible(ps,i,j);assert poss
    if any(all(g[0]>0 for g in vals) for _,vals in poss):continue
    for piece,vals in poss:
     for k,g in enumerate(vals):
      if g[0]<=0:protected.append(('pair',)+piece+(k,))
  reported={r['branch']:r for r in prod[d['id']]['branches']}
  for branch in expected:
   sel=dict(zip(pairs,branch))
   active=[r for r in protected if r[0]=='wall' or tuple(sorted(r[1:3])) not in sel or r[1:4]==sel[tuple(sorted(r[1:3]))]]
   key='|'.join(','.join(map(str,p)) for p in branch)
   assert len(active)==reported[key]['rows']
  out.append({'id':d['id'],'pairs':pairs,'choices_per_pair':list(map(len,choices)),'complete_branch_count':len(expected),'closed':0,'protected_rows_before_conditioning':len(protected),'conditional_row_counts_verified':True})
 assert len(cs)==sum(x['complete_branch_count'] for x in out)==154 and len(out)==9
 # At exact touching, both a direction and zero-valued vertices must survive.
 q=lambda x,y:{'x':[x,x],'y':[y,y],'t':['0','0']}
 contact=poses({'sq':[q('1/2','1/2'),q('3/2','1/2')]})
 pc=possible(contact,0,1);assert pc and any(any(a==b==0 for a,b in vals) for _,vals in pc)
 overlap=poses({'sq':[q('1/2','1/2'),q('149999999999999999999/100000000000000000000','1/2')]})
 assert not possible(overlap,0,1)
 hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [P/'branch_core.py',P/'branch_produce.py',P/'branch_check.py',P/'branch_controls.py',P/'BRANCH_FREEZE.json',P/'branch_certificates.jsonl']}
 r={'status':'PASS_INDEPENDENT_BRANCH_SCOPE_RECONSTRUCTION','boxes':out,'total_branches':154,'all_records_open':True,'contact_boundary_preserved':True,'strict_overlap_rejected':True,'source_hashes':hashes,'cpu_s':time.process_time()-start,'imports_producer_or_core':False}
 (P/'BRANCH_EXTERNAL_SCOPE.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
if __name__=='__main__':main()
