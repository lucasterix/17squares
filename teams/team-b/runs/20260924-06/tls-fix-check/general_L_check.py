"""tls-fix-check items 4/5 (non-author, own code): exact checks of the L-dependent numbers
added in TLS_v2.tex and of the Lemma W hypothesis chain at the three values of L.

(1) T = 2A + 3l - L equals 5w - 4w^2 - delta identically (checked exactly at 200 rationals),
    and w_T(L) = (5 + sqrt(25 - 16 delta))/8 brackets to 1e-6 (exact integer comparisons).
(2) Lemma W chain at L in {461300/99853, U_- = 4675530093/10^9, V = 11689/2500},
    w0 in {2031/2000, 2539/2500}: 0 < T < l, delta > 1/2, sqrt2 - delta > g, g >= delta,
    delta < sqrt2/2, sqrt2/2 < 2 sqrt2 - 2, sqrt2 - delta/2 > 1, m = A - T < 1.
(3) Heuristic-section numbers (float display, 3 decimals): 1/sqrt2 - (1 + delta - sqrt2),
    3/sqrt2 - delta, sqrt2 - delta/2, (2 sqrt2 - 1 - delta)/4.
(4) Tilt t_design with cos t + sin t = 2539/2500 (float display) versus 1/64.
(5) Maximal tilts of the four L = 4.9 exact evaders from t = tan(theta/2) (own reduction, float).
Replay: python teams/team-b/runs/20260924-06/tls-fix-check/general_L_check.py
Expected last line: GENERAL L CHECK PASS
"""
import json, math, os, random
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
TLS = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260924-05', 'tls')

LS = {'EXT461': F(461300, 99853), 'U_-': F(4675530093, 10 ** 9), 'V': F(11689, 2500)}
W0S = (F(2031, 2000), F(2539, 2500))


def Aw(w):
    return w - (w * w - 1) / 2


def lw(w):
    return 1 + w - w * w


def gt_sqrt2(x):   # x > sqrt2 exactly
    return x > 0 and x * x > 2


def lt_sqrt2(x):   # x < sqrt2 exactly
    return x <= 0 or x * x < 2


def wT_bracket(delta, q=10 ** 6):
    D = 25 - 16 * delta
    a = F(math.floor((5 + math.sqrt(float(D))) / 8 * q), q)
    # w_T > a iff 8a - 5 < sqrt(D); w_T < a + 1/q iff 8(a+1/q) - 5 > sqrt(D)
    ok = lambda x: (8 * x - 5) < 0 or (8 * x - 5) ** 2 < D
    while not ok(a):
        a -= F(1, q)
    while ok(a + F(1, q)):
        a += F(1, q)
    return a, a + F(1, q)


def main():
    rnd = random.Random(20260924)
    for _ in range(200):
        w = F(rnd.randint(10000, 14142), 10000)
        L = F(rnd.randint(45000, 49999), 10000)
        T = 2 * Aw(w) + 3 * lw(w) - L
        if T != 5 * w - 4 * w * w - (L - 4):
            raise RuntimeError('T identity fails')
    out = {}
    for name, L in LS.items():
        d = L - 4
        lo, hi = wT_bracket(d)
        rec = {'w_T': [float(lo), float(hi)]}
        for w0 in W0S:
            A, l = Aw(w0), lw(w0)
            T = 2 * A + 3 * l - L
            g, m = l - T, A - T
            chk = {
                '0<T<l': 0 < T < l,
                'delta>1/2': d > F(1, 2),
                'sqrt2-delta>g': lt_sqrt2(g + d),   # g + delta < sqrt2
                'A<=1,l<=1': A <= 1 and l <= 1,
                'g>=delta': g >= d,
                'delta<sqrt2/2': lt_sqrt2(2 * d),
                'sqrt2/2<2sqrt2-2': 3 * 3 * 2 > 16,
                'sqrt2-delta/2>1': lt_sqrt2(1 + d / 2),
                'm<1': m < 1,
            }
            if not all(chk.values()):
                raise RuntimeError('Lemma W chain fails at %s %s: %s' % (name, w0, chk))
            rec['w0=%s' % w0] = {'T': float(T), 'g': float(g), 'm': float(m), 'chain': 'ok'}
        dd = float(d)
        r2 = math.sqrt(2)
        rec['heur'] = [round(1 / r2 - (1 + dd - r2), 3), round(3 / r2 - dd, 3),
                       round(r2 - dd / 2, 3), round((2 * r2 - 1 - dd) / 4, 3)]
        out[name] = rec
        print('%-7s w_T in (%.6f, %.6f)  Lemma W chain ok  heuristic numbers %s' % (
            name, float(lo), float(hi), rec['heur']))
    # (4) t_design: cos t + sin t = sqrt2 sin(t + pi/4)
    td = math.asin(2539 / 2500 / math.sqrt(2)) - math.pi / 4
    print('t_design ~ %.6f rad (float); 1/64 = %.6f' % (td, 1 / 64))
    out['t_design_float'] = td
    # (5) evader tilts
    tl = []
    for k in range(4):
        D = json.load(open(os.path.join(TLS, 'scan', 'positive_control', 'pc4_L4.9_exact_%d.json' % k),
                           encoding='utf-8'))
        mx = 0.0
        for o in D['obstacles']:
            th = math.degrees(2 * math.atan(float(F(o['t'])))) % 90.0
            mx = max(mx, min(th, 90.0 - th))
        tl.append(round(mx, 2))
    print('evader max tilts (deg, float):', tl)
    out['evader_max_tilts'] = tl
    with open(os.path.join(HERE, 'general_L_check_result.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1, sort_keys=True)
        f.write('\n')
    print('GENERAL L CHECK PASS')


if __name__ == '__main__':
    main()
