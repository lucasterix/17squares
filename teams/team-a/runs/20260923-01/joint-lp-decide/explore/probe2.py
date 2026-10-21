"""DISCOVERY ONLY: compare jlp and base joint_lp at fixed tilts."""
import sys, os, time
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, H); sys.path.insert(0, os.path.join(H,'base'))
from fractions import Fraction as Fr
import jlp as J, joint_lp as B
for kind,k,r in [("const",1,1),("switch",None,1),("const",0,1)]:
  for m1,s1,m2,s2 in [(Fr(31,100),1,Fr(31,100),1),(Fr(20711,50000),1,Fr(20711,50000),-1),(Fr(3,10),1,Fr(33,100),-1)]:
    tp=J.make_type(kind,k=k,r=r); st,data,stats=J.decide2(tp,J.Tilt(s1,m1,m1),J.Tilt(s2,m2,m2))
    tpb=B.make_type(kind,k=k,r=r); outb,stb=B.decide2(tpb,B.Tilt(s1,m1,m1),B.Tilt(s2,m2,m2))
    print(kind,k,r,float(m1),s1,float(m2),s2,"new:",st,stats,"base:",outb[0],stb)
    if st=='feasible': print("   labels", data['labels']); print("   point",[float(t) for t in data['point']])
