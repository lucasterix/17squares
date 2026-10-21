import time, sys
sys.path.insert(0, '..')
from fractions import Fraction as Fr
import joint_lp as J
m2=Fr(348,841)
for kind,k,r,T1,T2 in [("switch",None,3,J.Tilt(1,Fr(2,5),Fr(2,5)),J.Tilt(-1,Fr(2,5),Fr(2,5))),
                       ("const",1,1,J.Tilt(1,m2,m2),J.Tilt(1,m2,m2)),
                       ("const",0,1,J.Tilt(1,m2,m2),J.Tilt(-1,m2,m2)),
                       ("const",1,1,J.Tilt(1,Fr(3,10),Fr(4,10)),J.Tilt(1,Fr(3,10),Fr(4,10))),
                       ("const",1,1,J.Tilt(1,Fr(38,100),Fr(40,100)),J.Tilt(1,Fr(38,100),Fr(40,100))),
                       ("const",1,1,J.Tilt(1,Fr(0),Fr(1,10)),J.Tilt(1,Fr(0),Fr(1,10)))]:
    tp=J.make_type(kind,k=k,r=r); t0=time.time(); out,st=J.decide2(tp,T1,T2)
    print(kind,k,r,(T1.m0,T1.m1),(T2.m0,T2.m1),out[0],st,"%.2fs"%(time.time()-t0), out[2] if out[0]=='feasible' else '')
