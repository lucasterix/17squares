"""rdz4_profile.py -- exact checker for the PROFILE forms of the zone count (run 04, worker rd-zone-2).

Theorem ZB (zone budget; RD_ZONE2.md Section 12, run 04):
  Let W be a band weight (period s = 3937/4000) with certified bins [a_b, b_b] -> theta_b
  (m_W(t) >= theta_b for all unsigned t in [a_b, b_b]; certificates of rdz_cert.py).  Put
  Lam(y) = min{theta_b : a_b < y} (y > 0; bins must cover [0, y] without gaps),
  so m_W(t) >= Lam(y) for every t <= y, and Lam is non-increasing.  Sort the unsigned tilts
  tau_1 >= ... >= tau_17 of a packing with L <= V; k = #{j : tau_j > 1/64 rad};
  j = #{m : tau_m > T_z} (T_z satisfies the zone hypotheses checked below).  If the bins cover
  [0, tau_1], then
        sum_{m = 1 .. min(k, 9 + j)} (1 - Lam(tau_m))^+  >=  1 .
  (j = 0: nine zone squares; 9 + j >= k: the plain tilted budget, Theorem KB.)
An ORTHANT with generator (y_1 >= ... >= y_n; tail) is the set of sorted profiles with
tau_m <= y_m (m <= n) and tau_m <= tail (m > n); tail may be the symbolic value '1/64rad'
(tau_m <= 1/64 rad exactly), which contributes deficit 0 by Lemma WB-A.  Put y_m := tail for m > n, and
j* = #{m <= 17 : y_m > T_z}  (so j <= j* for every profile of the orthant).  It is EXCLUDED if the
bins cover [0, y_1] and
        sum_{m = 1 .. 9 + j*} bound(y_m)  <  1 ,    bound(y) = 0 if y <= 1/64 rad (Lemma WB-A),
                                                    bound(y) = (1 - Lam(y))^+ otherwise.
(Every profile of the orthant has deficit sum <= this: bound is non-decreasing in y, tau_m <= y_m,
min(k, 9 + j) <= 9 + j*, and the terms are >= 0.)  All arithmetic is exact (Fraction).

Usage:  rdz4_profile.py SPEC.json      (SPEC lists weights, their certificate files, T_z and the
                                        orthants to check; prints one line per orthant and PASS)
"""
import sys, json, hashlib
from fractions import Fraction as Fr
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rdz_kernel import S, H, tan_lo, tan_hi, w_hi, _series, PI_LO, PI_HI

ONE64_DEG_LO = Fr(180, 64) / PI_HI          # 1/64 rad in degrees, lower bound
ONE64_DEG_HI = Fr(180, 64) / PI_LO          # upper bound

def load_curve(wfn, certs, drop=()):
    """certified bins of one weight; bins listed in `drop` are NOT used: entries [a, b] (any file) or
    [file, a, b] (that certificate file only).  Using fewer certified bins is always sound; coverage
    from 0 is re-checked on the remaining bins."""
    wsha = hashlib.sha256(open(wfn, 'rb').read()).hexdigest()
    dropall = set((Fr(e[0]), Fr(e[1])) for e in drop if len(e) == 2)
    dropf = set((e[0], Fr(e[1]), Fr(e[2])) for e in drop if len(e) == 3)
    bins = []
    for fn in certs:
        J = json.load(open(fn))
        assert J['weight_sha256'] == wsha, (fn, 'weight hash')
        for b in J['bins']:
            a_, b_ = Fr(b['a']), Fr(b['b'])
            if (a_, b_) in dropall or (fn, a_, b_) in dropf: continue   # not used: status irrelevant
            ok = (b['status'] == 'PASS' and not b['fails'] and Fr(b['m2']) == tan_hi(b_)
                  and Fr(b['m1']) == (tan_lo(a_) if a_ > 0 else 0) and a_ < b_)
            assert ok, (fn, b['a'], b['b'])
            bins.append((a_, b_, Fr(b['theta'])))
    bins.sort()
    assert bins[0][0] == 0
    top = bins[0][1]
    for (a_, b_, _) in bins[1:]:            # contiguous coverage from 0
        if a_ > top: break
        top = max(top, b_)
    return bins, top, wsha

def Lam(bins, top, y):
    y = Fr(y)
    assert 0 <= y <= top, ('tilt outside certified range', y, top)
    if y == 0:
        return min(th for (a_, b_, th) in bins if a_ == 0)
    # y > 0: every t < y lies in a bin with a_b <= t < y; t = y lies in a bin with a_b < y <= b_b
    # (a finite union of closed bins covering [0, top] cannot cover a left neighbourhood of y
    # using only bins that end before y), so m_W(t) >= min{theta_b : a_b < y} for all t <= y.
    return min(th for (a_, b_, th) in bins if a_ < y)

def zone_ok(Tz):
    wT = w_hi(Tz)
    g = wT - S * (wT * wT - 1) / 2
    lT = wT - S * (wT * wT - 1)
    sig = S + H - lT
    return g >= S and lT >= 2 * H and 2 * sig * sig < 1

def wba_ok():
    x = Fr(1, 64)
    return 1 / (_series(x, True)[1] + _series(x, False)[1]) > S

RAD64 = '1/64rad'     # symbolic tail: tau <= 1/64 rad exactly (Lemma WB-A applies, deficit 0)

def parse_tilt(v):
    return RAD64 if v == RAD64 else Fr(v)

def deficit(bins, top, y):
    if y == RAD64 or y <= ONE64_DEG_LO:    # Lemma WB-A: I_W >= 1, deficit <= 0
        return Fr(0)
    return max(Fr(0), 1 - Lam(bins, top, y))

def main():
    spec = json.load(open(sys.argv[1]))
    Tz = Fr(spec['T_z'])
    zok = zone_ok(Tz); wok = wba_ok()
    print(f"zone hypotheses at T_z = {Tz} deg (g >= s, l_s >= 2h, 2 sigma^2 < 1): {zok};  Lemma WB-A: {wok}")
    assert zok and wok
    curves = {}
    for w in spec['weights']:
        bins, top, wsha = load_curve(w['file'], w['certs'], w.get('drop_bins', ()))
        curves[w['name']] = (bins, top)
        print(f"weight {w['name']} ({w['file']}, sha256 {wsha[:16]}...): {len(bins)} bins, certified on [0, {top}] deg")
    allok = True
    for o in spec['orthants']:
        gen = [Fr(v) for v in o['gen']]; tail = parse_tilt(o['tail']); nm = o['weight']
        bins, top = curves[nm]
        assert all(gen[i] >= gen[i + 1] for i in range(len(gen) - 1))
        assert (gen[-1] >= ONE64_DEG_HI) if tail == RAD64 else (gen[-1] >= tail)
        ys = (gen + [tail] * 17)[:17]
        jstar = sum(1 for y in ys if y != RAD64 and y > Tz)
        ok = gen[0] <= top
        tot = sum(deficit(bins, top, y) for y in ys[:min(17, 9 + jstar)]) if ok else None
        ok = ok and tot < 1
        allok &= ok
        print(f"  [{nm}] j*={jstar} gen {[str(v) for v in gen]} tail {tail}: deficit sum {float(tot) if tot is not None else None:.6f} < 1: {ok}")
    assert allok
    print('PROFILE CHECK PASS: every listed orthant is excluded at every L <= V')

if __name__ == '__main__':
    main()
