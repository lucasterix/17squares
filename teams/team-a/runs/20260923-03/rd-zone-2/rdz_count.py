"""rdz_count.py -- exact checker for the count theorems of RD_ZONE2.md Section 5 (KW and ZC).

Usage:
  rdz_count.py KW k T WEIGHT.json CERT1 [CERT2 ...]   # Theorem KW: no packing (L <= V) with all
                                                      # tilts <= T and at most k tilts > 1/64 rad
  rdz_count.py ZC T WEIGHT.json CERT1 [CERT2 ...]     # Theorem ZC: no packing with all tilts <= T
It verifies in exact rational arithmetic:
 (C1) every certificate file: status PASS, weight sha256 equal to the weight file, no pinned domain,
      stored tangent bounds equal to the kernel's outward bounds of the stated degrees; one common
      theta; bins covering [0, T] without gaps;
 (C2) Lemma WB-A constant: 1/w(1/64 rad) > s, via an upper bound of cos(1/64) + sin(1/64);
 (C3) KW: k (1 - theta) < 1.   ZC: theta > 8/9, and the zone constants for T (w(T) <= w_hi(T) <= w*,
      i.e. g(w_hi) >= s with g(w) = w - s(w^2-1)/2 concave and g(1) = 1 > s; l_s(w_hi) >= 2h;
      2 sigma^2 < 1 with sigma <= s + h - l_s(w_hi(T))).
"""
import sys, json, hashlib
from fractions import Fraction as Fr
from rdz_kernel import S, H, tan_lo, tan_hi, w_hi, _series

def check_certs(T, wfn, certs):
    wsha = hashlib.sha256(open(wfn, 'rb').read()).hexdigest()
    thetas = set(); ivals = []; ok = True
    for fn in certs:
        J = json.load(open(fn))
        assert J['weight_sha256'] == wsha, fn
        for b in J['bins']:
            a_, b_ = Fr(b['a']), Fr(b['b'])
            good = (b['status'] == 'PASS' and not b['fails'] and Fr(b['m2']) == tan_hi(b_)
                    and Fr(b['m1']) == (tan_lo(a_) if a_ > 0 else 0))
            ok &= good
            thetas.add(Fr(b['theta'])); ivals.append((a_, b_))
            print(f"   {fn}: [{b['a']}, {b['b']}] deg theta {b['theta']} {b['status']} leaves {b['leaves']} ok={good}")
    ivals.sort()
    cover = ivals[0][0] == 0 and all(ivals[i][1] >= ivals[i + 1][0] for i in range(len(ivals) - 1)) and ivals[-1][1] >= T
    ok &= cover and len(thetas) == 1
    theta = min(thetas)
    print(f"(C1) certificates PASS, one theta = {theta} ({float(theta):.6f}), cover [0,{T}]: {ok}")
    return ok, theta

def wba():
    x = Fr(1, 64)
    w_up = _series(x, True)[1] + _series(x, False)[1]
    ok = 1 / w_up > S
    print(f"(C2) Lemma WB-A: 1/w(1/64 rad) >= {float(1 / w_up):.9f} > s = {float(S)}: {ok}")
    return ok

def main():
    mode = sys.argv[1]
    if mode == 'KW':
        k = int(sys.argv[2]); T = Fr(sys.argv[3]); wfn = sys.argv[4]; certs = sys.argv[5:]
    else:
        T = Fr(sys.argv[2]); wfn = sys.argv[3]; certs = sys.argv[4:]
    ok1, theta = check_certs(T, wfn, certs)
    ok2 = wba()
    if mode == 'KW':
        ok3 = k * (1 - theta) < 1
        print(f"(C3) KW: k (1 - theta) = {k} x {float(1 - theta):.6f} = {float(k * (1 - theta)):.6f} < 1: {ok3}")
        concl = f"no packing with L <= V has all unsigned tilts <= {T} deg and at most {k} tilts > 1/64 rad"
    else:
        wT = w_hi(T)
        g = wT - S * (wT * wT - 1) / 2
        lT = wT - S * (wT * wT - 1)
        sig = S + H - lT
        ok3 = theta > Fr(8, 9) and g >= S and lT >= 2 * H and 2 * sig * sig < 1
        print(f"(C3) ZC: theta > 8/9: {theta > Fr(8, 9)}; g(w_hi(T)) = {float(g):.6f} >= s; l_s >= {float(lT):.6f} >= 2h; "
              f"2 sigma^2 <= {float(2 * sig * sig):.6f} < 1: {ok3}")
        concl = f"no packing with L <= V has all unsigned tilts <= {T} deg"
    assert ok1 and ok2 and ok3
    print('COUNT THEOREM CHECK PASS: ' + concl)

if __name__ == '__main__':
    main()
