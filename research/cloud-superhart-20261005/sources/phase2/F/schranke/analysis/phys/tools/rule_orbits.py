"""Exakte Regel-Bahnen (Kleddamag-Typen) für die Regel-Spaltengenerierung (F/schranke, 01.10.2026).

Eine Regel ist dict(sites=[(x, y), ...] in T-Einheiten, kind='mask', masks=(m1, ...)) – Intersecting-Regel, Budget 1 –
oder dict(sites=..., kind='thr', k=k, coeffs=(a1 >= a2 >= ...)) – gewichtete Schwelle, Budget floor(sum a / k).
Die Sites werden auf das native Gitter 1/D des 4,66001-Zertifikats gerundet (wie tbnb_cg.new_orbits); die Bahn sind
die verschiedenen D4-Bilder in der Reihenfolge und Kanonform von exact_general.expand.  Jede Bahn wird mit
Kleddamags expand() an einem synthetischen Mini-Zertifikat exakt geprüft (vollständige Bahn, verschiedene Sites,
schneidende Masken, absteigende ganzzahlige Koeffizienten, Budget).  Vorhandene Sites werden wiederverwendet.
"""
import os, sys
from fractions import Fraction as F
from math import lcm
import numpy as np

KSRC = os.environ['KLEDDAMAG_SRC']
if KSRC not in sys.path:
    sys.path.insert(0, KSRC)
T = F(4675530093604551, 10 ** 15)
LNAT = F(4613, 1000)
A = LNAT / T
D = 10 ** 10
LD = int(LNAT * D)
MAPS = [(sw, sx, sy) for sw in (False, True) for sx in (False, True) for sy in (False, True)]   # Reihenfolge wie expand


def native(x, y):
    return round(F(x) * A * D), round(F(y) * A * D)


def t_units(X, Y):
    return float(F(X, D) / A), float(F(Y, D) / A)


def apply(m, X, Y):
    sw, sx, sy = m
    if sw:
        X, Y = Y, X
    if sx:
        X = LD - X
    if sy:
        Y = LD - Y
    return X, Y


def d4_points(X, Y):
    return sorted({(a, b) for u, v in [(X, Y), (Y, X)] for a in (u, LD - u) for b in (v, LD - v)})


def budget_of(rule):
    if rule['kind'] == 'mask':
        return 1
    return sum(rule['coeffs']) // rule['k']


def check_rule_shape(rule):
    n = len(rule['sites'])
    assert 2 <= n <= 6, 'Sites je Regel'
    if rule['kind'] == 'mask':
        ms = tuple(int(m) for m in rule['masks'])
        assert ms and len(set(ms)) == len(ms) and all(0 < m < 2 ** n for m in ms), 'Masken'
        assert all(a & b for a in ms for b in ms), 'Masken schneiden sich nicht paarweise'
    else:
        co = tuple(int(c) for c in rule['coeffs'])
        assert len(co) == n and all(c > 0 for c in co) and list(co) == sorted(co, reverse=True), 'Koeffizienten'
        assert 1 <= int(rule['k']) <= sum(co), 'Schwelle'


def orbit_images(rule):
    """native Site-Tupel aller verschiedenen D4-Bilder (Kanonform wie expand) oder None bei Kollision."""
    check_rule_shape(rule)
    pts = [native(x, y) for x, y in rule['sites']]
    if len(set(pts)) != len(pts):
        return None
    ims = []; seen = set()
    for m in MAPS:
        im = [apply(m, X, Y) for X, Y in pts]
        if rule['kind'] == 'mask':
            key = tuple(im)
        else:
            co = rule['coeffs']
            key = tuple(v for _, v in sorted(zip(co, im), key=lambda z: (-z[0], z[1])))
        if key not in seen:
            seen.add(key); ims.append(key)
    return ims


class SiteRegistry:
    """globale Site-Liste (native Koordinaten) eines Orbitsystems; neue Sites werden hinten angehängt."""

    def __init__(self, native_sites):
        self.pts = list(native_sites)
        self.idx = {p: i for i, p in enumerate(self.pts)}
        self.n0 = len(self.pts)

    def get(self, p):
        i = self.idx.get(p)
        if i is None:
            i = len(self.pts); self.pts.append(p); self.idx[p] = i
        return i

    def new_xy(self):
        return np.array([t_units(X, Y) for X, Y in self.pts[self.n0:]], float).reshape(-1, 2)


def to_orbit(rule, reg):
    """kopt-OrbitSystem-Bahn (dict) für die Regel; Sites über reg (vorhandene wiederverwendet)."""
    ims = orbit_images(rule)
    if ims is None:
        return None
    # jede Site-Bahn muss vollständig vorhanden sein (Zertifikat: Sites sind Bilder von Punkt-Bahnen)
    for im in ims:
        for p in im:
            for q in d4_points(*p):
                reg.get(q)
    images = [tuple(reg.get(p) for p in im) for im in ims]
    if rule['kind'] == 'mask':
        n = len(rule['sites'])
        return dict(kind='thr', images=images, k=1, coeffs=(1,) * n, masks=tuple(int(m) for m in rule['masks']), budget=1,
                    extra=True, rule=rule, native=ims)
    return dict(kind='thr', images=images, k=int(rule['k']), coeffs=tuple(int(c) for c in rule['coeffs']), masks=(),
                budget=budget_of(rule), extra=True, rule=rule, native=ims)


