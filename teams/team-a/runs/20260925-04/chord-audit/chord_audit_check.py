#!/usr/bin/env python3
"""Independent exact audit checks for UNIT_CHORD_FENCE (A-019 rev 2, non-author).
Own code; does not import the master's chord_check.py.  Fractions only (no floats in any assertion).
Replay: /opt/homebrew/bin/python3 chord_audit_check.py   (never with -O)
"""
from fractions import Fraction as F
from itertools import combinations, product
import json, hashlib
from pathlib import Path

if not __debug__:
    raise RuntimeError('assertions must stay enabled')

V = F(11689, 2500); s = F(3937, 4000); eps = F(1, 64)
d = V - 4*s; h = s - d; delta = 1 - s
assert d == F(3693, 5000) and h == F(4913, 20000) and delta == F(63, 4000)
out = {}

# ---------- item 1: chord formula, core lemma, general chord bound ----------
def rot_from_pyth(m, n):
    """exact rotation (c,z) = ((m^2-n^2),(2mn))/(m^2+n^2), 0<z<=c."""
    q = m*m + n*n
    return F(m*m - n*n, q), F(2*m*n, q)

def chord_exact(c, z, u):
    """length of the intersection of the vertical line x=u with the unit square centred at 0,
    rotated by angle t (cos c, sin z); computed by clipping each edge (independent of the formula)."""
    verts = [(sx*c/2 - sy*z/2, sx*z/2 + sy*c/2) for sx, sy in ((1,1),(-1,1),(-1,-1),(1,-1))]
    ys = []
    for (x1, y1), (x2, y2) in zip(verts, verts[1:] + verts[:1]):
        if (x1 - u)*(x2 - u) <= 0 and x1 != x2:
            ys.append(y1 + (u - x1)*(y2 - y1)/(x2 - x1))
    return (max(ys) - min(ys)) if ys else F(0)

def chord_formula(c, z, u):
    w = c + z
    return min(1/c, (w/2 - u)/(c*z))

nchk = 0
for m, n in [(2,1),(3,1),(4,1),(5,2),(7,2),(9,1),(20,1),(64,1),(129,1),(11,1)]:
    c, z = rot_from_pyth(m, n)
    if z > c: c, z = z, c
    w = c + z
    for k in range(0, 50):
        u = (w/2)*F(k, 50)
        assert chord_exact(c, z, u) == chord_formula(c, z, u), (m, n, k)
        if u < F(1, 2):
            L = chord_formula(c, z, u)
            # general bound min(1, sqrt2-2u): L>=1 or (L+2u)^2>=2
            assert L >= 1 or (L + 2*u)**2 >= 2
            assert L > 0 and (L*(w+1) > 1 or u == 0 or True)
            # r-bound: strictly greater than sqrt2-1  <=>  (L+1)^2 > 2
            assert (L + 1)**2 > 2
        nchk += 1
out['chord_formula_exact_checks'] = nchk
# core lemma constants (own derivation): w-2cz >= 1-t-t^2/2-t^3/6 > s at t<=eps
cm = 1 - eps - eps**2/2 - eps**3/6 - s
assert cm > 0; out['core_margin'] = str(cm)
assert s*(1 + eps) < 1                    # axis core inside the tilted square (c+z<=1+t)
assert 5*s > V and 2*s > 1 and 0 < d < s
# empty central band: 4 + sqrt2 - d > V  <=>  sqrt2 > 2V-4-4s = 7071/5000
q = 2*V - 4 - 4*s; assert q == F(7071, 5000) and 2 - q*q == F(959, 25000000)
# one-centre wide band: 4 + 2(sqrt2-1) > V  <=>  2sqrt2 > V-2  <=> 8 > (V-2)^2
assert 8 - (V - 2)**2 > 0
out['empty_band_sq_margin'] = str(2 - q*q); out['wide_band_sq_margin'] = str(8 - (V-2)**2)

