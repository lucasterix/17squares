# design.py -- g9-charge-bundles: charge bundles (sites + rule orbits + integer weights) in UNIT-PARENT
# coordinates: container [0,T]^2, parents = unit squares (A = 1).
#
# Adapted from g2-sixtilt-charge/src/design.py (own project code, read-only there; copied + modified).
# Kleddamag v1.1.0 sites/rules (MIT licence, Copyright (c) 2026 Kleddamag and contributors) are used as
# DATA only and transported by the D4-equivariant 'split' map (distance to the nearest wall is kept).
#
# Site indexing = Kleddamag convention: for each point orbit (in order) the lexicographically sorted
# distinct D4 images of its representative are appended.  Rule images reference these indices.
import json, os, math, hashlib
from fractions import Fraction as Fr
import numpy as np
from numba import njit

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KCERT = os.path.join(HERE, 'data', 'kleddamag_certificate.json')
KSHA = '5f4f0988acc23b738bdf29ee855b9827cda10fce0e12a7b3a78e6923cc5f8dda'


def d4_int(x, y, N):
    return [(x, y), (N - x, y), (x, N - y), (N - x, N - y), (y, x), (N - y, x), (y, N - x), (N - y, N - x)]


def round_half_even(q, D):
    """nearest multiple of 1/D (ties to even numerator); commutes with x -> T-x when T*D is even."""
    z = q * D
    f = z.numerator // z.denominator
    r = z - f
    if r > Fr(1, 2) or (r == Fr(1, 2) and f % 2 == 1):
        f += 1
    return f   # integer numerator over D


class Design:
    """sites: list of integer points (X,Y) over D (site = (X/D, Y/D)), organised in point orbits;
    images: list of (orbit_id, sites tuple, kind, coeff tuple, k, winsets tuple-of-tuples)."""

    def __init__(self, T, D, orbit_reps, images, check=True):
        self.T = Fr(T)
        self.D = int(D)
        N = self.T * self.D
        assert N.denominator == 1 and N.numerator % 2 == 0, 'T*D must be an even integer'
        self.N = N.numerator
        self.orbit_reps = [tuple(p) for p in orbit_reps]
        sites = []
        self.site_orbit = []
        for oi, (x, y) in enumerate(self.orbit_reps):
            for p in sorted(set(d4_int(x, y, self.N))):
                sites.append(p)
                self.site_orbit.append(oi)
        self.sites = sites
        self.nsites = len(sites)
        if check:
            assert len(set(sites)) == len(sites), 'duplicate sites'
        self.xy = np.array([[x / self.D, y / self.D] for (x, y) in sites], float)
        self.images = [tuple(im) for im in images]
        orb = {}
        for i, im in enumerate(self.images):
            orb.setdefault(im[0], []).append(i)
        self.orbit_ids = sorted(orb)
        self.orbit_index = {o: k for k, o in enumerate(self.orbit_ids)}
        self.orbit_images = [orb[o] for o in self.orbit_ids]
        self.norb = len(self.orbit_ids)
        self.budget_img = [image_budget(im) for im in self.images]
        self.Mo = np.array([sum(self.budget_img[i] for i in lst) for lst in self.orbit_images], np.int64)
        self._build_tables()

    def _build_tables(self):
        shapes = {}
        tabs = []
        sid = []
        nmax = max(len(im[1]) for im in self.images)
        self.nmax = nmax
        for im in self.images:
            key = (im[2], tuple(im[3]), im[4], tuple(tuple(W) for W in im[5]))
            if key not in shapes:
                shapes[key] = len(tabs)
                tabs.append(rule_table(*key, nmax=nmax))
            sid.append(shapes[key])
        self.tables = np.array(tabs, np.float64)
        self.img_shape = np.array(sid, np.int64)
        pad = self.nsites
        self.img_sites = np.array([list(im[1]) + [pad] * (nmax - len(im[1])) for im in self.images], np.int64)
        self.img_orb = np.array([self.orbit_index[im[0]] for im in self.images], np.int64)

    # ------------------------------------------------------------ float rows (numba)
    def rows(self, theta, B, centres):
        """(N, norb) float matrix: F_o(centre) for unit weight on orbit o (closed core, float test)."""
        return _rows_kernel(self.xy, np.ascontiguousarray(centres, np.float64), math.cos(theta), math.sin(theta),
                            float(B) / 2, self.img_sites, self.img_shape, self.tables, self.img_orb,
                            self.norb, self.nsites)

    # ------------------------------------------------------------ D4 check (exact, integer)
    def check_d4(self):
        N = self.N
        look = {p: i for i, p in enumerate(self.sites)}
        perms = []
        for g in range(8):
            perms.append([look[d4_int(x, y, N)[g]] for (x, y) in self.sites])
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

    # ------------------------------------------------------------ export (Kleddamag-compatible format)
    def export(self, w_int, path, meta=None, chain_rows=None):
        """Write a Kleddamag-format certificate in unit-parent coordinates: L = T, A = 1.
        Only orbits with positive weight are written; sites of unused point orbits are dropped
        (site indices re-numbered consistently)."""
        w_int = [int(v) for v in w_int]
        used_orbits = [k for k in range(self.norb) if w_int[k] > 0]
        used_sites = sorted({s for k in used_orbits for i in self.orbit_images[k] for s in self.images[i][1]})
        used_porb = sorted({self.site_orbit[s] for s in used_sites})
        # new site numbering: for each used point orbit, its sorted images
        newidx = {}
        reps = []
        for po in used_porb:
            x, y = self.orbit_reps[po]
            reps.append([x, y, 0])
            for p in sorted(set(d4_int(x, y, self.N))):
                newidx[p] = len(newidx)
        thr = []
        M = 0
        for k in used_orbits:
            lst = self.orbit_images[k]
            im0 = self.images[lst[0]]
            kind, coeff, kk, winsets = im0[2], im0[3], im0[4], im0[5]
            e = dict(sets=[[newidx[self.sites[s]] for s in self.images[i][1]] for i in lst],
                     threshold=int(kk), weight=w_int[k])
            if kind == 'win':
                e['winning_masks'] = [sum(1 << j for j in W) for W in winsets]
            elif any(a != 1 for a in coeff):
                e['coefficients'] = [int(a) for a in coeff]
            thr.append(e)
            M += w_int[k] * int(self.Mo[k])
        cert = dict(L=str(self.T), A='1', coordinate_denominator=self.D, weight_denominator=1,
                    point_orbits=reps, threshold_orbits=thr, budget_units=M)
        if chain_rows is not None:
            cert['entries'] = [[str(r['a']), str(r['b']), str(r['t']), str(r['B'])] for r in chain_rows]
        if meta:
            cert['g9'] = meta
        raw = json.dumps(cert, separators=(',', ':')).encode()
        open(path, 'wb').write(raw)
        return M, hashlib.sha256(raw).hexdigest()


