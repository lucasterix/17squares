"""Exact rational controls for the proved path mechanism, not its proof."""
from fractions import Fraction as F
from pathlib import Path
from itertools import combinations
import json,math
HERE=Path(__file__).resolve().parent
def wlow(t):return 1+t-t*t/2-t*t*t/6
rho=F(1,10000);a=F(1001,2000);h=F(2001,2000);V=F(11689,2500)
centres=[(a+h*(j+F(r%2,2)),a+F(7*r,8)) for r in range(5) for j in range(4 if r<4 else 1)]
assert len(centres)==17
assert h-3*rho>1 and h*h/4+F(49,64)>h*h
assert h*h/4+F(49,64)<F(101,100)**2
assert all(min(x,y,V-x,V-y)-rho>F(1,2) for x,y in centres)
assert wlow(F(1,500))>2*(a+rho)
assert wlow(F(1,500))>2*(h+3*rho)-1
assert wlow(F(1,40))>2*(F(101,100)+3*rho)-1
assert F(5066,1033)>V
def sqrt_up(v):
 scale=10**6;n=v.numerator*scale*scale//v.denominator;k=math.isqrt(n)
 if F(k*k,scale*scale)<v:k+=1
 return F(k,scale)
def angle_upper(z):
 assert z>=1
 for k in range(1,786):
  t=F(k,1000)
  if wlow(t)>z:return t
 return F(4,5) # > pi/4, with the final width capped separately.
def graph_screen(p,L,rho=F(0)):
 n=len(p);dd=[[None]*n for _ in p]
 b=[angle_upper(2*(min(x,y,L-x,L-y)+rho)) for x,y in p]
 for i,j in combinations(range(n),2):
  r=sqrt_up(sum((p[i][k]-p[j][k])**2 for k in (0,1)))+3*rho
  dd[i][j]=dd[j][i]=angle_upper(2*r-1)
 # Nonnegative complete graph; Bellman-Ford relaxation is sufficient.
 for _ in range(n-1):
  old=b[:]
  for i in range(n):b[i]=min([old[i]]+[old[j]+dd[i][j] for j in range(n) if i!=j])
  if b==old:break
 width=sorted([min(F(707107,500000),1+t) for t in b],reverse=True)
 assert F(707107,500000)**2>2
 bound=2+sum(1/w for w in width[:3])
 return {'angle_upper_radians':list(map(str,b)),'width_upper_descending':list(map(str,width)),'L_lower_from_rank':str(bound),'excluded':bound>L}
negative=graph_screen(centres,V,rho);assert negative['excluded']
e1=json.loads((HERE.parent/'spatial-structure-20260924/inputs/e1v.json').read_text())
positive=graph_screen([(F(o['x']),F(o['y'])) for o in e1['squares']],F(e1['L']));assert not positive['excluded']
out={'status':'PASS','negative_centre_boxes':{'rho':str(rho),'centres':[[str(x),str(y)] for x,y in centres],**negative},'E1V_control':positive,'scope':'Author proof candidate; not a global centre cover.'}
(HERE/'CHECKS.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
