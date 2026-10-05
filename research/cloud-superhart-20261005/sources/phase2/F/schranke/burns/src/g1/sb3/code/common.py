"""d1-tied-g10 common helpers (float geometry for GUIDING only; certificates never depend on these floats).
D4 convention of check_geo2 / geo_oracle: g in 0..7, r = g % 4 quarter turns (x, y) -> (T - y, x) about the
centre, then the diagonal reflection (x, y) -> (y, x) if g >= 4; angles (mod 90 deg) keep their sign under r and
change sign under the reflection."""
import os, sys, json, math
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
T = F(4675530093604551, 10 ** 15); LF = float(T)
THI = F(20711, 50000); NFULL = 2486
L_KLED = F(466001, 100000)
U_HI = F(6516737830346070288263373431971037812025159, 1393796574908163946345982392040522594123776)


def d4_pt(g, x, y, Tv=LF):
    r, f = g % 4, g // 4
    for _ in range(r):
        x, y = Tv - y, x
    if f:
        x, y = y, x
    return x, y


def norm_deg(th):
    return (th + 45.0) % 90.0 - 45.0


def img_sq(g, sq):
    x, y = d4_pt(g, sq[0], sq[1])
    th = sq[2] if g < 4 else -sq[2]
    return (x, y, norm_deg(th))


def tang(k):
    return THI if k >= NFULL else F(k, 6000)


def kdeg(k):
    return math.degrees(2 * math.atan(float(tang(k))))


def fbox(c):
    return tuple(float(F(str(v))) for v in c['box'])


def in_piece(c, p, eps=1e-9):
    x0, x1, y0, y1 = fbox(c)
    x, y, th = p
    if not (x0 - eps <= x <= x1 + eps and y0 - eps <= y <= y1 + eps):
        return False
    t = math.tan(math.radians(th) / 2)
    return float(tang(c['k0'])) - 1e-12 <= t <= float(tang(c['k1'])) + 1e-12


def load_shadow(fn):
    """17 squares (x, y, theta_deg) of an exact census configuration, scaled to side T (centres * T/L)."""
    d = json.load(open(fn))
    L = F(d['L']); s = T / L
    out = []
    for q in d['squares']:
        x = float(F(q['x']) * s); y = float(F(q['y']) * s)
        th = math.degrees(math.atan2(float(F(q['sin'])), float(F(q['cos']))))
        out.append((x, y, norm_deg(th)))
    return d, out


def canon_json(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'))


def fname(nid, limit=120):
    import hashlib
    s = nid.replace('/', '_')
    return s if len(s) <= limit else s[:80] + '_' + hashlib.sha1(nid.encode()).hexdigest()[:16]
