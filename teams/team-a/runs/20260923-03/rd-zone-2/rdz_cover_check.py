"""rdz_cover_check.py -- exact checker for pinwheel-covering witnesses (RD_ZONE2.md, Sections 3, 6).

A witness is a JSON file with
   "T_deg": rational string (the tilt bound T),
   "pinwheels": list of {"cell": [k,l] (k,l in {1,2,3}) or null, "u": rat, "v": rat, "tau": rat}
where the square has centre g_kl + (u,v), g_kl = (kS + D/2, lS + D/2), and rotation
(cos, sin) = ((1-tau^2)/(1+tau^2), 2tau/(1+tau^2)) (signed tilt 2 atan tau).
The checker verifies EXACTLY:
 (W1) every |tilt| <= T:  |2 tau/(1 - tau^2)| <= tan_lo(T) and |tau| < 1;
 (W2) every offset lies in the OPEN zone cell of Z(T):  |u|, |v| < sigma_lo/2 with
      sigma_lo = S + H - l_s(w_lo(T)) <= sigma_T  (l_s decreasing);  distinct cells; at most 9;
 (W3) (PW) holds on ALL of B = [-H/2, H/2]^2:  f(q) = sum_i (1 - n_i(q - z_i)) >= 1;
 (W4, only with --disjoint) the actual squares have pairwise disjoint interiors (exact separating
      axis test with the four edge normals).
Proof of (W3) completeness: f is upper semicontinuous (holes closed, double-cover sets open), and it is
constant on every open face of the arrangement of the edge lines of the relevant unit squares inside
B.  Every point of B lies in the closure of a face, so f >= 1 on all faces implies f >= 1 on B.  Faces
are sampled by the slab method: all pairwise intersection abscissae of the lines and all abscissae where a
line crosses the horizontal edges of B, inside (-H/2, H/2), are critical; at each slab midpoint x_m every face meeting the slab contributes an open interval between
consecutive lines, whose midpoint is tested.  Every face contains a full slab in its x-projection
(its vertices lie on critical abscissae), so every face is tested.
Usage: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 rdz_cover_check.py WITNESS.json [--disjoint]
"""
import sys, json, hashlib
from fractions import Fraction as Fr
from rdz_kernel import S, D, H, tan_lo, w_lo, rot_from_u

HALF = Fr(1, 2)
NEAR = [(sx * S / 2, sy * S / 2) for sx in (-1, 1) for sy in (-1, 1)]

def n4(y, c, sn):
    """n_t(y) for |y|_inf <= 3/4: only the four lattice points (+-S/2, +-S/2) of Gamma can
    contribute, since every other L in Gamma has |L|_inf >= 3S/2 and then
    |y - L|_inf >= 3S/2 - 3/4 > 0.72 > sqrt(2)/2 >= the circumradius of the unit square."""
    assert abs(y[0]) <= Fr(3, 4) and abs(y[1]) <= Fr(3, 4)
    cnt = 0
    for (Lx, Ly) in NEAR:
        a = y[0] - Lx; b = y[1] - Ly
        if abs(a * c + b * sn) < HALF and abs(-a * sn + b * c) < HALF:
            cnt += 1
    return cnt

def load(fn):
    J = json.load(open(fn))
    T = Fr(J['T_deg'])
    pws = []
    for r in J['pinwheels']:
        tau = Fr(r['tau']); c, sn = rot_from_u(tau)
        pws.append({'cell': (tuple(r['cell']) if r.get('cell') else None), 'u': Fr(r['u']), 'v': Fr(r['v']),
                    'tau': tau, 'c': c, 'sn': sn})
    return J, T, pws

def check_W1_W2(T, pws):
    tl = tan_lo(T)
    wl = w_lo(T)
    lT = wl - S * (wl * wl - 1)          # >= l_s(w(T))
    sig_lo = S + H - lT                   # <= sigma_T
    ok1 = all(abs(p['tau']) < 1 and abs(2 * p['tau'] / (1 - p['tau'] ** 2)) <= tl for p in pws)
    ok2 = all(abs(p['u']) < sig_lo / 2 and abs(p['v']) < sig_lo / 2 for p in pws)
    cells = [p['cell'] for p in pws if p['cell'] is not None]
    ok2 = ok2 and len(pws) <= 9 and len(set(cells)) == len(cells) and all(1 <= k <= 3 and 1 <= l <= 3 for (k, l) in cells)
    return ok1, ok2, float(sig_lo / 2)

