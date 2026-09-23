"""COMPUTED_RIGOROUS certificate for Lemma BGA-CURVE (see PLACEMENT.txt).

For each tilt bin [a,b] (degrees) and threshold theta it proves:
  for every signed tilt t with tan t in [m1,m2] (m1 <= tan a, m2 >= tan b, rational) and every
  centre z in R^2:  area(T(t,z) cap G_per) >= theta,
where T(t,z) = z + R_t [-1/2,1/2]^2 and G_per = union_{k,l in Z} (ks+d,(k+1)s) x (ls+d,(l+1)s).

Reductions (proved in PLACEMENT.txt): G_per is invariant under translations by s in x and y and
under the rotation rho(x,y) = (d-y, x) (90 degrees about o=(d/2,d/2)); rho maps T(t,z) to
T(t+90deg, rho z) = T(t, rho z).  Hence every centre is equivalent to one in the closed
fundamental domain o + [0,s/2]^2.

Cells: (tilt interval [m1,m2], centre box of half-width r).  For a rational direction phi
(tan(phi/2)=u) with tan phi in [m1,m2], TD >= tan|t-phi| and lam = 1/(1+TD), the square
R_phi(lam Q) is contained in R_t Q (half-extent (lam/2)(cos D + sin D) <= (lam/2)(1+TD) = 1/2).
The eroded rectangle K = intersection over the box of z + R_phi(lam Q) is therefore contained in
T(t,z) for every (t,z) of the cell, so area(T cap G_per) >= area(K cap G_per), computed EXACTLY
with fractions.Fraction.  Floats only pre-screen and choose splits; a leaf is accepted only on
its exact area.  Unresolved cells at the depth limit are reported (never dropped).

usage: python3 bga_cert.py BINFILE OUTJSON     (BINFILE lines: a_deg b_deg theta)
"""
from fractions import Fraction as Fr
import math, sys, json, time
import bga_kernel as K

S = K.S; D_ = K.D_

def choose_u(m1, m2):
    tm = (float(m1) + float(m2)) / 2
    phi = math.atan(tm)
    den = 64
    while True:
        u = Fr(math.tan(phi / 2)).limit_denominator(den)
        c, sn = K.pyth_dir(u)
        if m1 <= sn / c <= m2:
            return u
        den *= 4
        if den > 10 ** 12:
            raise RuntimeError("no rational direction")

_tilt_cache = {}
def tilt_data(m1, m2):
    key = (m1, m2)
    if key not in _tilt_cache:
        u = choose_u(m1, m2)
        c, sn, lam = K.tilt_cell_data(m1, m2, u)
        _tilt_cache[key] = (c, sn, lam, float(c), float(sn), float(lam))
    return _tilt_cache[key]

def flt_rect(cx, cy, r, fc, fsn, flam):
    a1 = flam / 2 - r * (abs(fc) + abs(fsn))
    if a1 <= 0:
        return None
    n1 = (fc, fsn); n2 = (-fsn, fc)
    return [(cx + e1 * a1 * n1[0] + e2 * a1 * n2[0], cy + e1 * a1 * n1[1] + e2 * a1 * n2[1])
            for (e1, e2) in ((1, 1), (-1, 1), (-1, -1), (1, -1))]

