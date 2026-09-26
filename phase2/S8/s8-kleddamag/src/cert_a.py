# cert_a.py -- PATH A of the S8 independent re-check of the Kleddamag v1.1.0 certificate
#              (s17 > 232001/50000).  Parser, budget, D4 closure, interval geometry.
#
# Data source: Kleddamag/17-squares-certified-bound v1.1.0 (commit 13821dd), MIT licence,
#   Copyright (c) 2026 Kleddamag and contributors (licence text: ../data/KLEDDAMAG_LICENSE).
# This file is our own implementation written from the mathematics (METHOD.md/PROOF.md).
# The authors' code was not executed, imported or copied; it was read only to learn the
# data conventions (site indexing, winning-mask semantics, receipt fields).
#
# Conventions used (from the certificate format):
#  * point_orbits: [x, y, w] integers over coordinate_denominator D, 0 <= x,y <= L*D.  Each orbit
#    is expanded into its distinct D4 images (symmetries of [0, L*D]^2), sorted lexicographically,
#    and appended; the global position in this list is the site index used by the rules.
#  * threshold_orbits: 'sets' = list of images (each a list of site indices), 'weight' w >= 0,
#    'threshold' k, optional 'coefficients' a_j (per image position), optional 'winning_masks'
#    (bitmasks over image positions).  Semantics of an image with captured site set X:
#       mask rule:        f(X) = 1  iff some listed winning subset is contained in X   (budget 1)
#       coefficient rule: f(X) = 1  iff sum_{j: site_j in X} a_j >= k                 (budget floor(sum a / k))
from fractions import Fraction as Fr
from collections import Counter
import json, hashlib

L_EXPECTED = Fr(4613, 1000)
CERT_SHA = '5f4f0988acc23b738bdf29ee855b9827cda10fce0e12a7b3a78e6923cc5f8dda'


class CertError(Exception):
    pass


def need(cond, msg):
    if not cond:
        raise CertError(msg)


def load(path, expect_sha=None):
    raw = open(path, 'rb').read()
    sha = hashlib.sha256(raw).hexdigest()
    if expect_sha is not None:
        need(sha == expect_sha, 'certificate sha256 mismatch: ' + sha)
    return json.loads(raw), sha


def d4_images(x, y, LD):
    """The 8 symmetries of the square [0,LD]^2 applied to the integer point (x,y)."""
    return [(x, y), (LD - x, y), (x, LD - y), (LD - x, LD - y),
            (y, x), (LD - y, x), (y, LD - x), (LD - y, LD - x)]


def expand_sites(cert):
    D = cert['coordinate_denominator']
    need(type(D) is int and D > 0, 'bad coordinate denominator')
    L = Fr(cert['L'])
    need(L == L_EXPECTED, 'unexpected container side')
    LDf = L * D
    need(LDf.denominator == 1, 'L*D not integral')
    LD = LDf.numerator
    pts, pw, orb = [], [], []
    for oi, row in enumerate(cert['point_orbits']):
        need(isinstance(row, list) and len(row) == 3, 'bad point orbit row')
        x, y, w = row
        need(all(type(z) is int for z in (x, y, w)), 'non-integer point data')
        need(0 <= x <= LD and 0 <= y <= LD and w >= 0, 'point outside container / negative weight')
        for p in sorted(set(d4_images(x, y, LD))):
            pts.append(p)
            pw.append(w)
            orb.append(oi)
    need(len(set(pts)) == len(pts), 'duplicate site')
    return dict(D=D, LD=LD, L=L, pts=pts, pw=pw, orbit_of_site=orb)


def parse_rules(cert, S):
    """Return list of image records and per-orbit info.  Each image record:
       (orbit, sites tuple, kind, coeff tuple, k, winsets tuple-of-frozensets-of-positions, weight)"""
    npts = len(S['pts'])
    images = []
    for oi, e in enumerate(cert['threshold_orbits']):
        need(isinstance(e, dict), 'bad threshold orbit')
        need(set(e.keys()) <= {'sets', 'threshold', 'weight', 'coefficients', 'winning_masks'}, 'unknown key')
        sets, k, w = e['sets'], e['threshold'], e['weight']
        need(type(w) is int and w >= 0, 'bad weight')
        need(type(k) is int and k >= 1, 'bad threshold')
        need(isinstance(sets, list) and len(sets) >= 1, 'empty orbit')
        n = len(sets[0])
        need(n >= 1, 'empty image')
        has_c, has_m = 'coefficients' in e, 'winning_masks' in e
        need(not (has_c and has_m), 'both coefficients and masks')
        coeff = tuple(e['coefficients']) if has_c else tuple([1] * n)
        need(len(coeff) == n and all(type(a) is int and a > 0 for a in coeff), 'bad coefficients')
        if has_m:
            masks = e['winning_masks']
            need(isinstance(masks, list) and len(masks) >= 1, 'bad masks')
            need(all(type(m) is int and 0 < m < (1 << n) for m in masks), 'mask out of range')
            need(len(set(masks)) == len(masks), 'duplicate mask')
            winsets = tuple(frozenset(j for j in range(n) if m >> j & 1) for m in masks)
            kind = 'win'
        else:
            winsets = ()
            kind = 'thr'
        for img in sets:
            need(isinstance(img, list) and len(img) == n, 'image size mismatch')
            need(all(type(i) is int and 0 <= i < npts for i in img), 'site index out of range')
            need(len(set(img)) == n, 'repeated site inside image')
            images.append((oi, tuple(img), kind, coeff, k, winsets, w))
    return images


