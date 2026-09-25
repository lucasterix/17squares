"""Exact all-chord countercheck on the NEW joint-model witness."""
from check import *
d=json.loads((HERE/'WITNESS_SIMPLE.json').read_text());p=[(F(o['x']),F(o['y'])) for o in d['squares']];u=[(F(o['cos']),F(o['sin'])) for o in d['squares']];sig=F(d['sigma'])
def clip(P,n,r):
 out=[]
 for v,w in zip(P,P[1:]+P[:1]):
  a=base.dot(n,v)-r;b=base.dot(n,w)-r
  if a<=0:out.append(v)
  if a*b<0:out.append(tuple(v[k]+a/(a-b)*(w[k]-v[k]) for k in (0,1)))
 return out
found=None
for ov in json.loads((HERE/'EXACT_CHECK.json').read_text())['core_checks']['full_square_overlaps']:
 i,j=ov['pair'];vv=base.rectangle(p[i],u[i]);poly=[vv[0],vv[2],vv[3],vv[1]]
 for n in [u[j],base.J(u[j]),tuple(-x for x in u[j]),tuple(-x for x in base.J(u[j]))]:poly=clip(poly,n,base.dot(n,p[j])+F(1,2))
 for a in d['near_indices']:
  for k in (0,1):
   n=(1,0) if k==0 else (0,1)
   q=clip(poly,n,p[a][k]+sig/2);q=clip(q,tuple(-x for x in n),-p[a][k]+sig/2)
   if len(q)<3:continue
   z=tuple(sum(v[t] for v in q)/len(q) for t in (0,1))
   if abs(z[k]-p[a][k])>=sig/2:continue
   if not all(abs(base.dot(n,base.sub(z,p[t])))<F(1,2) for t in (i,j) for n in [u[t],base.J(u[t])]):continue
   found={'full_square_pair':[i,j],'core_strip_square':a,'axis':k,'interior_overlap_point':list(map(str,z))};break
  if found:break
 if found:break
assert found
(HERE/'STRONGER_MODEL_COUNTERCHECK.json').write_text(json.dumps(found,indent=2)+'\n');print('Stronger all-chord model fails:',found)
