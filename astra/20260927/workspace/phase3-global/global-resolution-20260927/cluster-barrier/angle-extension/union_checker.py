"""Independent exact vertex/SAT verifier. No producer or solver imports."""
from pathlib import Path
from fractions import Fraction as Q
from itertools import combinations,product
import json,hashlib,time,resource,copy
ROOT=Path(__file__).resolve().parent
PIN='dd5a2e6c496cc4c892cef04a50d16dd9ddc51e53dbb389ea62eafa2c24f46a18'
def require(x,msg):
 if not x: raise ValueError(msg)
def dot(p,n): return p[0]*n[0]+p[1]*n[1]
def prepare(f):
 require(f['L']=='187/40' and f['grid']==6,'wrong target/grid')
 L=Q(f['L']);w=(L-1)/6;A=Q(4143,10000)
 edges=[-A,-A/2,Q(0),A/2,A]
 require(list(map(Q,f['angle_edges']))==edges,'wrong angle edges')
 a=f['family']; require(len(a)==17,'wrong family cardinality')
 require([q['id'] for q in a]==list(range(17)),'wrong labels')
 require(len({q['tile'] for q in a})==17,'repeated tile')
 shapes=[]
 for q in a:
  j,k=q['tile'],q['angle_class'];require(type(j) is int and 0<=j<36 and type(k) is int and 0<=k<4,'tile/bin out of range')
  require(q['literal']==j+36*k,'wrong literal')
  b=list(map(Q,q['box'])); expected=[Q(1,2)+(j%6)*w,Q(1,2)+(j%6+1)*w,Q(1,2)+(j//6)*w,Q(1,2)+(j//6+1)*w]
  require(b==expected,'wrong spatial box')
  t=Q(q['t']);require(edges[k]<=t<=edges[k+1],'fixed angle outside closed bin')
  c=(1-t*t)/(1+t*t);s=2*t/(1+t*t);require(c*c+s*s==1,'not unit rotation')
  vertices=[((sx*c-sy*s)/2,(sx*s+sy*c)/2) for sx,sy in product((-1,1),repeat=2)]
  shapes.append((b,vertices,((c,s),(-s,c))))
 require(f['subsets']==[list(x) for x in combinations(range(17),15)],'family subset coverage')
 return L,shapes

def check_geometry(L,shapes,subset,points):
 require(len(subset)==len(set(subset))==len(points),'wrong point/subset length')
 verts=[];normals=[]
 for i,raw in zip(subset,points):
  require(type(i) is int and 0<=i<len(shapes),'bad index')
  require(len(raw)==2,'bad point dimension');p=tuple(map(Q,raw));b,offsets,n=shapes[i]
  require(b[0]<=p[0]<=b[1] and b[2]<=p[1]<=b[3],'center outside tile')
  vs=[(p[0]+v[0],p[1]+v[1]) for v in offsets]
  require(all(0<=x<=L and 0<=y<=L for x,y in vs),'vertex outside container')
  verts.append(vs);normals.append(n)
 for i,j in combinations(range(len(verts)),2):
  separated=False
  for n in normals[i]+normals[j]:
   ai=[dot(v,n) for v in verts[i]];aj=[dot(v,n) for v in verts[j]]
   if max(ai)<=min(aj) or max(aj)<=min(ai): separated=True;break
  require(separated,'overlapping interiors')
 return True

def rejected(fn):
 try:fn()
 except (ValueError,TypeError,KeyError,ZeroDivisionError):return True
 return False

def main():
 resource.setrlimit(resource.RLIMIT_CPU,(28,30));start=time.process_time();base=ROOT.parent
 sources=[base/'arity15/FAMILY.json',base/'arity15/witnesses.jsonl',base/'coverage-extension/witnesses.jsonl',ROOT/'family_41.json',ROOT/'witnesses.jsonl',ROOT/'fifteen_witnesses.jsonl']
 data={str(p.relative_to(base)):p.read_bytes() for p in sources};hashes={k:hashlib.sha256(v).hexdigest() for k,v in data.items()}
 require(hashes['arity15/FAMILY.json']==PIN,'original family changed')
 f=json.loads(data['arity15/FAMILY.json']);g=json.loads(data['angle-extension/family_41.json'])
 L,old_shapes=prepare(f);L2,new_shapes=prepare(g);require(L==L2,'target differs')
 for old,new in zip(f['family'],g['family']):
  require(all(old[k]==new[k] for k in ['id','tile','angle_class','literal','box']),'different discrete class tuple')
  require(Q(new['t'])==(Q(-41,100) if new['angle_class']==0 else Q(old['t'])),'unexpected angle change')
 registrations=[('arity15/witnesses.jsonl','original'),('coverage-extension/witnesses.jsonl','original'),('angle-extension/witnesses.jsonl','per-row'),('angle-extension/fifteen_witnesses.jsonl','per-row')]
 all_good=[];summaries=[]
 for name,mode in registrations:
  rows=[json.loads(x) for x in data[name].decode().splitlines()];good=[];seen=set()
  for row in rows:
   sub=tuple(row['subset']);require(sub==tuple(sorted(set(sub))) and all(type(i)is int and 0<=i<17 for i in sub),'bad subset')
   require(sub not in seen,'duplicate subset within source');seen.add(sub)
   require(row['status'] in ('OPEN','EXACT_FEASIBLE'),'unexpected status')
   if row['status']=='OPEN':continue
   if mode=='original':require('family_file' not in row,'unexpected alternate family');shapes=old_shapes
   else:require(row['family_file']=='family_41.json','unknown family file');shapes=new_shapes
   check_geometry(L,shapes,sub,row['points']);good.append(row);all_good.append((name,row))
  if name.endswith('fifteen_witnesses.jsonl') or name=='arity15/witnesses.jsonl':require(seen==set(combinations(range(17),15)),'incomplete fifteen family')
  summaries.append({'source':name,'records':len(rows),'exact_checked':len(good),'open_ignored':len(rows)-len(good)})
 require([x['exact_checked'] for x in summaries]==[51,12,1,57],'unexpected witness totals')
 full=(1<<17)-1;covered=bytearray(1<<17);masks=set()
 for _,r in all_good:
  mask=sum(1<<i for i in r['subset']);masks.add(mask);s=mask
  while True:
   covered[s]=1
   if s==0:break
   s=(s-1)&mask
 complements=[full^m for m in masks];counts=[0]*18;missing=[0]*18;minimal=[];minarity=18
 for s in range(1<<17):
  hypergraph_cover=all(s&e for e in complements)
  require(hypergraph_cover==bool(not covered[s]),'direct/dual coverage mismatch')
  n=s.bit_count()
  if covered[s]:counts[n]+=1
  else:
   missing[n]+=1
   if n<minarity:minarity=n;minimal=[s]
   elif n==minarity:minimal.append(s)
 controls={}
 first=next(r for name,r in all_good if name=='angle-extension/fifteen_witnesses.jsonl')
 bad=copy.deepcopy(first);bad['points'][0][0]='-1';controls['outside_container']=rejected(lambda:check_geometry(L,new_shapes,bad['subset'],bad['points']))
 bad=copy.deepcopy(first);bad['points'][1]=bad['points'][0][:];controls['colliding_centers']=rejected(lambda:check_geometry(L,new_shapes,bad['subset'],bad['points']))
 bad=copy.deepcopy(g);bad['family'][0]['t']='0';controls['angle_outside_class0']=rejected(lambda:prepare(bad))
 bad=copy.deepcopy(g);bad['family'][0]['angle_class']=1;controls['wrong_class_literal']=rejected(lambda:prepare(bad))
 require(all(controls.values()),'failed controls')
 for p in sources:require(hashlib.sha256(p.read_bytes()).hexdigest()==hashes[str(p.relative_to(base))],'source changed during run')
 out={'status':'PASS_INDEPENDENT_UNION_GEOMETRY_AND_COVERAGE','L':str(L),'same_discrete_class_tuple':True,'class0_new_t':'-41/100','source_sha256':hashes,'sources':summaries,'total_exact_witnesses':len(all_good),'new_exact_witnesses':len(all_good)-51,'distinct_witness_subsets':len(masks),'masks_enumerated':1<<17,'covered_by_arity':counts,'uncovered_by_arity':missing,'minimum_uncovered_arity':minarity,'complete_through_arity':minarity-1,'minimum_uncovered_subsets':[[i for i in range(17) if s>>i&1] for s in minimal],'controls':controls,'cpu_s':time.process_time()-start,'common17_packing_claimed':False,'producer_imports':False,'scope':'Pure isolated-subpacking nogoods on this fixed coarse class tuple; all OPEN and uncovered sets remain geometrically undecided.'}
 (ROOT/'UNION_INDEPENDENT_CHECK.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