def certify_bin(m1, m2, theta, n_t0=4, n_z0=8, rmin=Fr(1, 2 ** 14), tdmin=1e-6, time_limit=1500):
    t_start = time.time()
    o = D_ / 2
    side = S / 2
    step = side / n_z0
    tcuts = [m1 + (m2 - m1) * Fr(i, n_t0) for i in range(n_t0 + 1)]
    stack = []
    for it in range(n_t0):
        for i in range(n_z0):
            for j in range(n_z0):
                stack.append((tcuts[it], tcuts[it + 1], o + step * (i + Fr(1, 2)), o + step * (j + Fr(1, 2)), step / 2))
    leaves = 0; exact_calls = 0; minarea = None; unresolved = []; min_r = None; min_dt = None
    theta_f = float(theta)
    while stack:
        if time.time() - t_start > time_limit:
            unresolved.append(('TIMEOUT', len(stack)))
            break
        a, b, cx, cy, r = stack.pop()
        c, sn, lam, fc, fsn, flam = tilt_data(a, b)
        P = flt_rect(float(cx), float(cy), float(r), fc, fsn, flam)
        fa = K.flt_grid_area(P) if P is not None else -1.0
        if fa > theta_f + 1e-12:
            Kr = K.inner_rect(cx, cy, r, r, c, sn, lam)
            exact_calls += 1
            if Kr is not None:
                ea = K.grid_area(Kr)
                if ea >= theta:
                    leaves += 1
                    if minarea is None or ea < minarea:
                        minarea = ea
                    if min_r is None or r < min_r:
                        min_r = r
                    dt = float(b - a)
                    if min_dt is None or dt < min_dt:
                        min_dt = dt
                    continue
        # split: compare tilt loss (1-lam)/2 with box loss r(|c|+|s|)
        tl = (1 - flam) / 2
        bl = float(r) * (abs(fc) + abs(fsn))
        can_t = float(b - a) > tdmin
        can_z = r > rmin
        if not can_t and not can_z:
            unresolved.append((float(a), float(b), float(cx), float(cy), float(r), fa))
            if len(unresolved) > 50:
                break
            continue
        if can_t and (tl >= bl or not can_z):
            mid = (a + b) / 2
            stack.append((a, mid, cx, cy, r)); stack.append((mid, b, cx, cy, r))
        else:
            r2 = r / 2
            for dx in (-r2, r2):
                for dy in (-r2, r2):
                    stack.append((a, b, cx + dx, cy + dy, r2))
    return dict(leaves=leaves, exact_calls=exact_calls,
                min_certified_leaf_area=(str(minarea) if minarea is not None else None),
                min_leaf_area_float=(float(minarea) if minarea is not None else None),
                smallest_leaf_halfwidth=(float(min_r) if min_r else None), smallest_tan_width=min_dt,
                unresolved=unresolved[:10], n_unresolved=len(unresolved),
                secs=round(time.time() - t_start, 1))

if __name__ == '__main__':
    binfile, out = sys.argv[1], sys.argv[2]
    tl = float(sys.argv[3]) if len(sys.argv) > 3 else 1500
    results = []
    try:
        results = json.load(open(out))['bins']
    except Exception:
        results = []
    done = {(r['a_deg'], r['b_deg'], r['theta']) for r in results if r['status'] == 'PASS'}
    for line in open(binfile):
        line = line.split('#')[0].strip()
        if not line:
            continue
        a_s, b_s, th_s = line.split()
        if (a_s, b_s, th_s) in done:
            continue
        a, b, th = Fr(a_s), Fr(b_s), Fr(th_s)
        m1 = K.tan_lo_deg(a) if a > 0 else Fr(0)
        m2 = K.tan_hi_deg(b)
        m1 = Fr(math.floor(m1 * 10 ** 12), 10 ** 12)      # round outward (m1 down)
        m2 = Fr(math.ceil(m2 * 10 ** 12), 10 ** 12)       # (m2 up)
        res = certify_bin(m1, m2, th, time_limit=tl)
        res.update(dict(a_deg=a_s, b_deg=b_s, theta=th_s, tan_lo=str(m1), tan_hi=str(m2),
                        status=('PASS' if res['n_unresolved'] == 0 else 'FAIL')))
        results = [r for r in results if not (r['a_deg'] == a_s and r['b_deg'] == b_s and r['theta'] == th_s)]
        results.append(res)
        json.dump(dict(description='BGA-CURVE bins: area(T cap G_per) >= theta for all tilts in bin, all centres',
                       bins=results), open(out, 'w'), indent=1)
        print(a_s, b_s, th_s, res['status'], 'leaves', res['leaves'], 'secs', res['secs'],
              'minleaf', res['min_leaf_area_float'], flush=True)
