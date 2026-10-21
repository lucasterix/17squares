"""DISCOVERY ONLY: which jlp rows fail for an R-satisfying switch square."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fractions import Fraction as Fr
import jlp as J, myR
S,D,V=J.S,J.D,J.V
sys.argv=['x']
exec(open('explore/dbg_c3b.py').read().split('found=collections.Counter()')[0])
m=Fr(5,100); sg=1; j=0; aval=S; r=1
tp=J.make_type("switch",r=r); T=J.Tilt(sg,m,m); f=J.f_of_w(J.w_of(m))
cx=(S,S+aval); yb=J.var_boxes(tp,T,T)[1]
for ix in range(13):
  x=cx[0]+f/2+(cx[1]-cx[0]-f)*Fr(ix,12)
  for iy in range(13):
    y=yb[0]+(yb[1]-yb[0])*Fr(iy,12)
    if not ok_atoms(((x,y),(J.c_of(m),sg*J.a_of(m))),[D,D,aval,S,S]): continue
    bxs=J.var_boxes(tp,T,T); zc,db=J.centred(bxs); z=[x,y,x,y,aval]; delta=[p-c for p,c in zip(z,zc)]
    al,dj=J.square_constraints(j,T,tp['sides'][j],tp['nvar'],zc)
    def holds(L):
        co,rh=L.linearize(db); return sum(c*d for c,d in zip(co,delta))<=rh
    print(float(x),float(y),'box',[(float(a),float(b)) for a,b in bxs])
    print('  always fail', [L.name for L in al if not holds(L)])
    for dn,opts in dj:
        print('  ',dn,[lab for lab,lins in opts if all(holds(L) for L in lins)])
    raise SystemExit
