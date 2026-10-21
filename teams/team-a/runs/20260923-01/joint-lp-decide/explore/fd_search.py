"""DISCOVERY ONLY (HEURISTIC): local search for an exact R configuration in the F > D region of
const11 near the best unresolved LP point of the patch run.  Objective = myR total excess (exact
evaluation at rationalised parameters).  Any zero would be re-checked exactly by myR (all atoms <= 0)."""
import sys, os, json, random, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fractions import Fraction as F
import jlp as J, myR
d = json.load(open('certs_patch/const11.summary.json'))
U = sorted(d['unresolved'], key=lambda u: u['myR']['total_float'])
def obj(p, s1, s2):
    x1, y1, x2, y2, m1, m2 = [F(v).limit_denominator(10**7) for v in p]
    if not (0 <= m1 <= J.MMAX and 0 <= m2 <= J.MMAX): return 9.0, None
    sq1 = ((x1, y1), (J.c_of(m1), s1 * J.a_of(m1))); sq2 = ((x2, y2), (J.c_of(m2), s2 * J.a_of(m2)))
    at = myR.evaluate(sq1, sq2, 1, (J.D, J.S, J.S))
    return float(myR.total_excess(at)), (sq1, sq2, at)
best_overall = None
random.seed(3)
for u in U[:3]:
    b = u['b']; s1, s2 = b[0], b[3]
    p = [float(F(t)) for t in u['point'][:4]] + [float(F(u['myR']['m1'])), float(F(u['myR']['m2']))]
    f, _ = obj(p, s1, s2); step = [0.01, 0.01, 0.01, 0.01, 0.002, 0.002]
    for it in range(400):
        i = random.randrange(6); q = list(p); q[i] += random.choice((-1, 1)) * step[i] * random.random()
        fq, _ = obj(q, s1, s2)
        if fq < f: p, f = q, fq
        if it % 100 == 99: step = [t * 0.5 for t in step]
    print('start', u['myR']['total_float'], '-> local min total excess', f, 'params', [round(t, 6) for t in p], flush=True)
    if best_overall is None or f < best_overall[0]: best_overall = (f, p, s1, s2)
f, p, s1, s2 = best_overall
val, data = obj(p, s1, s2)
print('best', val, 'F = f1+f2 =', float(J.f_of_w(J.w_of(F(p[4]).limit_denominator(10**7))) + J.f_of_w(J.w_of(F(p[5]).limit_denominator(10**7)))), 'D =', float(J.S + J.D))
if data and not myR.violated(data[2]): print('EXACT R WITNESS FOUND (to be certified)')
