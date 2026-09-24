"""flt_home_refine.py -- FLOAT DISCOVERY ONLY: pattern-search refinement of the ranked HOME T-only ATC model
(flt_home_atc_rank.py energy) from given starts, including the committed witness W-H."""
import json, math, sys, random
sys.argv = [sys.argv[0], '0', '9'] + sys.argv[1:]
exec(open('flt_home_atc_rank.py').read().split('random.seed(int(sys.argv[1]))')[0])
def pattern(z, iters=20000, step=0.02):
    z = [list(q) for q in z]; e = E(z)
    while step > 1e-6 and iters > 0:
        improved = False
        for i in range(4):
            for j in range(3):
                for sgn in (1, -1):
                    iters -= 1
                    z2 = [list(q) for q in z]; z2[i][j] += sgn*step
                    e2 = E(z2)
                    if e2 < e:
                        z, e = z2, e2; improved = True
        if not improved: step *= 0.5
        if e == 0: break
    return z, e
w = json.load(open('../../../20260923-01/c13-residual/witness_H_levelA.json'))
starts = {}
starts['W-H'] = [[float(eval(q['x'])), float(eval(q['y'])), q['sign']*2*math.atan(float(eval(q['tau'])))] for q in w['squares']]
starts['seed1best'] = [[2.3548, 3.3632, math.radians(43.10)], [0.9887, 0.9805, math.radians(42.87)], [1.6330, 1.6693, math.radians(42.87)], [3.1058, 2.6474, math.radians(39.21)]]
for name, z in starts.items():
    # rank order: slot 0 must be the largest tilt (>=28), slot1 >= 5.8, slot2 >= 2.95
    tl = lambda th: min(abs(th) % (math.pi/2), math.pi/2 - abs(th) % (math.pi/2))
    z.sort(key=lambda q: -tl(q[2]))
    e0 = E(z)
    zz, e = pattern(z)
    Q = [sq(q) for q in zz]
    print('%-10s start energy %.3e -> refined %.3e (sep %.2e atc %.2e tilt %.2e)' % (name, e0, e, sep(Q), atc(Q), tilt_pen(zz)))
    for q in zz: print('     (%.4f, %.4f) tilt %.2f' % (q[0], q[1], math.degrees(tl(q[2]))))
