"""DISCOVERY ONLY: timing and verdicts of decide2 on a few boxes."""
import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fractions import Fraction as Fr
import jlp as J
cases = [("const",1,1), ("const",0,0), ("const",0,1), ("switch",None,0), ("switch",None,1)]
for kind,k,r in cases:
    tp = J.make_type(kind,k=k,r=r)
    for (s1,a1,b1,s2,a2,b2) in [(1,Fr(30,100),Fr(32,100),1,Fr(30,100),Fr(32,100)),
                                (1,Fr(38,100),Fr(40,100),-1,Fr(38,100),Fr(40,100)),
                                (1,Fr(40,100),J.MMAX,1,Fr(40,100),J.MMAX),
                                (1,Fr(20,100),Fr(25,100),-1,Fr(30,100),Fr(35,100))]:
        t0=time.time()
        st, data, stats = J.decide2(tp, J.Tilt(s1,a1,b1), J.Tilt(s2,a2,b2))
        size = len(json.dumps(data, default=str)) if st=='infeasible' else 0
        print(kind,k,r,(s1,float(a1),float(b1)),(s2,float(a2),float(b2)), st, stats, "%.2fs"%(time.time()-t0), "certsize", size, flush=True)
