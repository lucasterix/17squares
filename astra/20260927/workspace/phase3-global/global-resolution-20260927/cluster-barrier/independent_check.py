"""Independent exact vertex/SAT verifier. No producer or solver imports."""
from pathlib import Path
from fractions import Fraction as Q
from itertools import combinations,product
import json,hashlib,time,resource,copy
ROOT=Path(__file__).resolve().parent
PIN='53b3ffce029ba12536f1516092cae241bbdbdedf06e94ff72688b167931ec5a9'
def require(x,msg):
 if not x: raise ValueError(msg)
def dot(p,n): return p[0]*n[0]+p[1]*n[1]
def prepare(f):
 require(f['L']=='467/100' and f['grid']==6,'wrong target/grid')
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
 require(f['subsets']==[list(x) for x in combinations(range(17),4)],'family subset coverage')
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

def check_rows(f,rows):
 L,shapes=prepare(f);expected=set(combinations(range(17),4));seen=set()
 for row in rows:
  sub=tuple(row['subset']);require(sub in expected and sub not in seen,'foreign/duplicate subset')
  require(row['status']=='EXACT_FEASIBLE','unproved row');seen.add(sub)
  check_geometry(L,shapes,sub,row['points'])
 require(seen==expected,'missing subset')
 return len(seen)

def rejected(fn):
 try: fn()
 except (ValueError,KeyError,TypeError,ZeroDivisionError):return True
 return False

def main():
 resource.setrlimit(resource.RLIMIT_CPU,(28,30));start=time.process_time()
 raw=(ROOT/'FAMILY.json').read_bytes();require(hashlib.sha256(raw).hexdigest()==PIN,'family pin mismatch')
 require((ROOT/'FAMILY.sha256').read_text().strip()==PIN,'family sidecar mismatch')
 f=json.loads(raw);rows=[json.loads(x) for x in (ROOT/'witnesses.jsonl').read_text().splitlines()]
 count=check_rows(f,rows);L,shapes=prepare(f);controls={}
 for name,mutate in [('outside_container',lambda r:r['points'][0].__setitem__(0,'-1')),('same_center',lambda r:r['points'].__setitem__(1,r['points'][0][:])),('bad_dimension',lambda r:r['points'][0].append('0')),('bad_number',lambda r:r['points'][0].__setitem__(0,'NaN'))]:
  r=copy.deepcopy(rows[0]);mutate(r);controls[name]=rejected(lambda:check_geometry(L,shapes,r['subset'],r['points']))
 for name,mutate in [('duplicate_label',lambda g:g['family'][1].__setitem__('id',0)),('duplicate_tile',lambda g:g['family'][1].__setitem__('tile',g['family'][0]['tile'])),('wrong_angle_bin',lambda g:g['family'][0].__setitem__('angle_class',3)),('wrong_box',lambda g:g['family'][0]['box'].__setitem__(0,'0')),('missing_declared_subset',lambda g:g['subsets'].pop())]:
  g=copy.deepcopy(f);mutate(g);controls[name]=rejected(lambda:prepare(g))
 # Cheap coverage controls trigger before any expensive second full replay.
 controls['duplicate_witness']=rejected(lambda:check_rows(f,[rows[0],rows[0]]))
 controls['missing_witnesses']=rejected(lambda:check_rows(f,[]))
 # Boundary geometry: two unit axis squares touch each other and the walls.
 vs=[(Q(x,2),Q(y,2)) for x,y in product((-1,1),repeat=2)];ns=((Q(1),Q(0)),(Q(0),Q(1)))
 axis=[([Q(0),Q(2),Q(0),Q(2)],vs,ns)]*2
 controls['closed_contact_accepted']=check_geometry(Q(2),axis,(0,1),[['1/2','1/2'],['3/2','1/2']])
 controls['tiny_overlap_rejected']=rejected(lambda:check_geometry(Q(2),axis,(0,1),[['1/2','1/2'],[str(Q(3,2)-Q(1,10**20)),'1/2']]))
 require(all(controls.values()),'negative or boundary control failed')
 result={'status':'PASS_INDEPENDENT_EXACT_FOUR_CLUSTER_WITNESSES','family_sha256':PIN,'witnesses_sha256':hashlib.sha256((ROOT/'witnesses.jsonl').read_bytes()).hexdigest(),'complete_subsets':count,'L':'467/100','unique_grid_labels':17,'controls':controls,'cpu_s':time.process_time()-start,'producer_imported':False,'solver_imported':False,'common_17_packing_claimed':False,'scope':'All four-object projections of one fixed coarse assignment feasible; excludes completeness of pure <=4 positive-literal geometric nogoods at this resolution, not richer global constraints.'}
 (ROOT/'INDEPENDENT_CHECK.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
