"""nodes.py -- build bnb2-format residual nodes (side T) around atlas basins (for tests and the window-gap table).

A basin variant P (17 x (x, y, theta), own side L_b) is scaled to side T (centres times T/L_b, as basin_match.py does);
each square i becomes one class with n=1: centre box [c_i - r_p, c_i + r_p]^2 (exact rationals), angle class = the
half-angle chain section [k0, k1) (width 1/6000 in t = tan(|theta|/2)) containing |theta_i| -/+ r_a with its sign
(both signs if the range crosses 0).  The node is in the ORIGINAL frame of the variant; the certificate carries g."""
import json, math
from fractions import Fraction as F

ME4 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact'
T_SIDE = F(4675530093604551, 10 ** 15)
THI = F(20711, 50000)
NFULL = 2486


def load_polished():
    pol = {}
    for line in open(ME4 + '/data/polished_0_235.jsonl'):
        d = json.loads(line)
        pol[d['idx']] = d
    return pol


def load_float_variants():
    out = []
    for line in open(ME4 + '/data/atlas_configs.jsonl'):
        d = json.loads(line)
        out.append(d)
    return out


def load_embeddings():
    return json.load(open(ME4 + '/runs/member_arb.json'))['records']


def norm45(th):
    """radians -> degrees in (-45, 45]"""
    d = math.degrees(th) % 90.0
    if d > 45.0:
        d -= 90.0
    return d


def chain_class_for(th_deg, ra_deg):
    """(k0, k1, signs) of the smallest chain section containing theta in [th-ra, th+ra] (theta in (-45,45])."""
    lo, hi = th_deg - ra_deg, th_deg + ra_deg
    def kidx(a):
        t = math.tan(math.radians(abs(a)) / 2)
        return min(int(t * 6000), NFULL - 1)
    if lo <= 0 <= hi:
        k1 = max(kidx(lo), kidx(hi)) + 1
        return 0, k1, [1, -1]
    if hi < 0:
        a, b = -hi, -lo
        return kidx(a), kidx(b) + 1, [-1]
    return kidx(lo), kidx(hi) + 1, [1]


def make_node(X, L, rp, ra_deg, rp_exact=True):
    """X: list of 17 (x, y, theta_rad) (Fractions or floats), L: side. Returns bnb2 classes (side T)."""
    L = F(L)
    s = T_SIDE / L
    rp = F(rp)
    cls = []
    for i, (x, y, th) in enumerate(X):
        cx = F(x) * s; cy = F(y) * s
        cx = F(round(cx * 10 ** 12), 10 ** 12); cy = F(round(cy * 10 ** 12), 10 ** 12)   # grid (box contains +-1e-12 shift: measured by rp)
        box = [cx - rp, cx + rp, cy - rp, cy + rp]
        k0, k1, sg = chain_class_for(norm45(float(th)), float(ra_deg))
        cls.append(dict(name='q%d' % i, n=1, box=[str(v) for v in box], k0=k0, k1=k1, signs=sg))
    return cls


def ref_angles(typ, X, g, roles):
    """float reference angles (deg) of the representatives in the type frame (only used to pick m)."""
    refl = (g[0] + g[1] + g[2]) % 2 == 1
    out = {}
    for q in typ['squares']:
        th = float(X[roles[q]][2])
        if refl:
            th = -th
        d = norm45(th)
        role = typ['role'][q]
        if role == 'frm':
            out[q] = d
        else:
            out[q] = d if d > 0 else d + 90.0     # tilted squares: representative in (0, 90)
    return out
