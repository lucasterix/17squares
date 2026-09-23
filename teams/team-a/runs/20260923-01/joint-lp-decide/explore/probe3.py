"""DISCOVERY ONLY: box half-width needed for infeasibility around sample centres."""
import sys, os, time
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, H)
from fractions import Fraction as Fr
import jlp as J
for kind,k,r in [("const",1,1),("switch",None,1),("const",0,1),("switch",None,0)]:
  tp=J.make_type(kind,k=k,r=r)
  for m1,s1,m2,s2 in [(Fr(31,100),1,Fr(31,100),1),(Fr(4,10),1,Fr(4,10),-1),(Fr(22,100),1,Fr(33,100),-1),(Fr(15,100),1,Fr(40,100),1)]:
    out=[]
    for h in [Fr(1,50),Fr(1,100),Fr(1,200),Fr(1,400),Fr(1,800),Fr(1,1600)]:
        T1=J.Tilt(s1,max(0,m1-h),min(J.MMAX,m1+h)); T2=J.Tilt(s2,max(0,m2-h),min(J.MMAX,m2+h))
        st,data,stats=J.decide2(tp,T1,T2)
        out.append((float(h), st[0], stats['lps']))
        if st=='infeasible': break
    print(kind,k,r,float(m1),s1,float(m2),s2,out,flush=True)
