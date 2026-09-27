# charge_engine.py -- exact frozen-weight charge engine for S2 (d)  (own code, S8, 26.09.2026)
#
# Data: Kleddamag/17-squares-certified-bound v1.1.0 sites, rules and integer weights
#   (MIT licence, Copyright (c) 2026 Kleddamag and contributors; see ../data/KLEDDAMAG_LICENSE).
#
# API
#   bundle = load_bundle()                       # parse + verify the certificate data once
#   res = min_charge(bundle, T, intervals=None, angle_range_deg=None, box=None)
#
#   T                : target side (Fraction/str/int).  Parents have side A_T = L/T in [0,L]^2, L = 4613/1000.
#   intervals        : list of interval indices (0..2047) of the certificate's half-angle chain; or
#   angle_range_deg  : (lo, hi) -> all intervals whose orientation range meets [lo, hi] (degrees, 0..45)
#   box              : (x0, x1, y0, y1) rationals in container coordinates; the centre region is the
#                      envelope [r_I(T), L - r_I(T)]^2 intersected with the box.
#   returns dict(per_interval={idx: exact integer minimum or None if region has empty interior},
#                Gamma=min over the selected intervals, argmin_interval, M, ratio=17*Gamma/M)
#
# Semantics (exact): for interval I = [a,b] (half-angle u = tan(theta/2)) with midpoint t, the core is
# the closed square of side B_I(T) = (A_T - 10^-11)/gmax_I and orientation theta(t), concentric with the
# parent; gmax_I = max_{u in {a,b}} (cos d + |sin d|), d = theta(t) - theta(u).  For every parent with
# orientation in [theta(a), theta(b)] this core lies strictly inside the parent (checked: A_T - B gmax > 0,
# |d| <= pi/4 at both ends).  The value is  min over centres c in the closed region of
#      F(c) = sum_images w * f_image(sites in core(c))
# computed exactly (Moebius rectangles + exact rank arithmetic + sweep; see engine_a.py).
# FROZEN WEIGHTS: sites and weights are those of v1.1.0, tuned for T = 232001/50000; values at other T
# are exact for these weights but are NOT bounds on what re-optimised weights could do.
import os, sys, math
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cert_a import load, expand_sites, parse_rules, budget_and_d4, interval_rows, CERT_SHA
from engine_a import Engine, envelope_poly

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_bundle(path=None):
    path = path or os.path.join(HERE, 'data', 'certificate.json')
    cert, sha = load(path, CERT_SHA)
    S = expand_sites(cert)
    images = parse_rules(cert, S)
    bud = budget_and_d4(cert, S, images)
    assert bud['M'] == cert['budget_units']
    return dict(cert=cert, S=S, images=images, M=bud['M'], eng=Engine(S, images), L=Fr(cert['L']), rows_cache={})


def _rows(bundle, T):
    T = Fr(T)
    if T not in bundle['rows_cache']:
        bundle['rows_cache'][T] = interval_rows(bundle['cert'], A=bundle['L'] / T, recompute_B=True)
    return bundle['rows_cache'][T]


def min_charge(bundle, T, intervals=None, angle_range_deg=None, box=None):
    rows = _rows(bundle, T)
    if intervals is None:
        if angle_range_deg is None:
            intervals = list(range(len(rows)))
        else:
            lo, hi = angle_range_deg
            intervals = [r['idx'] for r in rows
                         if math.degrees(2 * math.atan(float(r['b']))) >= lo and math.degrees(2 * math.atan(float(r['a']))) <= hi]
    L = bundle['L']
    per = {}
    for k in intervals:
        r = rows[k]
        poly = envelope_poly(r['r'], L, box=None if box is None else tuple(Fr(v) for v in box))
        if poly is None:
            per[k] = None
            continue
        m, info = bundle['eng'].min_over_polys(r['t'], r['B'], [poly])
        per[k] = m[0]
    vals = [(v, k) for k, v in per.items() if v is not None]
    G = min(vals) if vals else (None, None)
    return dict(per_interval=per, Gamma=G[0], argmin_interval=G[1], M=bundle['M'],
                ratio=None if G[0] is None else 17 * G[0] / bundle['M'])