def lines_of(pws):
    """edge lines y = m x + b of the four near unit squares of every pinwheel (in q coordinates),
    and the abscissae of vertical edge lines (tilt 0 only)."""
    L = []; VX = []
    for p in pws:
        c, sn = p['c'], p['sn']
        for (Lx, Ly) in NEAR:
            Cx = p['u'] + Lx; Cy = p['v'] + Ly
            n1 = Cx * c + Cy * sn; n2 = -Cx * sn + Cy * c
            for e in (HALF, -HALF):
                # c x + sn y = n1 + e ;  -sn x + c y = n2 + e
                if sn != 0:
                    L.append((-c / sn, (n1 + e) / sn))
                else:
                    VX.append((n1 + e) / c)
                L.append((sn / c, (n2 + e) / c))
    return list(set(L)), VX

def f_at(q, pws):
    return sum(1 - n4((q[0] - p['u'], q[1] - p['v']), p['c'], p['sn']) for p in pws)

def check_W3(pws):
    lo, hi = -H / 2, H / 2
    L0, VX = lines_of(pws)
    L = [ln for ln in L0
         if not (max(ln[0] * lo + ln[1], ln[0] * hi + ln[1]) <= lo or min(ln[0] * lo + ln[1], ln[0] * hi + ln[1]) >= hi)]
    xs = {lo, hi} | {x for x in VX if lo < x < hi}
    for (m, b) in L:                      # crossings with the horizontal edges of B are vertices too
        if m != 0:
            for yb in (lo, hi):
                x = (yb - b) / m
                if lo < x < hi:
                    xs.add(x)
    for i in range(len(L)):
        m1, b1 = L[i]
        for j in range(i + 1, len(L)):
            m2, b2 = L[j]
            if m1 != m2:
                x = (b2 - b1) / (m1 - m2)
                if lo < x < hi:
                    xs.add(x)
    xs = sorted(xs)
    worst = None; npts = 0
    for k in range(len(xs) - 1):
        xm = (xs[k] + xs[k + 1]) / 2
        ys = {lo, hi}
        for (m, b) in L:
            y = m * xm + b
            if lo < y < hi:
                ys.add(y)
        ys = sorted(ys)
        for r in range(len(ys) - 1):
            q = (xm, (ys[r] + ys[r + 1]) / 2)
            val = f_at(q, pws); npts += 1
            if worst is None or val < worst[0]:
                worst = (val, q)
    return worst, len(L), len(xs) - 1, npts

def overlap(p1, p2):
    """exact: do the open unit squares of two placed pinwheels overlap?"""
    (k1, l1), (k2, l2) = p1['cell'], p2['cell']
    c1 = (k1 * S + D / 2 + p1['u'], l1 * S + D / 2 + p1['v'])
    c2 = (k2 * S + D / 2 + p2['u'], l2 * S + D / 2 + p2['v'])
    dx = c2[0] - c1[0]; dy = c2[1] - c1[1]
    for p in (p1, p2):
        for (nx, ny) in ((p['c'], p['sn']), (-p['sn'], p['c'])):
            r = Fr(0)
            for q in (p1, p2):
                r += (abs(nx * q['c'] + ny * q['sn']) + abs(-nx * q['sn'] + ny * q['c'])) / 2
            if abs(dx * nx + dy * ny) >= r:
                return False          # separating axis: interiors disjoint
    return True                       # no separating axis among the four normals: interiors overlap

def main():
    fn = sys.argv[1]; disj = '--disjoint' in sys.argv
    J, T, pws = load(fn)
    print(f"witness {fn} (sha256 {hashlib.sha256(open(fn, 'rb').read()).hexdigest()[:16]}...), T = {T} deg, {len(pws)} zone squares")
    ok1, ok2, half = check_W1_W2(T, pws)
    print(f"(W1) all |tilt| <= T: {ok1};  (W2) offsets in open zone cells (|u|,|v| < {half:.6f}), distinct cells, <= 9: {ok2}")
    worst, nl, ns, npts = check_W3(pws)
    ok3 = worst[0] >= 1
    print(f"(W3) {nl} lines, {ns} slabs, {npts} face points; min f = {worst[0]} at {tuple(float(x) for x in worst[1])}: {ok3}")
    ok4 = True
    if disj:
        bad = [(i, j) for i in range(len(pws)) for j in range(i + 1, len(pws)) if overlap(pws[i], pws[j])]
        ok4 = not bad and all(p['cell'] is not None for p in pws)
        print(f"(W4) pairwise disjoint interiors of the actual squares: {ok4} {bad[:5]}")
    allok = ok1 and ok2 and ok3 and ok4
    print('COVER WITNESS CHECK PASS' if allok else 'COVER WITNESS CHECK FAIL')
    return allok

if __name__ == '__main__':
    sys.exit(0 if main() else 1)
