"""DISCOVERY ONLY (HEURISTIC): refine the F > D near-miss of fd_search.py; print violated atoms."""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fractions import Fraction as F
import jlp as J, myR
def obj(p, s1=1, s2=-1, den=10**9):
    x1, y1, x2, y2, m1, m2 = [F(v).limit_denominator(den) for v in p]
    if not (0 <= m1 <= J.MMAX and 0 <= m2 <= J.MMAX): return 9.0, None
    sq1 = ((x1, y1), (J.c_of(m1), s1 * J.a_of(m1))); sq2 = ((x2, y2), (J.c_of(m2), s2 * J.a_of(m2)))
    at = myR.evaluate(sq1, sq2, 1, (J.D, J.S, J.S))
    return float(myR.total_excess(at)), (sq1, sq2, at)
random.seed(11)
p = [1.484381, 1.484342, 2.337795, 2.337832, 7e-06, 0.414212]
f, _ = obj(p)
for rnd in range(6):
    step = [10 ** -(3 + rnd)] * 4 + [10 ** -(4 + rnd)] * 2
    for it in range(1500):
        q = [a + random.gauss(0, 1) * s * (random.random() < 0.5) for a, s in zip(p, step)]
        fq, _ = obj(q)
        if fq < f: p, f = q, fq
    print('round', rnd, 'total excess', f, [round(t, 9) for t in p], flush=True)
val, data = obj(p)
for a in myR.violated(data[2]): print('  VIOL', a['name'][:60], float(a['excess']))
print('F-D =', float(J.f_of_w(J.w_of(F(p[4]).limit_denominator(10**9))) + J.f_of_w(J.w_of(F(p[5]).limit_denominator(10**9))) - J.S - J.D))