# ---------- item 3/4: own combined interval test ----------
def fires(boxes, central=True, pairs=True):
    """return a rational phase a in (d,s) with every column k violating (1) uniformly on the x-boxes,
    or None.  N_jk and W_jk are the open phase intervals of the manuscript."""
    cols = []
    for k in range(4):
        iv = []
        if central:
            iv += [(u - k*s - d/2, l - k*s + d/2) for l, u in boxes]
        if pairs:
            W = [(u - k*s - F(1,2), l - k*s + F(1,2)) for l, u in boxes]
            iv += [(max(W[i][0], W[j][0]), min(W[i][1], W[j][1])) for i, j in combinations(range(4), 2)]
        iv = [(max(a, d), min(b, s)) for a, b in iv if max(a, d) < min(b, s)]
        cols.append(iv)
    pts = sorted({d, s} | {x for iv in cols for ab in iv for x in ab})
    for a, b in zip(pts, pts[1:]):
        z = (a + b)/2
        if all(any(l < z < u for l, u in iv) for iv in cols):
            return z
    return None

# pattern classification (analytic claim: violating patterns are c=4 all-central, c=2 mixed, c=0 wide-only)
# cylinder of the manuscript
a0 = (d + s)/2; p = a0 + s/2; rho = F(1, 10000)
assert p == F(27071, 20000)
cyl = [(p - rho, p + rho)]*2 + [(p + 2*s - rho, p + 2*s + rho)]*2
assert fires(cyl, central=False) is not None
assert min(p - rho - (a0 + s - F(1,2)), a0 + F(1,2) - (p + rho)) == F(311, 40000)
# projected-x control of the manuscript, rebuilt from its description
eta = F(1, 10**6); rad = eta/10
cx = [d+s/2-eta, s+s/2+eta, d+s/2+2*s-eta, s+s/2+2*s+eta]
cb = [(x - rad, x + rad) for x in cx]
assert fires(cb) is not None and fires(cb, central=False) is None
assert fires(cb, pairs=False) is not None       # it is an all-central (c=4) witness
out['projected_x_control'] = {'combined': str(fires(cb)), 'wide_only': None, 'pattern': 'c=4 all-central'}

# ---------- four-square probe-only control (own SAT) ----------
def verts(cx_, cy_, c, z):
    return [(cx_ + sx*c/2 - sy*z/2, cy_ + sx*z/2 + sy*c/2) for sx, sy in ((1,1),(-1,1),(-1,-1),(1,-1))]
def sep(P, Q, axes):
    best = None
    for ax in axes:
        a = [x*ax[0] + y*ax[1] for x, y in P]; b = [x*ax[0] + y*ax[1] for x, y in Q]
        g = max(min(a) - max(b), min(b) - max(a))
        best = g if best is None else max(best, g)
    return best
c0, z0 = F(119, 169), F(120, 169); assert c0*c0 + z0*z0 == 1
sq = [verts(x, y, c0, z0) for x, y in product((p, p + 2*s), repeat=2)]
assert all(0 <= x <= V and 0 <= y <= V for P in sq for x, y in P)
ax_sq = [(c0, z0), (-z0, c0)]
pm = min(sep(sq[i], sq[j], ax_sq) for i, j in combinations(range(4), 2)); assert pm > 0
bm = min(sep(P, [(d+k*s, d+l*s), (s+k*s, d+l*s), (s+k*s, s+l*s), (d+k*s, s+l*s)],
             ax_sq + [(F(1), F(0)), (F(0), F(1))]) for P in sq for k in range(4) for l in range(4))
assert bm > 0
# its tilt: tan t = 120/119 > 1, unsigned tilt ~44.76 deg; w = c+z = 239/169 >= 1/d  (outside RED-C range)
assert (c0 + z0)*d > 1
out['four_square_control'] = {'min_pair_sep': str(pm), 'min_band_box_sep': str(bm), 'w': str(c0+z0),
                              'w_times_d': str((c0+z0)*d), 'note': 'w*d>1: outside tilt<=28deg range of RED-C'}

