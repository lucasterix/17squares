import time, sys
sys.path.insert(0, '..')
from fractions import Fraction as Fr
import joint_lp as J
m = Fr(2, 5)
tp = J.make_type("switch", r=3)
t0=time.time(); out, st = J.decide(tp, J.Tilt(1, m, m), J.Tilt(-1, m, m), extra_pair=J.poke_sums); print("switch r=3 PW tilts + pokesums:", out[0], st, time.time()-t0)
m2=Fr(348,841)
tp = J.make_type("const", k=1, r=1)
t0=time.time(); out, st = J.decide(tp, J.Tilt(1, m2, m2), J.Tilt(1, m2, m2), extra_pair=J.poke_sums); print("const 1,1 ~45/45:", out[0], st, time.time()-t0)
tp = J.make_type("const", k=0, r=1)
t0=time.time(); out, st = J.decide(tp, J.Tilt(1, m2, m2), J.Tilt(-1, m2, m2), extra_pair=J.poke_sums); print("const 0,1 ~45/-45:", out[0], st, time.time()-t0)
# a box
tp = J.make_type("const", k=1, r=1)
t0=time.time(); out, st = J.decide(tp, J.Tilt(1, Fr(3,10), Fr(4,10)), J.Tilt(1, Fr(3,10), Fr(4,10)), extra_pair=J.poke_sums); print("const 1,1 box:", out[0], st, time.time()-t0)
t0=time.time(); out, st = J.decide(tp, J.Tilt(1, 0, J.MMAX), J.Tilt(1, 0, J.MMAX), extra_pair=J.poke_sums); print("const 1,1 full box:", out[0], st, time.time()-t0)
