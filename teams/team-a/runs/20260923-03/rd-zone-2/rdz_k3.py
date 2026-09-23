"""rdz_k3.py -- exact checks for Theorem K3 (corner phases; RD_ZONE2.md Section 6).

Theorem K3.  Let 0 < T <= 30 deg with d cos T + s sin T < 1.  No admissible packing with L <= V has all
unsigned tilts <= T and at most three tilts > 1/64 rad.
This script verifies, in exact rational arithmetic, the numerical hypotheses at T = 1746/100 deg:
 (K1) d cos T + s sin T < 1, using rational upper bounds of cos T and sin T at an upper bound of T in
      radians (cos is bounded above at the lower radian bound; both are monotone on [0, pi/2]);
 (K2) 2 s sin T < 1 (T <= 30 deg suffices; Lemma H needs 2 s sin t < 1);
 (K3) 1/w(1/64 rad) > s (Lemma WB-A), and the count 4*(17-k) + 3k > 64 for k <= 3;
and it prints the failure of (K1) at T = 1747/100 deg (the threshold lies in (17.46, 17.47)).
A randomised EXACT test of Lemma H (information only, not part of the proof) is included: for random
rational rotations with tilt <= 17.46 deg and random rational points y, n_t(y) = 0 implies
y in H_t + sZ^2.
"""
import random
from fractions import Fraction as Fr
from rdz_kernel import S, D, H, rad_bracket, _series, _down, _up, rot_from_u, n_count

def cos_sin_hi(deg):
    lo, hi = rad_bracket(Fr(deg))
    lo = _down(lo, 10 ** 30); hi = _up(hi, 10 ** 30)
    return _series(lo, True)[1], _series(hi, False)[1]      # cos decreasing, sin increasing

def cos_sin_lo(deg):
    lo, hi = rad_bracket(Fr(deg))
    lo = _down(lo, 10 ** 30); hi = _up(hi, 10 ** 30)
    return _series(hi, True)[0], _series(lo, False)[0]

def main():
    T = Fr(1746, 100)
    ch, sh = cos_sin_hi(T)
    k1 = D * ch + S * sh < 1
    print(f"(K1) T = {T} deg: d cos T + s sin T <= {float(D * ch + S * sh):.9f} < 1: {k1}")
    cl, sl = cos_sin_lo(Fr(1747, 100))
    print(f"     at 17.47 deg: d cos + s sin >= {float(D * cl + S * sl):.9f} (> 1: {D * cl + S * sl > 1})")
    k2 = 2 * S * sh < 1 and T <= 30
    print(f"(K2) 2 s sin T <= {float(2 * S * sh):.6f} < 1 and T <= 30: {k2}")
    x = Fr(1, 64)
    wup = _series(x, True)[1] + _series(x, False)[1]
    k3 = 1 / wup > S and all(4 * (17 - k) + 3 * k > 64 for k in range(0, 4))
    print(f"(K3) 1/w(1/64 rad) >= {float(1 / wup):.9f} > s; 4(17-k)+3k > 64 for k <= 3: {k3}")
    # information-only exact test of Lemma H
    rnd = random.Random(11); bad = 0; zeros = 0
    for _ in range(3000):
        u = Fr(rnd.randint(1, 1535), 10000)           # tan(t/2) <= 0.1535 -> t <= 17.46 deg
        c, sn = rot_from_u(u)
        if rnd.random() < 0.5: sn = -sn
        eps = S * (c + abs(sn)) - 1
        y = (Fr(rnd.randint(-2000, 2000), 20000) * eps * 20, Fr(rnd.randint(-2000, 2000), 20000) * eps * 20)
        y = (max(-Fr(1, 2), min(Fr(1, 2), y[0])), max(-Fr(1, 2), min(Fr(1, 2), y[1])))
        if n_count(y, c, sn) == 0:
            zeros += 1
            # nearest lattice translate: y itself is within 1/2 of 0; test membership in H_t
            a = y[0] * c + y[1] * sn; b = -y[0] * sn + y[1] * c
            if not (abs(a) <= eps / 2 and abs(b) <= eps / 2):
                bad += 1
    print(f"     Lemma H exact random test: {zeros} zero points, {bad} outside H_t (information only)")
    ok = k1 and k2 and k3 and bad == 0
    print('K3 CHECK PASS: no packing with L <= V has all unsigned tilts <= 17.46 deg and at most 3 tilts > 1/64 rad'
          if ok else 'K3 CHECK FAIL')

if __name__ == '__main__':
    main()
