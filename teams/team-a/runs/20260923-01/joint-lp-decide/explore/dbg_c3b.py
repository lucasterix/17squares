"""DISCOVERY ONLY: grid search for single switch squares satisfying their R atoms."""
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fractions import Fraction as Fr
import jlp as J, myR
S,D,V=J.S,J.D,J.V
def ok_atoms(sq, a):
    Vx = myR.vertices(*sq)
    if any(not (0<=p[0]<=V and 0<=p[1]<=V) for p in Vx): return False
    knots=(sorted({p[0] for p in Vx}), sorted({p[1] for p in Vx}))
    for axis,k,lo,hi,kind in myR.pieces_for(1,a,S,D):
        if kind!='full' or not lo<hi: continue
        cuts=sorted({lo,hi}|{t for t in knots[axis] if lo<t<hi})
        for p,q in zip(cuts,cuts[1:]):
            ch=myR.chord_limits(Vx,axis,p,q)
            if ch is None: continue
            if myR.gap_signed(ch,J.G)>0: return False
    return True
found=collections.Counter()
for mi in range(1,41,4):
  m=Fr(mi,100)
  for sg in (1,-1):
    f=J.f_of_w(J.w_of(m))
    for j in (0,1):
      aval = S if j==0 else D
      cx = (S, S+aval) if j==0 else (2*S+aval, 3*S+D)
      if cx[1]-cx[0] < f: continue
      N=16
      for ix in range(N+1):
        x=cx[0]+f/2+(cx[1]-cx[0]-f)*Fr(ix,N)
        for iy in range(N+1):
          y=S+f/2+(S+D-f)*Fr(iy,N)
          if ok_atoms(((x,y),(J.c_of(m),sg*J.a_of(m))),[D,D,aval,S,S]):
             found[(float(m),sg,j)]+=1
print(found)
