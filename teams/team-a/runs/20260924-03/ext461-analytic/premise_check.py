#!/usr/bin/env python3
"""ext461-analytic: independent exact check of the NON-SWEEP premises of EXT461.

Written by ext461-analytic (Team A, run 20260924-03) from its own derivation.
It imports nothing from the producer repository and uses only the standard
library with fractions.Fraction / exact integers (no floats in any decision).

Checked (all exact):
  P1  certificate identity (sha256) and scalar data (L, A, bound = L/A);
  P2  D4 orbit expansion of point sites, pairwise-distinct sites, weights >= 0,
      counts of orbits/sites/positive sites;
  P3  threshold triples: three distinct sites each, every listed orbit equals the
      D4 image set of its first triple, weights >= 0;
  P4  budgets: point, triple and total budget; 17*Gamma - M > 0;
  P5  angle catalogue: a_0 = 0, contiguity a_{k+1} = b_k, 0 <= a < b < 1,
      last b > sqrt(2)-1 (b^2+2b-1 > 0);
  P6  strict core containment for EVERY u in [a,b] (not only endpoints):
      sign-split exact quadratic minimisation, see containment_row();
  P7  legal centre domain: r = (A/2) min(f(a), f(b)), f(u) = (1+2u-u^2)/(1+u^2)
      = cos(phi)+sin(phi); proof that f >= min(f(a),f(b)) on [a,b] by concavity
      of q(u) = (1+2u-u^2) - m(1+u^2); 0 < r < L/2.
Replay:
  /opt/homebrew/bin/python3 premise_check.py <path to global-certificate.json>
"""
from fractions import Fraction as Fr
import hashlib, json, sys

SHA = '0288aaac680131aa675adb63ea6a67e3d363fcca6061d4c788301da7c5d69cec'

def die(msg):
    raise SystemExit('FAIL: ' + msg)

def d4_images(x, y, Z):
    """The 8 images of (x,y) under the symmetry group of [0,Z]^2 (integers)."""
    out = set()
    for (u, v) in ((x, y), (y, x)):
        for X in (u, Z - u):
            for Y in (v, Z - v):
                out.add((X, Y))
    return out

def d4_maps(Z):
    """The 8 symmetries as explicit functions (for mapping triples)."""
    maps = []
    for swap in (0, 1):
        for fx in (0, 1):
            for fy in (0, 1):
                def m(p, swap=swap, fx=fx, fy=fy):
                    x, y = p
                    if swap: x, y = y, x
                    if fx: x = Z - x
                    if fy: y = Z - y
                    return (x, y)
                maps.append(m)
    return maps

def qmin_on(c0, c1, c2, lo, hi):
    """Exact minimum of c0 + c1 u + c2 u^2 on the closed interval [lo, hi]."""
    cand = [lo, hi]
    if c2 > 0:
        v = -c1 / (2 * c2)
        if lo < v < hi:
            cand.append(v)
    return min(c0 + c1 * u + c2 * u * u for u in cand)

def containment_row(a, b, t, A, B):
    """Return exact min over u in [a,b] of the containment numerators.

    With alpha = 1+u t, beta = u - t (half-angle tangent of delta = phi - theta
    is beta/alpha), N = alpha^2+beta^2 = (1+u^2)(1+t^2) > 0:
      cos(delta) = (alpha^2 - beta^2)/N,  sin(delta) = 2 alpha beta / N.
    Strict containment of the concentric core (side B, angle theta) in the open
    parent (side A, angle phi) <=> B(|cos d|+|sin d|) < A.
    We require on each piece of [a,b] split at u = t (sign of beta):
      K(u) = alpha^2 - beta^2 > 0              (so |cos d| = cos d), and
      P(u) = A N - B(alpha^2 - beta^2 + 2 s alpha beta) > 0, s = sign(beta).
    Both are quadratics in u with exact rational coefficients.
    """
    # alpha^2 = 1 + 2 t u + t^2 u^2 ; beta^2 = u^2 - 2 t u + t^2 ; alpha*beta = (1+tu)(u-t)
    al2 = (Fr(1), 2 * t, t * t)
    be2 = (t * t, -2 * t, Fr(1))
    ab = (-t, 1 - t * t, t)          # (1+tu)(u-t) = -t + (1 - t^2) u + t u^2
    N = tuple(al2[i] + be2[i] for i in range(3))
    K = tuple(al2[i] - be2[i] for i in range(3))
    pieces = []
    if a < t < b:
        pieces = [(a, t, -1), (t, b, 1)]
    elif t <= a:
        pieces = [(a, b, 1)]
    else:  # b <= t
        pieces = [(a, b, -1)]
    kmin = None; pmin = None
    for lo, hi, s in pieces:
        k = qmin_on(*K, lo, hi)
        P = tuple(A * N[i] - B * (K[i] + 2 * s * ab[i]) for i in range(3))
        p = qmin_on(*P, lo, hi)
        kmin = k if kmin is None else min(kmin, k)
        pmin = p if pmin is None else min(pmin, p)
    return kmin, pmin

