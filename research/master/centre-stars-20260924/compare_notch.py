"""Finite controls against the previously audited general rotation solver.
This is not a non-author analytic audit and does not rerun discovery.
"""
from pathlib import Path
from fractions import Fraction as F
import sys,json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'spatial-structure-20260924'))
from exact_rotation import pair_branches,solve
controls=[]
for raw in [('7/30','23/80','9/20'),('7/30','23/80','449/1000'),('7/30','23/80','451/1000'),
            ('7/10','1/10','49/100'),('49/100','1/100','49/100'),('1/4','1/4','2/5'),
            ('1/4','1/4','49/100'),('0','3/4','49/100')]:
    a,b,d=map(F,raw);v,w=(a,d),(d,b);z=tuple(v[i]-w[i] for i in (0,1))
    den=sum(t*t for t in z)
    t=F(0) if not den else max(F(0),min(F(1),-sum(w[i]*z[i] for i in (0,1))/den))
    expect=sum((w[i]+t*z[i])**2 for i in (0,1))>=F(1,4)
    r=solve([pair_branches((d,0),(F(-1,2),a+F(1,2)),(F(1),F(0))),
             pair_branches((d,0),(F(-1,2),-b-F(1,2)),(F(1),F(0)))])
    assert expect==r['feasible'],(raw,expect,r)
    controls.append({'a':str(a),'b':str(b),'d':str(d),'criterion':expect,'exact_rotation':r})
out={'scope':'Eight exact controls against the previously audited general rotation solver; not an independent analytic audit','controls':controls}
(HERE/'NOTCH_SOLVER_COMPARISON.json').write_text(json.dumps(out,indent=2)+'\n')
print('PASS: eight exact notch/general-SAT comparisons, including equality and endpoint cases.')
