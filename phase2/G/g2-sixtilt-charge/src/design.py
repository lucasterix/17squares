# design.py -- g2-sixtilt-charge: charge designs (sites + rule orbits) in UNIT-PARENT coordinates.
#
# Container [0,Lc]^2 with Lc = V = 11689/2500 by default; parents are unit squares (A = 1).
# A design is:
#   sites  : list of exact rational points (Fraction x, Fraction y), D4-closed (images of [0,Lc]^2)
#   images : list of rule images  (orbit_id, sites tuple, kind, coeff tuple, k, winsets tuple)
#   orbits : per orbit: list of image indices, budget per image
# Kleddamag v1.1.0 sites/rules (MIT licence, Copyright (c) 2026 Kleddamag and contributors) are
# imported as DATA only and transported by a D4-equivariant site map (see kleddamag_design()).
import json, os, math
from fractions import Fraction as Fr
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = Fr(11689, 2500)
KCERT = os.path.join(HERE, 'data', 'kleddamag', 'certificate.json')


def d4_images(x, y, L):
    return [(x, y), (L - x, y), (x, L - y), (L - x, L - y),
            (y, x), (L - y, x), (y, L - x), (L - y, L - x)]


def round_half_even(q, D):
    """nearest multiple of 1/D (ties to even numerator) -- commutes with x -> L-x when L*D is even."""
    z = q * D
    f = z.numerator // z.denominator
    r = z - f
    if r > Fr(1, 2) or (r == Fr(1, 2) and f % 2 == 1):
        f += 1
    return Fr(f, D)


class Design:
    def __init__(self, Lc, sites, images, D=10 ** 12):
        self.Lc = Fr(Lc)
        self.D = D
        assert (self.Lc * D).denominator == 1 and (self.Lc * D).numerator % 2 == 0
        self.sites = list(sites)
        self.images = list(images)
        self.nsites = len(self.sites)
        self.xy = np.array([[float(x), float(y)] for (x, y) in self.sites])
        orb = {}
        for i, im in enumerate(self.images):
            orb.setdefault(im[0], []).append(i)
        self.orbit_ids = sorted(orb)
        self.orbit_index = {o: k for k, o in enumerate(self.orbit_ids)}
        self.orbit_images = [orb[o] for o in self.orbit_ids]
        self.norb = len(self.orbit_ids)
        self.budget_img = [image_budget(im) for im in self.images]
        self.Mo = np.array([sum(self.budget_img[i] for i in lst) for lst in self.orbit_images], float)
        self._build_tables()

    def _build_tables(self):
        shapes = {}
        tabs = []
        sid = []
        nmax = max(len(im[1]) for im in self.images)
        self.nmax = nmax
        for im in self.images:
            key = (im[2], im[3], im[4], im[5])
            if key not in shapes:
                shapes[key] = len(tabs)
                tabs.append(rule_table(*key, nmax=nmax))
            sid.append(shapes[key])
        self.tables = np.array(tabs, np.int8)          # nshape x 2^nmax
        self.img_shape = np.array(sid, np.int64)
        pad = self.nsites  # dummy site index, never captured
        self.img_sites = np.array([list(im[1]) + [pad] * (nmax - len(im[1])) for im in self.images], np.int64)
        # incidence image -> orbit column
        self.img_orb = np.array([self.orbit_index[im[0]] for im in self.images], np.int64)

    # ---------------------------------------------------------------- float evaluation
    def captured(self, theta, B, centres):
        """bool array (N, nsites+1): site inside closed core (float)."""
        c, s = math.cos(theta), math.sin(theta)
        dx = self.xy[None, :, 0] - centres[:, 0:1]
        dy = self.xy[None, :, 1] - centres[:, 1:2]
        u = c * dx + s * dy
        v = -s * dx + c * dy
        h = B / 2
        cap = (np.abs(u) <= h) & (np.abs(v) <= h)
        return np.concatenate([cap, np.zeros((cap.shape[0], 1), bool)], axis=1)

    def orbit_rows(self, theta, B, centres):
        """(N, norb) float matrix F_o(p) = sum over images in orbit o of f_img(captured)."""
        cap = self.captured(theta, B, centres)
        N = cap.shape[0]
        g = cap[:, self.img_sites]                       # N x nimg x nmax
        mask = np.zeros(g.shape[:2], np.int64)
        for j in range(self.nmax):
            mask |= (g[:, :, j].astype(np.int64) << j)
        f = self.tables[self.img_shape[None, :], mask]   # N x nimg
        out = np.zeros((N, self.norb))
        np.add.at(out.T, self.img_orb, f.T)
        return out

    def check_d4(self):
        L = self.Lc
        look = {p: i for i, p in enumerate(self.sites)}
        assert len(look) == len(self.sites), 'duplicate sites'
        perms = []
        for g in range(8):
            perm = []
            for (x, y) in self.sites:
                q = d4_images(x, y, L)[g]
                assert q in look, 'site set not D4-closed'
                perm.append(look[q])
            perms.append(perm)
        for lst in self.orbit_images:
            canon = {}
            for i in lst:
                c = canonical(self.images[i])
                canon[c] = canon.get(c, 0) + 1
            for g in range(8):
                moved = {}
                for c, m in canon.items():
                    c2 = apply_perm(c, perms[g])
                    moved[c2] = moved.get(c2, 0) + m
                assert moved == canon, 'orbit not D4 closed'
        return True


