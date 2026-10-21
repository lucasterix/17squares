"""FF1 (Theorem F1 / manuscript Theorem thm:threetilted) -- own exact replay.

ff1-manuscript-audit, Team A run 20260923-01.  Imports only kernel_ta.py (own).
Conditions are re-derived from the proof (see REPORT.md, Task 1), not copied from
certificate_F1_three_tilted.py.  All decisions are Fraction comparisons; floats are
printed for the eye only.

For (delta, b) with 0 <= delta < b <= 45 deg and L <= L0 = 11689/2500:
  sigma  = 1 / w_hi(delta)        (rational, sigma <= 1/w(delta))
  bmin   = 1 / w_hi(b)            (rational, bmin  <= 1/w(b))
  H0 : sigma >= bmin              (the repaired hypothesis; checked, here strict)
  C1 : 2 + sigma + 2 bmin > L0
  C2 : 5 sigma > L0  and  rho := L0 - 4 sigma > 1/2
  Z  : zlo := w_lo(b)/2 - rho * sc_hi(b)  (<= exact z(b)),  zlo > 0
  C3 : lo < hi with lo = max(L0-1-3sigma, max_k pmax_{k+1} - zlo - k sigma),
                    hi = min(sigma,       min_k pmin_{k+1} + zlo - k sigma),  k = 1,2,3,
       pmin_{2,3,4} = 1 + (1,3,5) bmin/2,  pmax_{2,3,4} = L0 - 1 - (5,3,1) bmin/2.
Replacing z by zlo <= z shrinks the window, so lo < hi implies the exact (C3).
"""
from fractions import Fraction as F
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kernel_ta import w_enc, sc_enc  # own kernel

L0 = F(11689, 2500)


def conditions(delta, du, b, bu='deg'):
    wd_lo, wd_hi = w_enc(delta, du)
    wb_lo, wb_hi = w_enc(b, bu)
    sc_lo, sc_hi = sc_enc(b, bu)
    sigma = 1 / wd_hi
    bmin = 1 / wb_hi
    rho = L0 - 4 * sigma
    zlo = wb_lo / 2 - rho * sc_hi
    pmin = {2: 1 + bmin / 2, 3: 1 + 3 * bmin / 2, 4: 1 + 5 * bmin / 2}
    pmax = {2: L0 - 1 - 5 * bmin / 2, 3: L0 - 1 - 3 * bmin / 2, 4: L0 - 1 - bmin / 2}
    lo_terms = {'cover': L0 - 1 - 3 * sigma}
    hi_terms = {'cover': sigma}
    for k in (1, 2, 3):
        lo_terms['zone%d' % k] = pmax[k + 1] - zlo - k * sigma
        hi_terms['zone%d' % k] = pmin[k + 1] + zlo - k * sigma
    lo = max(lo_terms.values())
    hi = min(hi_terms.values())
    res = {
        'H0 sigma>=bmin': sigma >= bmin,
        'C1': 2 + sigma + 2 * bmin > L0,
        'C2a 5sigma>L0': 5 * sigma > L0,
        'C2b rho>1/2': rho > F(1, 2),
        'Z zlo>0': zlo > 0,
        'C3 window': lo < hi,
    }
    info = dict(sigma=sigma, bmin=bmin, rho=rho, zlo=zlo, lo=lo, hi=hi,
                lo_bind=max(lo_terms, key=lambda k: lo_terms[k]),
                hi_bind=min(hi_terms, key=lambda k: hi_terms[k]))
    return all(res.values()), res, info


def show(tag, delta, du, b, bu, expect):
    ok, res, info = conditions(delta, du, b, bu)
    failed = [k for k, v in res.items() if not v]
    print('%-46s ok=%-5s expect=%-5s %s  sigma-bmin=%.4f window=%.3e [%s | %s] failed=%s' % (
        tag, ok, expect, 'MATCH' if ok == expect else 'MISMATCH',
        float(info['sigma'] - info['bmin']), float(info['hi'] - info['lo']),
        info['lo_bind'], info['hi_bind'], failed))
    return ok == expect


def bisect(delta, du, lo_deg, hi_deg, iters=34):
    lo, hi = F(lo_deg), F(hi_deg)
    assert conditions(delta, du, lo)[0] and not conditions(delta, du, hi)[0]
    for _ in range(iters):
        mid = (lo + hi) / 2
        if conditions(delta, du, mid)[0]:
            lo = mid
        else:
            hi = mid
    return lo, hi


