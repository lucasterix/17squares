"""Standalone exact verifier for CLASS-PROFILE charge certificates.

Setting.  T = certificate['target'].  A packing of 17 closed unit squares with disjoint
interiors in [0, L]^2, L <= T, is scaled about the origin by lambda = T/L >= 1 and every
square is shrunk back to side 1 about its centre: this gives a packing in [0, T]^2 with the
same angles and all centre coordinates multiplied by lambda.  Classes are therefore stated
at side T; at side L the class thresholds scale by L/T.  Finally everything is scaled by
A = (4613/1000)/T to Kleddamag's native container [0, 4613/1000] with parents of side A.

A class k is given by one representative PIECE: a closed centre box (T-units) and a gapless
chain of half-angle intervals [a,b] (core at the midpoint t, side B, strict inside every
parent of the interval, conservative centre envelope).  The certificate's `classes[k]
['coverage']` text states why every placement of the class is D4-equivalent to a placement
in the piece (the charge is D4-invariant, so Gamma_k = min over the piece is a lower bound
for the charge of every square of class k).

F/schranke-Variante (01.10.2026): zusätzlich certificate['extra_threshold_orbits'] = R >= 0 Regel-Bahnen NACH den
Basis-Regeln (gewichtete Schwellen / Intersecting-Regeln im Kleddamag-Format).  Ihre Gültigkeit (vollständige
D4-Bahn, verschiedene vorhandene Sites, absteigende ganzzahlige Koeffizienten, k <= Summe, paarweise schneidende
Gewinnmasken, Budget floor(sum a / k) bzw. 1 je Bild) prüft Kleddamags expand() in main(); check_orbits verlangt das
exakte Basis-Präfix und ganzzahlige Gewichte >= 0.  Sonst unverändert.

Orbit system: Kleddamag's base certificate (SHA-256 pinned) with new nonnegative integer weights: the base point
orbits are an exact PREFIX of certificate['point_orbits'] (same coordinates, same order) and the threshold orbits
equal the base ones; certificate['extra_point_orbits'] = K >= 0 (default 0) further point orbits [X, Y, w] may
follow (column generation, cg-impl): integer native coordinates in the container [0, L*D]^2, the verifier forms
the complete D4 orbit, no site may coincide with a base site or a site of another extra orbit, budget 1 per image.
The budget M is recomputed exactly from all orbits and must equal certificate['budget_units'].

Claim checked: sum_k n_k * Gamma_k > M (budget).  Consequently no packing contains distinct
squares s_1..s_N with n_k of them in class k (for every k): the remaining squares carry
charge >= 0 and the disjoint cores would carry more than the budget allows.

Requires KLEDDAMAG_SRC (Kleddamag commit 57519bb).  Run without -O.
"""
if not __debug__:
    raise SystemExit('Run without -O')
import os, sys, json, hashlib, time
from fractions import Fraction as F
sys.path.insert(0, os.path.join(os.environ['S'], 'code'))
import exact_box as xb
from exact_general import expand
from verify_maxtilt_cert import check_interval, LNAT, BASE_SHA


def class_min(cl, data, A, rden):
    X0, X1, Y0, Y1 = (F(v) for v in cl['box'])
    assert X0 <= X1 and Y0 <= Y1
    box_nat = (A * X0, A * X1, A * Y0, A * Y1)
    cursor = F(cl['chain_start']); gam = None; n = 0
    for (a, b, t, B) in cl['entries']:
        a, b, t, B = F(a), F(b), F(t), F(B)
        assert a == cursor and a < b, 'interval chain'
        H = check_interval(a, b, t, B, A, rden)
        m = xb.min_units(data, t, B, H, box_nat)
        if m is not None:
            gam = m if gam is None else min(gam, m)
        cursor = b; n += 1
    assert cursor == F(cl['chain_end']), 'chain end'
    return gam, n


def _d4(x, y, LD):
    return {(a, b) for u, v in ((x, y), (y, x)) for a in (u, LD - u) for b in (v, LD - v)}


