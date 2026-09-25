"""Author prototype of FREE-SQUARE-Q4, with optional rational centre box.
Exact arithmetic only. A complete negative result requires exhausting every
sector and line pair. No global 17-square claim. Independent audit pending.
"""
from fractions import Fraction as F
from functools import cmp_to_key
from itertools import combinations
from rational_poly import *
import json,sys,time
D=P([1,0,1]);C=P([1,0,-1]);S=P([0,2]);U=(C,S);V=(neg(S),C)

def dotp(n,z):return add(scale(n[0],z[0]),scale(n[1],z[1]))
def J(v):return (-v[1],v[0])
def sign(x):return (x>0)-(x<0)
def abs_poly(p,mid):
 s=sign(ev(p,mid));assert s or p==(0,)
 return scale(p,s)
def parse_square(obj):
 p=(F(obj['x']),F(obj['y']));u=(F(obj['cos']),F(obj['sin']));k=F(obj.get('side','1'))
 assert u[0]*u[0]+u[1]*u[1]==1 and k>0
 return p,u,k

def make_rows(obstacles,L,a,mid,centre_box):
 rows=[]
 def push(nx,ny,rhs,group,tag):rows.append((P(nx),P(ny),P(rhs),group,tag))
 width=scale(add(C,S),a/2)
 for n,b,tag in [((-1,0),F(0),'left'),((1,0),L,'right'),((0,-1),F(0),'bottom'),((0,1),L,'top')]:
  push(scale(D,n[0]),scale(D,n[1]),sub(scale(D,b),width),-1,tag)
 if centre_box is not None:
  x0,x1,y0,y1=map(F,centre_box);assert x0<=x1 and y0<=y1
  for n,b,tag in [((-1,0),-x0,'box_left'),((1,0),x1,'box_right'),((0,-1),-y0,'box_bottom'),((0,1),y1,'box_top')]:
   push(scale(D,n[0]),scale(D,n[1]),scale(D,b),-1,tag)
 for i,(p,u,k) in enumerate(obstacles):
  for e in (u,J(u)):
   for s in (-1,1):
    n=(s*e[0],s*e[1]);proj_u=dotp(U,n);proj_v=dotp(V,n)
    h=scale(add(abs_poly(proj_u,mid),abs_poly(proj_v,mid)),a/2)
    rhs=sub(scale(D,n[0]*p[0]+n[1]*p[1]-k/2),h)
    push(scale(D,n[0]),scale(D,n[1]),rhs,i,'fixed')
  for n in (U,V,(neg(U[0]),neg(U[1])),(neg(V[0]),neg(V[1]))):
   h=scale(add(abs_poly(dotp(n,u),mid),abs_poly(dotp(n,J(u)),mid)),k/2)
   rhs=sub(sub(dotp(n,p),scale(D,a/2)),h)
   push(n[0],n[1],rhs,i,'rotating')
 return rows

def geometry_predicate(rows,slacks,m):
 good=[False]*m
 for row,v in zip(rows,slacks):
  if row[3]<0:
   if not v:return False
  elif v:good[row[3]]=True
 return all(good)

def witness(q,nx,ny,det,pair,sector):
 q=value(q)
 if isinstance(q,F):
  return {'q':str(q),'x':str(ev(nx,q)/ev(det,q)),'y':str(ev(ny,q)/ev(det,q)),
          'cos':str((1-q*q)/(1+q*q)),'sin':str(2*q/(1+q*q)),
          'support_line_pair':list(pair),'sector':list(map(str,sector))}
 return {'q_algebraic':describe(q),'x_numerator':list(map(str,nx)),'y_numerator':list(map(str,ny)),
         'coordinate_denominator':list(map(str,det)),'support_line_pair':list(pair),'sector':list(map(str,sector))}

def solve(data):
 start=time.monotonic();L=F(data['L']);a=F(data.get('moving_side','1'));assert L>0 and a>0
 obstacles=[parse_square(o) for o in data['obstacles']];m=len(obstacles);box=data.get('centre_box');breaks={F(0),F(1)}
 for _,u,_ in obstacles:
  c,s=u
  for _ in range(4):
   if c>=0 and s>=0:break
   c,s=-s,c
  assert c>=0 and s>=0
  breaks.add(s/(1+c))
 breaks=sorted(breaks)
 stats={'sectors':len(breaks)-1,'line_pairs':0,'nonparallel_pairs':0,'event_roots_before_dedup':0,'predicate_evaluations':0,'max_reduced_degree':0}
 def finish(w=None):return {'status':'feasible' if w is not None else 'infeasible','complete':True,'witness':w,'stats':stats,'seconds':time.monotonic()-start,'audit_status':'author prototype; independent audit pending'}
 for lo,hi in zip(breaks,breaks[1:]):
  rows=make_rows(obstacles,L,a,(lo+hi)/2,box)
  # Fixed-angle endpoints first. This retains sector boundary contacts and
  # may find a rational positive witness before any quartic isolation.
  for q in (lo,hi):
   for i,j in combinations(range(len(rows)),2):
    r,s=rows[i],rows[j];av,bv,cv=[ev(p,q) for p in r[:3]];dv,evv,fv=[ev(p,q) for p in s[:3]];dd=av*evv-bv*dv
    if not dd:continue
    x=(cv*evv-bv*fv)/dd;y=(av*fv-cv*dv)/dd
    stats['predicate_evaluations']+=1
    if geometry_predicate(rows,[ev(t[2],q)-ev(t[0],q)*x-ev(t[1],q)*y>=0 for t in rows],m):
     return finish(witness(q,(x,),(y,),(F(1),),(i,j),(lo,hi)))
  for i,j in combinations(range(len(rows)),2):
   stats['line_pairs']+=1;r,s=rows[i],rows[j]
   det=sub(mul(r[0],s[1]),mul(r[1],s[0]))
   if det==(0,):continue
   assert not roots(det,lo,hi),'Unaccounted interior parallelism'
   stats['nonparallel_pairs']+=1
   nx=sub(mul(r[2],s[1]),mul(r[1],s[2]));ny=sub(mul(r[0],s[2]),mul(r[2],s[0]))
   checks=[];events=[]
   for t in rows:
    num=sub(mul(t[2],det),add(mul(t[0],nx),mul(t[1],ny)))
    g=gcdp(num,det);num,rem=divrem(num,g);den,remd=divrem(det,g);assert rem==remd==(0,)
    assert len(num)<=5,'Quartic degree claim failed'
    stats['max_reduced_degree']=max(stats['max_reduced_degree'],len(num)-1)
    checks.append((num,den));rr=roots(num,lo,hi);events.extend(rr);stats['event_roots_before_dedup']+=len(rr)
   events.sort(key=cmp_to_key(cmp));unique=[]
   for q in events:
    if not unique or cmp(q,unique[-1])!=0:unique.append(q)
   endpoints=[lo]+unique+[hi]
   candidates=unique+[between(x,y) for x,y in zip(endpoints,endpoints[1:])]
   for q in candidates:
    stats['predicate_evaluations']+=1
    den_signs=[sign_at(den,q) for _,den in checks]
    assert all(den_signs),'Candidate has a zero coordinate denominator'
    slacks=[sign_at(num,q)*ds>=0 for (num,_),ds in zip(checks,den_signs)]
    if geometry_predicate(rows,slacks,m):return finish(witness(q,nx,ny,det,(i,j),(lo,hi)))
 return finish()

if __name__=='__main__':
 data=json.load(open(sys.argv[1]));result=solve(data)
 output=json.dumps(result,indent=2)+'\n'
 if len(sys.argv)>2:open(sys.argv[2],'w').write(output)
 print(output)