def validate_with_expand(orbits):
    """exakte Prüfung der Regel-Bahnen mit Kleddamags expand() an einem synthetischen Mini-Zertifikat."""
    from exact_general import expand
    reps = []; seen = set()
    for ob in orbits:
        for im in ob['native']:
            for p in im:
                orb = tuple(d4_points(*p))
                if orb not in seen:
                    seen.add(orb); reps.append(orb[0])
    # Site-Indizes so, wie expand sie aufbaut
    points = []
    for X, Y in reps:
        points += d4_points(X, Y)
    look = {p: i for i, p in enumerate(points)}
    thr = []; budget = 0
    for ob in orbits:
        r = ob['rule']
        sets = [[look[p] for p in im] for im in ob['native']]
        if not ob['masks']:
            # Kanonform von expand: Sites nach (-Koeffizient, Site-Index) sortiert
            co = list(ob['coeffs'])
            sets = [[v for _, v in sorted(zip(co, s_), key=lambda z: (-z[0], z[1]))] for s_ in sets]
        e = dict(sets=sets, threshold=int(ob['k']), weight=1)
        if ob['masks']:
            e['winning_masks'] = list(ob['masks']); e['threshold'] = 1
        else:
            e['coefficients'] = list(ob['coeffs'])
        thr.append(e); budget += len(sets) * ob['budget']
    cert = dict(L='4613/1000', coordinate_denominator=D, point_orbits=[[X, Y, 0] for X, Y in reps], threshold_orbits=thr,
                budget_units=budget)
    expand(cert)        # ValueError bei jedem Verstoß
    return budget


# ---- native Specs (exakt speicherbar): dict(native=[(X, Y), ...], kind='mask'|'thr', k, coeffs, masks) ----
def spec_from_float(rule):
    """float-Regel (sites in T-Einheiten) -> nativer Spec; None bei doppelten Sites nach Rundung."""
    pts = [native(x, y) for x, y in rule['sites']]
    if len(set(pts)) != len(pts):
        return None
    spec = dict(native=pts, kind=rule['kind'])
    if rule['kind'] == 'mask':
        spec['masks'] = tuple(int(m) for m in rule['masks']); spec['k'] = 1; spec['coeffs'] = (1,) * len(pts)
    else:
        spec['k'] = int(rule['k']); spec['coeffs'] = tuple(int(c) for c in rule['coeffs']); spec['masks'] = ()
    for key in ('mass', 'mass0'):
        if key in rule:
            spec[key] = rule[key]
    return spec


def to_orbit_native(spec, reg):
    """wie to_orbit, aber aus nativen Sites."""
    rule = dict(kind=spec['kind'], sites=[t_units(X, Y) for X, Y in spec['native']])
    if spec['kind'] == 'mask':
        rule['masks'] = spec['masks']
    else:
        rule['k'] = spec['k']; rule['coeffs'] = spec['coeffs']
    check_rule_shape(rule)
    pts = [tuple(p) for p in spec['native']]
    ims = []; seen = set()
    for m in MAPS:
        im = [apply(m, X, Y) for X, Y in pts]
        key = tuple(im) if spec['kind'] == 'mask' else tuple(v for _, v in sorted(zip(spec['coeffs'], im), key=lambda z: (-z[0], z[1])))
        if key not in seen:
            seen.add(key); ims.append(key)
    for im in ims:
        for p in im:
            for q in d4_points(*p):
                reg.get(q)
    images = [tuple(reg.get(p) for p in im) for im in ims]
    if spec['kind'] == 'mask':
        return dict(kind='thr', images=images, k=1, coeffs=(1,) * len(pts), masks=tuple(spec['masks']), budget=1,
                    extra=True, rule=rule, native=ims, spec=spec)
    return dict(kind='thr', images=images, k=int(spec['k']), coeffs=tuple(spec['coeffs']), masks=(),
                budget=sum(spec['coeffs']) // int(spec['k']), extra=True, rule=rule, native=ims, spec=spec)


def canon_key(spec):
    """D4-Kanon eines Specs (für Deduplizierung): kleinste Bildform über alle 8 Abbildungen."""
    pts = [tuple(p) for p in spec['native']]
    keys = []
    for m in MAPS:
        im = [apply(m, X, Y) for X, Y in pts]
        if spec['kind'] == 'mask':
            keys.append(('m', tuple(spec['masks']), tuple(im)))
        else:
            keys.append(('t', spec['k'], tuple(sorted(zip([-c for c in spec['coeffs']], im)))))
    return min(keys)