def load_bundle_design(path):
    """Read a g9 bundle (Kleddamag-format, unit parents) back into a Design + integer weights."""
    cert = json.load(open(path))
    T = Fr(cert['L'])
    D = int(cert['coordinate_denominator'])
    reps = [(int(x), int(y)) for (x, y, w) in cert['point_orbits']]
    images = []
    w = []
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
        w.append(int(e['weight']))
    des = Design(T, D, reps, images)
    return des, np.array(w, np.int64), cert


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


# ---------------------------------------------------------------- Kleddamag transport (data only)
def kleddamag_design(T, D, mode='split'):
    raw = open(KCERT, 'rb').read()
    assert hashlib.sha256(raw).hexdigest() == KSHA
    cert = json.loads(raw)
    DK = cert['coordinate_denominator']
    LK = Fr(cert['L'])
    AK = Fr(cert['A'])
    TK = LK / AK                        # Kleddamag container side in unit-parent coordinates
    T = Fr(T)
    d = T - TK
    half = TK / 2

    def f(x):                           # 'split': keep distance to the nearest wall
        if mode == 'split':
            if x < half:
                return x
            if x > half:
                return x + d
            return T / 2
        if mode == 'scale':
            return x * T / TK
        raise ValueError(mode)
    LDK = (LK * DK).numerator
    reps = []
    orig_sites = []
    for (x, y, w) in cert['point_orbits']:
        imgs = sorted(set(d4_int(x, y, LDK)))
        orig_sites.extend(imgs)
        reps.append((round_half_even(f(Fr(x, DK) / AK), D), round_half_even(f(Fr(y, DK) / AK), D)))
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
    des = Design(T, D, reps, images)
    # transported site order must equal the original order (monotone equivariant map)
    N = des.N
    for i, (X, Y) in enumerate(orig_sites):
        xs = round_half_even(f(Fr(X, DK) / AK), D)
        ys = round_half_even(f(Fr(Y, DK) / AK), D)
        assert des.sites[i] == (xs, ys), ('site order changed by transport', i)
    weights = np.array([e['weight'] for e in cert['threshold_orbits']], np.int64)
    return des, weights


def extend(des, new_point_reps=(), new_rules=()):
    """New design = des + single-site orbits at new_point_reps (integer reps over des.D) + rule orbits.
    new_rules: list of (pts [(X,Y) ints], kind, coeff, k, winsets) -- one orbit per rule (all D4 images)."""
    N = des.N
    reps = list(des.orbit_reps)
    look = {p: i for i, p in enumerate(des.sites)}
    sites = list(des.sites)

    def ensure(p):
        if p in look:
            return
        orb = sorted(set(d4_int(p[0], p[1], N)))
        reps.append(orb[0])
        for q in orb:
            look[q] = len(sites); sites.append(q)
    images = list(des.images)
    o0 = max(des.orbit_ids) + 1
    added = 0
    for (x, y) in new_point_reps:
        p = (int(x), int(y))
        if p in look:
            continue
        ensure(p)
        for q in sorted(set(d4_int(p[0], p[1], N))):
            images.append((o0 + added, (look[q],), 'thr', (1,), 1, ()))
        added += 1
    for (pts, kind, coeff, k, winsets) in new_rules:
        pts = [(int(a), int(b)) for (a, b) in pts]
        if len(set(pts)) < len(pts):
            continue
        for p in pts:
            ensure(p)
        seen = set()
        for g in range(8):
            gp = tuple(d4_int(x, y, N)[g] for (x, y) in pts)
            key = frozenset(zip(gp, coeff)) if kind == 'thr' else frozenset(frozenset(gp[j] for j in W) for W in winsets)
            if key in seen:
                continue
            seen.add(key)
            images.append((o0 + added, tuple(look[q] for q in gp), kind, tuple(coeff), k, tuple(tuple(W) for W in winsets)))
        added += 1
    return Design(des.T, des.D, reps, images), added