def e1_control():
    """E1 (actual packing at U < V) must not satisfy FF1's hypotheses."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), *(['..'] * 5),
                        'archive', 'legacy_workspace', 'candidate_data.json')
    d = json.load(open(os.path.normpath(path)))
    L = F(d['L'])
    ws = [abs(F(q['cos'])) + abs(F(q['sin'])) for q in d['squares']]
    w64_hi = w_enc(F(1, 64), 'rad')[1]
    thr = {'1/64rad': w64_hi, '1/2deg': w_enc(F(1, 2), 'deg')[1], '0': F(1)}
    counts = {k: sum(1 for w in ws if w > v * (1 + F(1, 10 ** 30))) for k, v in thr.items()}
    wmax = max(ws)
    w8289 = w_enc(F(8289, 1000), 'deg')[1]
    return L, len(ws), counts, wmax, w8289


def main():
    good = 0
    cases = [
        ('delta=0, b=8deg', F(0), 'deg', F(8), 'deg', True),
        ('delta=1/2deg, b=8deg', F(1, 2), 'deg', F(8), 'deg', True),
        ('delta=1/64rad, b=8deg', F(1, 64), 'rad', F(8), 'deg', True),
        ('delta=1/2deg, b=8.1deg', F(1, 2), 'deg', F(81, 10), 'deg', True),
        ('delta=1/64rad, b=7.46deg', F(1, 64), 'rad', F(373, 50), 'deg', True),
        ('STATUS: delta=1/64rad, b=8.03deg', F(1, 64), 'rad', F(803, 100), 'deg', True),
        ('MS: delta=1/64rad, b=8.031deg', F(1, 64), 'rad', F(8031, 1000), 'deg', True),
        ('MS: delta=1/2deg, b=8.141deg', F(1, 2), 'deg', F(8141, 1000), 'deg', True),
        ('MS: delta=0, b=8.289deg', F(0), 'deg', F(8289, 1000), 'deg', True),
        ('round-up 8.29 (delta=0) must FAIL', F(0), 'deg', F(829, 100), 'deg', False),
        ('round-up 8.032 (1/64rad) must FAIL', F(1, 64), 'rad', F(8032, 1000), 'deg', False),
        ('round-up 8.142 (1/2deg) must FAIL', F(1, 2), 'deg', F(8142, 1000), 'deg', False),
        ('CONTROL delta=1/2deg b=8.4 must FAIL', F(1, 2), 'deg', F(84, 10), 'deg', False),
        ('CONTROL delta=1/64rad b=8.2 must FAIL', F(1, 64), 'rad', F(82, 10), 'deg', False),
        ('CONTROL delta=3deg b=8 must FAIL', F(3), 'deg', F(8), 'deg', False),
    ]
    for c in cases:
        good += show(*c)
    print('cases matching expectation: %d/%d' % (good, len(cases)))

    # monotonicity-in-b sanity (sample only; the proof of monotonicity is analytic, REPORT.md)
    samp = [F(746, 100) + F(k, 100) for k in range(0, 58)]
    mono = all(conditions(F(1, 64), 'rad', b)[0] for b in samp)
    print('sample b = 7.46..8.03 deg step 0.01 (delta=1/64rad): all certified = %s (%d samples, SAMPLE ONLY)'
          % (mono, len(samp)))

    print('threshold bisection (discovery; the lower end is individually certified):')
    thr = {}
    for d_, du, name in ((F(0), 'deg', 'delta=0'), (F(1, 2), 'deg', 'delta=1/2deg'),
                         (F(1, 64), 'rad', 'delta=1/64rad')):
        lo, hi = bisect(d_, du, 7, 9)
        thr[name] = (lo, hi)
        print('   %s: certified at b = %.7f deg, fails at %.7f deg' % (name, float(lo), float(hi)))

    # old-audit side remark: "for b >= 4 deg, 5 sigma > L0 forces sigma > 0.935 > 1/w(b)"
    w4 = w_enc(4, 'deg')
    print('old-audit remark check: 1/w(4deg) >= %.6f vs L0/5 = %.6f -> remark %s at b=4deg'
          % (float(1 / w4[1]), float(L0 / 5), 'HOLDS' if 1 / w4[0] < L0 / 5 else 'FAILS'))

    L, n, counts, wmax, w8289 = e1_control()
    e1_ok = (L < L0 and n == 17 and counts['1/64rad'] > 3 and wmax > w8289)
    print('E1 control: L < V: %s; squares %d; #tilt>1/64rad = %d, #tilt>1/2deg = %d, #tilt>0 = %d; '
          'w_max = %.6f > w(8.289deg): %s -> FF1 hypotheses FAIL for E1 (not excluded): %s'
          % (L < L0, n, counts['1/64rad'], counts['1/2deg'], counts['0'], float(wmax), wmax > w8289, e1_ok))
    allok = good == len(cases) and mono and e1_ok
    print('ALL CHECKS: %s' % ('PASS' if allok else 'FAIL'))
    return allok


if __name__ == '__main__':
    sys.exit(0 if main() else 1)