def trig(u):
    return (1 - u * u) / (1 + u * u), 2 * u / (1 + u * u)

def main(path):
    raw = open(path, 'rb').read()
    sha = hashlib.sha256(raw).hexdigest()
    if sha != SHA: die('certificate sha256 ' + sha)
    c = json.loads(raw)
    L = Fr(c['L']); A = Fr(c['A']); D = c['coordinate_denominator']; WD = c['weight_denominator']
    if L != Fr(4613, 1000) or A != Fr(99853, 100000): die('L/A')
    if Fr(c['bound']) != L / A or L / A != Fr(461300, 99853): die('bound')
    if not (type(D) is int and D > 0 and (L * D).denominator == 1): die('D')
    Z = int(L * D)
    # P2 sites
    sites = []; w_site = []; orbit_sizes = []; pos_orbits = 0
    for x, y, w in c['point_orbits']:
        if not all(type(z) is int for z in (x, y, w)) or w < 0: die('orbit entry')
        if not (0 <= x <= Z and 0 <= y <= Z): die('site outside container')
        imgs = sorted(d4_images(x, y, Z))
        orbit_sizes.append(len(imgs))
        sites.extend(imgs); w_site.extend([w] * len(imgs))
        if w > 0: pos_orbits += 1
    if len(set(sites)) != len(sites): die('coincident sites across orbits')
    index = {p: i for i, p in enumerate(sites)}
    # P3 triples
    maps = d4_maps(Z)
    triples = []; w_tri = []; pos_tri_orbits = 0
    for grp in c['threshold_orbits']:
        w = grp['weight']
        if type(w) is not int or w < 0: die('triple weight')
        listed = [tuple(tr) for tr in grp['triples']]
        for tr in listed:
            if len(tr) != 3 or len(set(tr)) != 3 or not all(type(i) is int and 0 <= i < len(sites) for i in tr):
                die('triple indices')
        base = [sites[i] for i in listed[0]]
        images = set()
        for m in maps:
            images.add(tuple(sorted(index[m(p)] for p in base)))
        if images != set(tuple(sorted(tr)) for tr in listed) or len(listed) != len(images):
            die('triple orbit not a complete D4 orbit')
        triples.extend(listed); w_tri.extend([w] * len(listed))
        if w > 0: pos_tri_orbits += 1
    # D4 invariance of the weighted site measure and of the weighted triple family
    wmap = dict(zip(sites, w_site))
    for m in maps:
        for p, w in wmap.items():
            if wmap.get(m(p)) != w: die('site weights not D4-invariant')
    tmap = {}
    for tr, w in zip(triples, w_tri):
        key = tuple(sorted(tr)); tmap[key] = tmap.get(key, 0) + w
    for m in maps:
        for key, w in tmap.items():
            img = tuple(sorted(index[m(sites[i])] for i in key))
            if tmap.get(img) != w: die('triple weights not D4-invariant')
    # P4 budgets
    Mp = sum(w_site); Mt = sum(w_tri); M = Mp + Mt; G = c['minimum_units']
    if M != c['budget_units']: die('budget')
    surplus = 17 * G - M
    if surplus <= 0: die('no counting contradiction')
    # P5/P6/P7 catalogue
    cursor = Fr(0); kmin_all = None; pmin_all = None; endpoint_margin = None
    rmin = None; Hmin = None; rows_beyond = 0; tmax = Fr(0)
    for k, row in enumerate(c['entries']):
        a, b, t, B = map(Fr, row)
        if not (a == cursor and 0 <= a < b < 1 and 0 <= t < 1 and 0 < B < A): die('catalogue row %d' % k)
        cursor = b
        kmn, pmn = containment_row(a, b, t, A, B)
        if not (kmn > 0 and pmn > 0): die('strict containment row %d' % k)
        kmin_all = kmn if kmin_all is None else min(kmin_all, kmn)
        pmin_all = pmn if pmin_all is None else min(pmin_all, pmn)
        # endpoint form of the margin (the producer's reported quantity)
        ct, st = trig(t); g = []
        for u in (a, b):
            cu, su = trig(u)
            cd = ct * cu + st * su; sd = cu * st - su * ct
            if not (cd > 0 and cd >= abs(sd)): die('|delta| > pi/4 at endpoint row %d' % k)
            g.append(cd + abs(sd))
        em = A - B * max(g)
        endpoint_margin = em if endpoint_margin is None else min(endpoint_margin, em)
        # P7 legal-centre domain
        f = lambda u: (1 + 2 * u - u * u) / (1 + u * u)
        m = min(f(a), f(b))
        # q(u) = (1+2u-u^2) - m(1+u^2) has leading coeff -(1+m) < 0 (m > 0): concave,
        # so q >= min(q(a), q(b)) >= 0 on [a,b]; q(a), q(b) >= 0 by choice of m.
        if not (m > 0 and (1 + 2 * a - a * a) - m * (1 + a * a) >= 0 and (1 + 2 * b - b * b) - m * (1 + b * b) >= 0):
            die('domain row %d' % k)
        r = A * m / 2
        if not (0 < r < L / 2): die('empty domain row %d' % k)
        H = L / 2 - r
        rmin = r if rmin is None else min(rmin, r)
        Hmin = H if Hmin is None else min(Hmin, H)
        if b * b + 2 * b - 1 > 0: rows_beyond += 1
        tmax = max(tmax, t)
    if not (cursor * cursor + 2 * cursor - 1 > 0): die('angle cover does not reach pi/4')
    out = {
        'status': 'PASS_EXT461_NONSWEEP_PREMISES_ANALYTIC_OWN_CODE',
        'certificate_sha256': sha,
        'L': str(L), 'A': str(A), 'bound_L_over_A': str(L / A),
        'point_orbits': len(c['point_orbits']), 'sites': len(sites),
        'positive_point_orbits': pos_orbits, 'positive_sites': sum(1 for w in w_site if w > 0),
        'orbit_size_histogram': {str(s): orbit_sizes.count(s) for s in sorted(set(orbit_sizes))},
        'threshold_orbits': len(c['threshold_orbits']), 'positive_threshold_orbits': pos_tri_orbits,
        'physical_triples': len(triples),
        'distinct_triples_as_sets': len(tmap),
        'point_budget_units': Mp, 'triple_budget_units': Mt, 'budget_units_M': M,
        'Gamma_units': G, 'surplus_17Gamma_minus_M': surplus, 'weight_denominator': WD,
        'abs_signed_rectangle_weight_bound': Mp + 5 * Mt, 'below_2_53': Mp + 5 * Mt < 2**53,
        'intervals': len(c['entries']), 'last_b': str(cursor),
        'rows_with_b_beyond_sqrt2_minus_1': rows_beyond, 'max_t': str(tmax),
        'min_cos_delta_numerator_K_over_all_u': str(kmin_all),
        'min_containment_numerator_P_over_all_u': str(pmin_all),
        'min_endpoint_margin_A_minus_B_gmax': str(endpoint_margin),
        'min_r': str(rmin), 'min_H_half_side_of_centre_domain': str(Hmin),
    }
    print(json.dumps(out, indent=1))

if __name__ == '__main__':
    main(sys.argv[1])
