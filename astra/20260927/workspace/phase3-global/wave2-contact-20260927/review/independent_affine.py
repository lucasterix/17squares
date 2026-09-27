from independent_physical import *
A=P.parent/'affine-filter'
def features(b):
 status,old,physical,removed=geometry(b);poses=list(map(pose,b['sq']));rows=[];gone=0
 for desc in physical:
  if desc[0]=='wall':
   _,a,k,ax,right=desc;sg=1-2*right;p=vecadd(poses[a][0],poses[a][2][k]);M=mul(p[1-ax],sg*(1 if ax==1 else -1))
   rows.append((desc,[(iv(sg),{3*a+ax:1}),(M,{3*a+2:1})],-right))
  else:
   _,a,bidx,e,k=desc;ca=poses[a][0];cb=poses[bidx][0];normal=poses[bidx][1][e];p=vecadd(ca,poses[a][2][k])
   M=sub(mul(p[0],normal[1]),mul(p[1],normal[0]));other=add(sub(mul(cb[0],normal[1]),mul(cb[1],normal[0])),iv('-1/2','1/2'))
   M=(max(M[0],other[0]),min(M[1],other[1]))
   if M[0]>M[1]:gone+=1;continue
   rows.append((desc,[(normal[0],{3*a:1,3*bidx:-1}),(normal[1],{3*a+1:1,3*bidx+1:-1}),(M,{3*a+2:1,3*bidx+2:-1})],0))
 return status,rows,gone
if __name__=='__main__':
 start=time.process_time();wall=time.monotonic();resource.setrlimit(resource.RLIMIT_CPU,(850,860))
 freeze=json.loads((A/'FREEZE.json').read_text())
 for key,path in [('family_sha256',S/'FAMILY.json'),('physical_core_sha256',S/'core.py'),('core_sha256',A/'core.py')]:assert h(path)==freeze[key]
 boxes=json.loads((S/'FAMILY.json').read_text())['boxes'];assert [b['id'] for b in boxes]==freeze['ids']
 certs=[json.loads(s) for s in (A/'certificates.jsonl').read_text().splitlines()];assert [c['id'] for c in certs]==freeze['ids']
 out=[]
 for b,c in zip(boxes,certs):
  status,rows,gone=features(b);record={'id':b['id'],'kind':c['kind'],'rows':len(rows),'removed':gone}
  if c['kind']=='EMPTY':assert status=='EMPTY'
  elif c['kind']=='NO_MINIMIZER_AFFINE':
   assert c['delta_L']=='-1';v=list(map(F,c['coefficients']));assert len(v)==3*len(b['sq']);bounds=[]
   for desc,terms,const in rows:
    z=iv(const)
    for coeff,expr in terms:z=add(z,mul(coeff,sum(v[j]*k for j,k in expr.items())))
    assert z[0]>=0,(desc,z);bounds.append(z[0])
   record['minimum_lower']=str(min(bounds)) if bounds else None;record['zero_rows']=sum(x==0 for x in bounds)
  else:assert c['kind']=='OPEN'
  out.append(record)
 r={'ok':True,'complete':True,'boxes':len(boxes),'cpu_s':time.process_time()-start,'wall_s':time.monotonic()-wall,'records':out,'sources':{str(p):h(p) for p in [Path(__file__),P/'independent_physical.py',A/'FREEZE.json',A/'certificates.jsonl']}}
 (P/'INDEPENDENT_AFFINE.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ('records','sources')}))