def image_budget(rec):
    oi, sites, kind, coeff, k, winsets, w = rec
    if kind == 'win':
        return 1
    return sum(coeff) // k


def winning_sets_intersect(rec):
    """True iff all listed winning subsets (as SITE sets) pairwise intersect."""
    oi, sites, kind, coeff, k, winsets, w = rec
    ss = [frozenset(sites[j] for j in W) for W in winsets]
    for i in range(len(ss)):
        for j in range(i, len(ss)):
            if not (ss[i] & ss[j]):
                return False
    return True


def canonical(rec):
    oi, sites, kind, coeff, k, winsets, w = rec
    if kind == 'win':
        return ('win', frozenset(frozenset(sites[j] for j in W) for W in winsets), w)
    return ('thr', k, frozenset(zip(sites, coeff)), w)


def site_maps(S):
    """For each of the 8 D4 symmetries, the permutation of site indices it induces."""
    LD = S['LD']
    look = {p: i for i, p in enumerate(S['pts'])}
    perms = []
    for g in range(8):
        perm = []
        for (x, y) in S['pts']:
            q = d4_images(x, y, LD)[g]
            need(q in look, 'site set not D4-closed')
            perm.append(look[q])
        perms.append(perm)
    return perms


def apply_perm(canon, perm):
    if canon[0] == 'win':
        return ('win', frozenset(frozenset(perm[s] for s in W) for W in canon[1]), canon[2])
    return ('thr', canon[1], frozenset((perm[s], a) for (s, a) in canon[2]), canon[3])


def budget_and_d4(cert, S, images):
    """Budget M from the actual data, winning-set intersection, D4 closure per orbit."""
    perms = site_maps(S)
    # site weights must be D4 invariant too (point weights)
    for g in range(8):
        for i, j in enumerate(perms[g]):
            need(S['pw'][i] == S['pw'][j], 'point weight not D4 invariant')
    M_points = sum(S['pw'])
    M_rules = 0
    by_orbit = {}
    for rec in images:
        by_orbit.setdefault(rec[0], []).append(rec)
    n_win_checked = 0
    orbit_sizes = Counter()
    exact_single_orbit = 0
    for oi, recs in by_orbit.items():
        for rec in recs:
            if rec[2] == 'win':
                need(winning_sets_intersect(rec), 'winning subsets not pairwise intersecting (orbit %d)' % oi)
                n_win_checked += 1
            M_rules += rec[6] * image_budget(rec)
        canon = Counter(canonical(r) for r in recs)
        for g in range(8):
            moved = Counter()
            for c, mult in canon.items():
                moved[apply_perm(c, perms[g])] += mult
            need(moved == canon, 'orbit %d not D4-closed (symmetry %d)' % (oi, g))
        img0 = canonical(recs[0])
        orbit_set = set(apply_perm(img0, perms[g]) for g in range(8))
        if orbit_set == set(canon.keys()) and all(v == 1 for v in canon.values()):
            exact_single_orbit += 1
        orbit_sizes[len(recs)] += 1
    return dict(M=M_points + M_rules, M_points=M_points, M_rules=M_rules,
                n_images=len(images), n_orbits=len(by_orbit), n_win_images_checked=n_win_checked,
                orbit_size_hist=dict(orbit_sizes), orbits_exact_single_D4_orbit=exact_single_orbit)


def trig(u):
    return (1 - u * u) / (1 + u * u), 2 * u / (1 + u * u)


def interval_rows(cert, A=None, eps=Fr(1, 10 ** 11), recompute_B=False):
    """Check the interval chain and compute per interval (a,b,t,B,r,margin).
    If recompute_B: B := (A - eps)/gmax (frozen-weight cores for another target)."""
    L = Fr(cert['L'])
    Acert = Fr(cert['A'])
    if A is None:
        A = Acert
    need(0 < A < L, 'bad parent side')
    cursor = Fr(0)
    rows = []
    for idx, e in enumerate(cert['entries']):
        need(isinstance(e, list) and len(e) == 4, 'bad entry')
        a, b, t, Bc = map(Fr, e)
        need(a == cursor, 'interval chain gap/overlap at %d' % idx)
        need(0 <= a < b < 1, 'bad interval endpoints')
        need(0 < t < 1 and Bc > 0, 'bad t/B')
        ct, st = trig(t)
        g = []
        for u in (a, b):
            cu, su = trig(u)
            dot = ct * cu + st * su          # cos(theta_t - theta_u)
            cross = abs(ct * su - st * cu)   # |sin(theta_u - theta_t)|
            need(dot > 0 and dot >= cross, 'angular span exceeds pi/4 at %d' % idx)
            g.append(dot + cross)
        gmax = max(g)
        B = (A - eps) / gmax if recompute_B else Bc
        margin = A - B * gmax
        need(margin > 0, 'core not strictly inside parent at %d' % idx)
        f = [sum(trig(u)) for u in (a, b)]
        r = A * min(f) / 2
        need(0 < r < L / 2, 'bad envelope')
        rows.append(dict(idx=idx, a=a, b=b, t=t, B=B, Bcert=Bc, r=r, margin=margin, gmax=gmax,
                         t_is_mid=(t == (a + b) / 2), B_is_formula=(Bc == (Acert - eps) / gmax)))
        cursor = b
    need(cursor * cursor + 2 * cursor - 1 > 0, 'chain does not reach sqrt(2)-1')
    return rows
