import sys, time, math
from fractions import Fraction as F
import bb, rig, e1data
th0 = F(501950410202322, 10**13); p70 = F(366237863834466, 10**13)
T = bb.U_HI + F(1, 10**5)
cases = [('full', (th0-F(5,2), th0-F(2)), (p70-F(1,2), p70), F(1,10), {'r313':1,'r48':1}),
         ('full', (th0-F(5,2), th0-F(2)), (p70-F(1,2), p70), F(1,10), {'r313':-1,'r48':-1}),
         ('chain', (th0+F(1,2), th0+F(1)), None, F(1,10), {'r38':1,'r80':1,'d2':1,'d6':1,'d14':1}),
         ('chain', (th0+F(1,2), th0+F(1)), None, F(1,10), {'r38':-1,'r80':-1,'d2':-1,'d6':-1,'d14':-1})]
which = [int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else range(len(cases))
for i in which:
    model, th, p7, w, orth = cases[i]
    lo, hi = bb.box(model, th, p7, w, orth)
    t0 = time.process_time()
    status, tree, st = bb.certify_root(model, lo, hi, T, max_nodes=int(sys.argv[2]) if len(sys.argv) > 2 else 400)
    print(i, model, status, {k: (round(v, 7) if isinstance(v, float) else v) for k, v in st.items() if k != 'below'}, 'cpu %.1f' % (time.process_time()-t0), flush=True)
