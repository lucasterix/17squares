"""Exact consequences of Theorem BGA + the certified curve (bga_curve.json from bga_cert.py).

M(t): certified lower bound of min_z area(T(t,z) cap G) on each elementary tilt interval
(max of the thresholds of the certified bins covering it; 0 beyond the last bin).
BGA (PROVED): if N squares have tilt <= 1/64 rad (L <= V), the others satisfy
  sum area(T_i cap G) <= (16-N) h^2,  hence  sum M(t_i) <= (16-N) h^2.
Outputs (all exact Fractions; degrees are the bin endpoints, i.e. exact rationals):
 (1) C14 (N=14, three tilted): t_max <= 221/20 deg is impossible;
 (2) t_mid <= 5 deg forces t_max > T2 (first elementary interval with M <= 2 eta);
 (3) the full C14 table: for t_min, t_mid in elementary intervals, the smallest t_max allowed;
 (4) general counts: exactly n tilts > 1/64 (n=2..17) and all tilts <= tau_n is impossible.
usage: python3 bga_consequences.py   -> prints summary, writes bga_consequences.json"""
import json
from fractions import Fraction as Fr
H2 = Fr(4913, 20000) ** 2

def load():
    cur = json.load(open('bga_curve.json'))['bins']
    order = [l.split('#')[0].split() for l in open('bga_bins.txt') if l.split('#')[0].strip()]
    assert len(cur) == len(order)
    for r, o in zip(cur, order):
        assert (r['a_deg'], r['b_deg'], r['theta']) == tuple(o) and r['status'] == 'PASS' and r['n_unresolved'] == 0
    return [(Fr(r['a_deg']), Fr(r['b_deg']), Fr(r['theta'])) for r in cur]

def elementary(bins):
    pts = sorted({a for a, b, t in bins} | {b for a, b, t in bins})
    ivs = []
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        m = max([t for (x, y, t) in bins if x <= a and b <= y] or [Fr(0)])
        ivs.append((a, b, m))
    ivs.append((pts[-1], Fr(45), Fr(0)))
    return ivs

def main():
    bins = load()
    E = elementary(bins)
    assert E[0][0] == 0
    res = {}
    # (1)
    lim = Fr(221, 20)
    mmin = min(m for a, b, m in E if b <= lim)
    assert all(a < lim for a, b, m in E if b <= lim)
    ok1 = 3 * mmin > 2 * H2
    res['C14_tmax_le_deg'] = str(lim); res['C14_tmax_min_area'] = str(mmin); res['ok1'] = ok1
    print('(1) C14: all three tilts <= 221/20 deg: 3*M_min =', float(3 * mmin), '> 2h^2 =', float(2 * H2), ok1)
    # (2) t_min,t_mid <= 5: M >= theta0 each
    th0 = min(m for a, b, m in E if b <= 5)
    need = 2 * H2 - 2 * th0          # t_max must have M(t_max) <= need
    T2 = None
    for a, b, m in E:
        if m <= need:
            T2 = a; break
    # all intervals before T2 (with b <= T2) have m > need -> excluded
    assert all(m > need for a, b, m in E if b <= T2)
    res['tmid_le_5_forces_tmax_ge'] = str(T2); res['theta_0_5'] = str(th0)
    print('(2) t_mid <= 5 deg  =>  t_max >=', float(T2), 'deg  (M on [0,5] >=', float(th0), ')')
    # (3) table: for each (i1<=i2) smallest i3>=i2 with M1+M2+M3 <= 2h^2
    tab = []
    for i1 in range(len(E)):
        for i2 in range(i1, len(E)):
            s12 = E[i1][2] + E[i2][2]
            if s12 > 2 * H2:
                tab.append((str(E[i1][0]), str(E[i2][0]), 'excluded for every t_max'))
                continue
            i3 = i2
            while i3 < len(E) and s12 + E[i3][2] > 2 * H2:
                i3 += 1
            tab.append((str(E[i1][0]), str(E[i2][0]), str(E[i3][0]) if i3 < len(E) else 'none'))
    res['table_(tmin_bin_lo, tmid_bin_lo, tmax_min_allowed_lo)'] = tab
    # (4) general counts
    gen = []
    for n in range(2, 18):
        N = 17 - n
        cap = (16 - N) * H2
        tau = None
        for a, b, m in E:
            if n * m <= cap:   # first interval where n*M no longer exceeds the cap
                tau = a; break
        assert all(n * m > cap for a, b, m in E if b <= tau)
        gen.append((n, str(tau), float(tau)))
    res['general_all_tilts_le_tau_impossible_with_exactly_n_tilted'] = gen
    print('(4) exactly n tilts > 1/64, all tilts <= tau_n impossible:', [(n, round(f, 2)) for n, _, f in gen])
    res['elementary'] = [(str(a), str(b), str(m)) for a, b, m in E]
    json.dump(res, open('bga_consequences.json', 'w'), indent=0)
    print('BGA_CONSEQUENCES', 'PASS' if ok1 else 'FAIL')

if __name__ == '__main__':
    main()