def check_orbits(cert, base):
    """Orbit system of a class-profile certificate against the (hash-checked) base certificate:
    base point orbits = exact prefix (coordinates and order), integer weights >= 0; threshold orbits = base
    (up to integer weights >= 0); K = cert['extra_point_orbits'] (default 0) extra point orbits after the prefix,
    each [X, Y, w] with integers 0 <= X, Y <= L*D, w >= 0, whose complete D4 orbit shares no site with the base
    or another extra orbit; budget recomputed exactly (budget 1 per point image, threshold orbits as expand).
    Returns (K, budget of the extra orbits, recomputed total budget)."""
    nb = len(base['point_orbits'])
    K = cert.get('extra_point_orbits', 0)
    assert type(K) is int and K >= 0, 'extra_point_orbits'
    pts = cert['point_orbits']
    assert len(pts) == nb + K, 'number of point orbits'
    for p, q in zip(pts[:nb], base['point_orbits']):
        assert p[0] == q[0] and p[1] == q[1] and type(p[2]) is int and p[2] >= 0, 'base point orbit prefix'
    R = cert.get('extra_threshold_orbits', 0)
    assert type(R) is int and R >= 0, 'extra_threshold_orbits'
    nbt = len(base['threshold_orbits'])
    assert len(cert['threshold_orbits']) == nbt + R, 'number of threshold orbits'
    for p, q in zip(cert['threshold_orbits'][:nbt], base['threshold_orbits']):
        assert {k: v for k, v in p.items() if k != 'weight'} == {k: v for k, v in q.items() if k != 'weight'}
        assert type(p['weight']) is int and p['weight'] >= 0
    for p in cert['threshold_orbits'][nbt:]:
        assert set(p.keys()) <= {'sets', 'threshold', 'weight', 'coefficients', 'winning_masks'}, 'extra rule keys'
        assert type(p['weight']) is int and p['weight'] >= 0, 'extra rule weight'
    D = base['coordinate_denominator']; LDF = F(base['L']) * D
    assert cert.get('coordinate_denominator', D) == D and F(cert.get('L', base['L'])) == F(base['L']), 'coordinate system'
    assert type(D) is int and D > 0 and LDF.denominator == 1
    LD = int(LDF)
    budget = 0; extra_budget = 0; seen = set()
    for j, p in enumerate(pts):
        assert isinstance(p, list) and len(p) == 3 and all(type(z) is int for z in p), 'point orbit entry %d' % j
        x, y, w = p
        orb = _d4(x, y, LD)
        budget += w * len(orb)
        if j >= nb:
            assert 0 <= x <= LD and 0 <= y <= LD and w >= 0, 'extra point orbit %d outside the container' % (j - nb)
            assert not (orb & seen), 'extra point orbit %d hits an existing site' % (j - nb)
            extra_budget += w * len(orb)
        seen |= orb
    for e in cert['threshold_orbits']:
        rules = e.get('winning_masks', ()); k = e.get('threshold', 2)
        coeff = e.get('coefficients', [1] * len(e['sets'][0]))
        budget += e['weight'] * len(e['sets']) * (1 if rules else sum(coeff) // k)
    assert budget == cert['budget_units'], 'budget recomputation'
    return K, extra_budget, budget


def main(path, base_cert_path, minima_only=False):
    cert = json.load(open(path))
    base_raw = open(base_cert_path, 'rb').read()
    assert hashlib.sha256(base_raw).hexdigest() == BASE_SHA, 'base certificate hash'
    base = json.loads(base_raw)
    T = F(cert['target']); A = LNAT / T
    assert F(cert['A']) == A
    K, extra_budget, _ = check_orbits(cert, base)
    c = dict(base); c['point_orbits'] = cert['point_orbits']; c['threshold_orbits'] = cert['threshold_orbits']
    c['budget_units'] = cert['budget_units']
    data = expand(c)
    M = cert['budget_units']
    t0 = time.time(); gams = []; rows = []
    for cl in cert['classes']:
        full = F(cl['chain_end']) ** 2 + 2 * F(cl['chain_end']) > 1
        g, n = class_min(cl, data, A, cert['r_denominator'])
        gams.append(g); rows.append(dict(name=cl['name'], intervals=n, gamma=g, reaches_45deg=full))
    prof = cert['profile']
    assert len(prof) == len(gams) and all(type(v) is int and v >= 0 for v in prof)
    total = 0
    for nk, g in zip(prof, gams):
        if nk:
            assert g is not None, 'class with positive count but empty region'
            total += nk * g
    ok = total > M
    res = dict(status='PASS_EXACT_CLASS_MINIMA' if minima_only else ('PASS' if ok else 'FAIL'),
               excluded=ok, target=str(T), profile=prof, budget_units=M, classes=rows,
               sum_n_gamma=total, surplus=total - M, seconds=time.time() - t0,
               certificate_sha256=hashlib.sha256(open(path, 'rb').read()).hexdigest())
    if K:
        res.update(extra_point_orbits=K, extra_budget_units=extra_budget)
    res.update(extra_threshold_orbits=cert.get('extra_threshold_orbits', 0))
    print(json.dumps(res, indent=1))
    return True if minima_only else ok


if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1], sys.argv[2], '--minima-only' in sys.argv[3:]) else 1)