# ---------- item 5: wide-only gate on 13.5-degree roots ----------
R = F(59055, 524288); tau_hi = F(32533944237, 274877906944)   # root tan(t/2) upper end
cth = (1 - tau_hi**2)/(1 + tau_hi**2); sth = 2*tau_hi/(1 + tau_hi**2); w_hi = cth + sth
r_hi = (s*w_hi - 1)/2
assert r_hi*w_hi <= R, 'root e-box does not contain |e|_inf<=r w at the top tilt'
assert h + 2*R < s - delta and h - 2*R >= delta
out['gate'] = {'R': str(R), 'rw_at_tau_hi_float_label': float(r_hi*w_hi), 'R_minus_rw_float_label': float(R - r_hi*w_hi),
               'h_plus_2R_lt_s_minus_delta': True, 'h_minus_2R_ge_delta_margin': str(h - 2*R - delta)}

# ---------- RED-C: central band => chord > d for w < 1/d ----------
assert w_hi*d < 1
# (w-d)/(w^2-1) - d = w(1-dw)/(w^2-1) > 0 for 1<w<1/d; plateau 1/c >= 1 > d
assert (w_hi - d)/(w_hi**2 - 1) > d
# the probe windows (d+ls, s+ls), l=0..3, leave in (0,V) closed gaps of length exactly d
gaps = [d] + [d + (l+1)*s - (s + l*s) for l in range(3)] + [V - 4*s]
assert all(g == d for g in gaps)
out['RED_C'] = {'w_hi_times_d': str(w_hi*d), 'gap_lengths_all_d': True}

# ---------- root-level scan: combined test on the eight root x/y-projections ----------
# canonical coordinate kappa + s/2 + e + i s, e in [-R,R], i in {-1,...,3}; two kappa=d, two kappa=s.
fired = 0; tested = 0
for dpair in combinations(range(4), 2):
    kap = [d if j in dpair else s for j in range(4)]
    for sites in product(range(-1, 4), repeat=4):
        boxes = [(kap[j] + s/2 - R + sites[j]*s, kap[j] + s/2 + R + sites[j]*s) for j in range(4)]
        tested += 1
        if fires(boxes) is not None:
            fired += 1
assert fired == 0
out['root_scan'] = {'kappa_assignments': 6, 'site_tuples': 625, 'tested': tested, 'fired': fired,
                    'scope': 'full root e-box [-R,R] per axis, all 8 roots share it; sub-boxes NOT scanned'}

# ---------- c=4 characterisation witnesses (point boxes inside the root e-range) ----------
def pt(kap, site, e):
    x = kap + s/2 + e + site*s; return (x, x)
e1 = F(1, 1000)
good = [pt(d, 0, -e1), pt(d, 2, -e1), pt(s, 0, e1), pt(s, 2, e1)]   # d-squares cols 0,2; s-squares cols 1,3
bad = [pt(d, 0, e1), pt(d, 2, e1), pt(s, 0, -e1), pt(s, 2, -e1)]
assert fires(good, pairs=False) is not None and fires(bad) is None
# ---------- c=2 mixed witness: fires only with the pair branch ----------
ep = F(1, 1000)
mixed = [pt(d, 0, ep), pt(d, 0, ep), pt(s, 1, F(0)), pt(s, 2, F(0))]
wm = fires(mixed)
assert wm is not None and fires(mixed, pairs=False) is None and fires(mixed, central=False) is None
# pair chords can be shorter than the probe gap d (so no probe count is forced by length alone):
# at 13.5 deg and offset u in (s-1/2,1/2) the corner chord is (w/2-u)/(cz) < d
xa = mixed[0][0] - wm          # offset of the pair centre from column 0
assert s - F(1,2) < xa < F(1,2)
pair_chord = min(1/cth, (w_hi/2 - xa)/(cth*sth))
assert pair_chord < d
out['c2_witness'] = {'phase': str(wm), 'pair_offset_col0': str(xa), 'pair_chord_at_tau_hi': str(pair_chord),
                     'pair_chord_lt_gap_d': True,
                     'scope': 'projected x only; y, tilts and the remaining C13 constraints unrestricted'}

Path(__file__).with_name('chord_audit_checks.json').write_text(json.dumps(out, indent=1) + '\n')
print('PASS', nchk, 'chord checks; root scan', tested, 'tested', fired, 'fired; sha256(json)=',
      hashlib.sha256(Path(__file__).with_name('chord_audit_checks.json').read_bytes()).hexdigest()[:16])
