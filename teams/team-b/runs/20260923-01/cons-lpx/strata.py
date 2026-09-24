"""Exact rational angle strata for cons-lpx (stdlib only).

A stratum = counts (m0 at 0, m1 at theta1, m2 at theta2, ...), with signed angles in degrees.
Every angle is given by a RATIONAL half-angle tangent t, so cos = (1-t^2)/(1+t^2) and
sin = 2t/(1+t^2) are exact rationals with cos^2+sin^2 = 1 exactly.  Narrow squares: t = 0 exactly.
Usage (library): make_stratum(name, [(count, deg_or_None), ...], max_den) -> dict (JSON-able).
The float angle actually used is recorded as deg_exact (float of 2*atan(t)), with the offset
from the requested degree value (the angle-rationalisation offset)."""
from fractions import Fraction as F
import math


def rational_t(deg, max_den):
    if deg == 0:
        return F(0)
    t = math.tan(math.radians(deg) / 2)
    return F(t).limit_denominator(max_den)


def cos_sin(t):
    t = F(t)
    d = 1 + t * t
    return (1 - t * t) / d, 2 * t / d


def make_stratum(name, parts, max_den=100000):
    classes, cls, counts = [], [], []
    for k, (m, deg) in enumerate(parts):
        t = rational_t(deg or 0, max_den)
        c, s = cos_sin(t)
        de = math.degrees(2 * math.atan(float(t)))
        classes.append({'t': str(t), 'cos': str(c), 'sin': str(s), 'deg_requested': deg or 0.0,
                        'deg_exact_float': de, 'offset_deg': de - (deg or 0.0)})
        cls += [k] * m
        counts.append(m)
    assert len(cls) == 17, counts
    return {'name': name, 'classes': classes, 'cls': cls, 'counts': counts}


def stratum_from_t(name, parts_t):
    """parts_t: [(count, t as Fraction/str)]"""
    classes, cls, counts = [], [], []
    for k, (m, t) in enumerate(parts_t):
        t = F(t)
        c, s = cos_sin(t)
        de = math.degrees(2 * math.atan(float(t)))
        classes.append({'t': str(t), 'cos': str(c), 'sin': str(s), 'deg_requested': de, 'deg_exact_float': de, 'offset_deg': 0.0})
        cls += [k] * m
        counts.append(m)
    assert len(cls) == 17
    return {'name': name, 'classes': classes, 'cls': cls, 'counts': counts}