def image_budget(im):
    o, sites, kind, coeff, k, winsets = im
    if kind == 'win':
        return 1
    return sum(coeff) // k


def rule_table(kind, coeff, k, winsets, nmax):
    n = len(coeff)
    t = []
    for X in range(1 << nmax):
        X &= (1 << n) - 1
        if kind == 'win':
            t.append(1 if any(all(X >> j & 1 for j in W) for W in winsets) else 0)
        else:
            t.append(1 if sum(coeff[j] for j in range(n) if X >> j & 1) >= k else 0)
    return t


def canonical(im):
    o, sites, kind, coeff, k, winsets = im
    if kind == 'win':
        return ('win', frozenset(frozenset(sites[j] for j in W) for W in winsets))
    return ('thr', k, frozenset(zip(sites, coeff)))


def apply_perm(c, perm):
    if c[0] == 'win':
        return ('win', frozenset(frozenset(perm[s] for s in W) for W in c[1]))
    return ('thr', c[1], frozenset((perm[s], a) for (s, a) in c[2]))


# ---------------------------------------------------------------- Kleddamag transport
def kleddamag_raw():
    cert = json.load(open(KCERT))
    D = cert['coordinate_denominator']
    L = Fr(cert['L'])
    LD = (L * D).numerator
    pts = []
    for (x, y, w) in cert['point_orbits']:
        for p in sorted(set(d4_images(x, y, LD))):
            pts.append((Fr(p[0], D), Fr(p[1], D)))
    images = []
    for oi, e in enumerate(cert['threshold_orbits']):
        n = len(e['sets'][0])
        coeff = tuple(e.get('coefficients', [1] * n))
        if 'winning_masks' in e:
            winsets = tuple(tuple(j for j in range(n) if m >> j & 1) for m in e['winning_masks'])
            kind = 'win'
        else:
            winsets = ()
            kind = 'thr'
        for img in e['sets']:
            images.append((oi, tuple(img), kind, coeff, e['threshold'], winsets))
    weights = [e['weight'] for e in cert['threshold_orbits']]
    return dict(L=L, A=Fr(cert['A']), pts=pts, images=images, weights=weights, cert=cert)


def site_map_factory(mode, TK, Lc, a=Fr(3, 2)):
    """1-D map [0,TK] -> [0,Lc] (unit-parent coordinates), odd about the centre (equivariant)."""
    d = Lc - TK
    half_K, half_L = TK / 2, Lc / 2
    if mode == 'scale':            # frozen-like: uniform scaling (pattern relative to container)
        return lambda x: x * Lc / TK
    if mode == 'split':            # keep distances to the nearest wall, gap in the middle
        def f(x):
            if x < half_K:
                return x
            if x > half_K:
                return x + d
            return half_L
        return f
    if mode == 'stretch':          # keep distance to wall within a, stretch the middle linearly
        s = (Lc - 2 * a) / (TK - 2 * a)
        def f(x):
            if x <= a:
                return x
            if x >= TK - a:
                return x + d
            return a + (x - a) * s
        return f
    raise ValueError(mode)


def kleddamag_design(mode='split', Lc=V, D=10 ** 12, a=Fr(3, 2)):
    raw = kleddamag_raw()
    AK = raw['A']
    TK = raw['L'] / AK
    f = site_map_factory(mode, TK, Lc, a)
    sites = []
    for (x, y) in raw['pts']:
        sites.append((round_half_even(f(x / AK), D), round_half_even(f(y / AK), D)))
    des = Design(Lc, sites, raw['images'], D=D)
    return des, np.array(raw['weights'], float)


# ---------------------------------------------------------------- intervals
def trig(u):
    return (1 - u * u) / (1 + u * u), 2 * u / (1 + u * u)


