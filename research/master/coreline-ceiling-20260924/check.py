"""Exact direct geometry replay, independent of the LP and selected rows."""
from fractions import Fraction as F
from pathlib import Path
from itertools import combinations,product
import json
HERE=Path(__file__).resolve().parent
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def J(n):return -n[1],n[0]
def rectangle(p,u,width=F(1),height=F(1)):
 v=J(u)
 return [tuple(p[k]+(sx*width*u[k]+sy*height*v[k])/2 for k in (0,1)) for sx,sy in product((-1,1),repeat=2)]
def separated(a,b,axes):
 margins=[]
 for n in axes:
  aa=[dot(n,z) for z in a];bb=[dot(n,z) for z in b]
  margins.extend([min(bb)-max(aa),min(aa)-max(bb)])
 return max(margins)
def replay(data):
 L=F(data['L']);sig=F(data['sigma']);A=set(data['near_indices']);T=set(range(17))-A
 assert sig==F(3937,4000) and len(A)==10 and len(T)==7 and len(data['squares'])==17
 p=[(F(o['x']),F(o['y'])) for o in data['squares']]
 u=[(F(o['cos']),F(o['sin'])) for o in data['squares']]
 assert all(dot(v,v)==1 for v in u) and all(u[i]==(1,0) for i in A)
 body=[rectangle(x,v) for x,v in zip(p,u)]
 walls=[min(x,y,L-x,L-y) for q in body for x,y in q];assert min(walls)>=0
 bar_margins=[]
 for i in sorted(A):
  for w,h in [(sig,F(1)),(F(1),sig)]:
   bar=rectangle(p[i],u[i],w,h)
   for j in range(17):
    if j==i:continue
    margin=separated(bar,body[j],[u[i],J(u[i]),u[j],J(u[j])]);assert margin>=0,(i,j,w,h)
    bar_margins.append(margin)
 tt=[separated(body[i],body[j],[u[i],J(u[i]),u[j],J(u[j])]) for i,j in combinations(sorted(T),2)];assert min(tt)>=0
 eps=F(1,64);clow=F(8191,8192);s1=[];s2=[]
 for i,j in combinations(sorted(A),2):
  dx,dy=map(abs,sub(p[j],p[i]));s1.append(max(dx+eps*dy,dy+eps*dx)-1)
 for i in sorted(A):
  for j in sorted(T):
   dx,dy=sub(p[j],p[i]);c,s=u[j];w=abs(c)+abs(s);rhs=(1+w*clow-abs(abs(c)-abs(s))*eps)/2
   s2.append(max(abs(c*dx+s*dy),abs(-s*dx+c*dy),abs(dx)+eps*abs(dy),abs(dy)+eps*abs(dx))-rhs)
 assert min(s1)>=0 and min(s2)>=0
 widths=sorted((abs(c)+abs(s) for c,s in u),reverse=True)
 assert widths[0]>F(2289,2000) and widths[1]>F(5479,5000) and widths[2]>F(21,20)
 rank=F(2)+sum(1/w for w in widths[:3]);assert L>=rank
 assert L==F(2337,500) and L<F(9351,2000)
 overlaps=[]
 for i,j in combinations(range(17),2):
  margin=separated(body[i],body[j],[u[i],J(u[i]),u[j],J(u[j])])
  if margin<0:overlaps.append({'pair':[i,j],'largest_separation_margin':str(margin)})
 assert overlaps,'This is intended to be a nonpacking model witness.'
 return {'status':'PASS','L':str(L),'below_U_via':'2337/500 < 9351/2000 < U (inherited E1 root enclosure)',
  'bar_checks':len(bar_margins),'T_pair_checks':len(tt),'S1_checks':len(s1),'S2_checks':len(s2),
  'minimum_wall_margin':str(min(walls)),'minimum_bar_margin':str(min(bar_margins)),
  'minimum_T_pair_margin':str(min(tt)),'minimum_S1_margin':str(min(s1)),'minimum_S2_margin':str(min(s2)),
  'FC1_rank_rhs':str(rank),'rank_screens':'CM9, H16-R3, H16W105, FC1-RANK pass; seven tilts >1/64',
  'full_square_overlaps':overlaps,'packing':False,'audit':'author direct checker; non-author audit pending'}
if __name__=='__main__':
 data=json.loads((HERE/'WITNESS_SIMPLE.json').read_text());r=replay(data)
 (HERE/'EXACT_CHECK.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