def interval_chain(n=2048, top=Fr(207107, 500000), eps=Fr(1, 10 ** 11), A=Fr(1)):
    """uniform half-angle chain [0,top] in n pieces (as Kleddamag); B=(A-eps)/gmax, r envelope."""
    rows = []
    for i in range(n):
        a = top * i / n
        b = top * (i + 1) / n
        t = (a + b) / 2
        ct, st = trig(t)
        g = []
        for u in (a, b):
            cu, su = trig(u)
            dot = ct * cu + st * su
            cr = abs(ct * su - st * cu)
            assert dot > 0 and dot >= cr
            g.append(dot + cr)
        gmax = max(g)
        B = (A - eps) / gmax
        r = A * min(sum(trig(a)), sum(trig(b))) / 2
        rows.append(dict(idx=i, a=a, b=b, t=t, B=B, r=r, theta=2 * math.atan(float(t)),
                         lo_deg=math.degrees(2 * math.atan(float(a))), hi_deg=math.degrees(2 * math.atan(float(b)))))
    return rows


# ---------------------------------------------------------------- numba fast float rows
from numba import njit


@njit(cache=True)
def _rows_kernel(xy, centres, c, s, h, img_sites, img_shape, tables, img_orb, norb, nsites):
    N = centres.shape[0]
    nimg, nmax = img_sites.shape
    out = np.zeros((N, norb), np.float64)
    cap = np.zeros(nsites + 1, np.uint8)
    for i in range(N):
        cx = centres[i, 0]; cy = centres[i, 1]
        for k in range(nsites):
            dx = xy[k, 0] - cx; dy = xy[k, 1] - cy
            u = c * dx + s * dy
            v = -s * dx + c * dy
            cap[k] = 1 if (abs(u) <= h and abs(v) <= h) else 0
        cap[nsites] = 0
        for m in range(nimg):
            msk = 0
            for j in range(nmax):
                if cap[img_sites[m, j]]:
                    msk |= (1 << j)
            if msk:
                out[i, img_orb[m]] += tables[img_shape[m], msk]
    return out


def orbit_rows_fast(des, theta, B, centres):
    return _rows_kernel(des.xy, np.ascontiguousarray(centres, np.float64), math.cos(theta), math.sin(theta),
                        float(B) / 2, des.img_sites, des.img_shape, des.tables.astype(np.float64),
                        des.img_orb, des.norb, des.nsites)


def add_point_orbits(des, reps, D=None):
    """New design = des + one single-site capture orbit (budget 1 per image) per representative point."""
    D = D or des.D
    L = des.Lc
    look = {p: i for i, p in enumerate(des.sites)}
    sites = list(des.sites)
    images = list(des.images)
    o0 = max(des.orbit_ids) + 1
    added = 0
    for (x, y) in reps:
        x = round_half_even(Fr(x), D); y = round_half_even(Fr(y), D)
        imgs = sorted(set(d4_images(x, y, L)))
        if any(p in look for p in imgs):
            continue
        for p in imgs:
            look[p] = len(sites); sites.append(p)
        for p in imgs:
            images.append((o0 + added, (look[p],), 'thr', (1,), 1, ()))
        added += 1
    return Design(L, sites, images, D=D), added


def rule_lists(L, D, rules, sites0=(), images0=(), o0=0):
    look = {p: i for i, p in enumerate(sites0)}
    sites = list(sites0)
    images = list(images0)
    added = 0
    for (pts, kind, coeff, k, winsets) in rules:
        pts = [(round_half_even(Fr(x), D), round_half_even(Fr(y), D)) for (x, y) in pts]
        if len(set(pts)) < len(pts):
            continue
        seen = set()
        imgs = []
        for g in range(8):
            gp = tuple(d4_images(x, y, L)[g] for (x, y) in pts)
            key = frozenset(zip(gp, coeff)) if kind == 'thr' else frozenset(frozenset(gp[j] for j in W) for W in winsets)
            if key in seen:
                continue
            seen.add(key)
            imgs.append(gp)
        for p in pts:
            orb = sorted(set(d4_images(p[0], p[1], L)))
            if orb[0] in look:
                continue
            for q in orb:
                look[q] = len(sites); sites.append(q)
        for gp in imgs:
            images.append((o0 + added, tuple(look[q] for q in gp), kind, tuple(coeff), k, tuple(tuple(W) for W in winsets)))
        added += 1
    return sites, images, added


def add_rule_orbits(des, rules, D=None):
    """New design = des + one orbit per rule; rule = (points [(x,y)...], kind, coeff, k, winsets)."""
    D = D or des.D
    sites, images, added = rule_lists(des.Lc, D, rules, des.sites, des.images, max(des.orbit_ids) + 1)
    return Design(des.Lc, sites, images, D=D), added


def rules_only_design(Lc, D, rules):
    sites, images, added = rule_lists(Lc, D, rules)
    return Design(Lc, sites, images, D=D), added
