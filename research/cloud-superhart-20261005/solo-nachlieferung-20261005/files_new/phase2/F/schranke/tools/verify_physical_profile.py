"""Standalone exact verifier for PHYSICAL-PROFILE charge certificates (F/schranke, 05.10.2026).

Setting as tools/verify_classprofile_rules.py: target T = certificate['target'], native scale A = (4613/1000)/T, parents
of side A in Kleddamag's container [0, 4613/1000]; Kleddamag's base certificate (SHA-256 pinned) is the orbit system:
base point orbits = exact prefix of certificate['point_orbits'] (coordinates [X, Y], same order), K =
certificate['extra_point_orbits'] further point orbits (integer native coordinates, complete D4 orbit, no site shared
with an earlier orbit), threshold orbits = base threshold orbits (same structure) + R = certificate['extra_threshold_orbits']
further rule orbits.  Validity of every orbit (complete D4 orbit, distinct existing sites, descending integer coefficients,
pairwise intersecting winning masks) is checked by Kleddamag's expand().

Differences to the class-profile (tied) verifier (F/superhart/PHYSISCHE_PROFILE_BEWEIS.md §2-§3):
 - weights per IMAGE.  certificate['point_image_weights'][j] lists one nonnegative integer per image of point orbit j, in
   the order of expand (sorted native coordinates); certificate['threshold_image_weights'][e] lists one per set of
   threshold orbit e (order of 'sets').  Every single image of a valid orbit is itself a valid charge rule: a point site
   lies in the core of at most one square (budget 1); a weighted threshold image fires with total at most
   floor(sum a / k) over a packing; an intersecting-mask image at most once.  So any nonnegative weighting is valid and
   the budget is the sum over images of weight x image budget; it is recomputed exactly and must equal
   certificate['budget_units'].
 - a class is a list of PIECES {box: closed centre box in T-units, sign: +1 or -1} with one gapless chain of half-angle
   intervals [a, b] (core at the midpoint t, side B, strict inside every parent of the interval; conservative centre
   envelope), as in the tied verifier.  A square of the class has, in the physical frame of the certificate, its centre in
   the box of some piece and orientation sign(piece) * theta with half-angle tan(theta/2) in the chain.  For sign +1 the
   minimum charge over the piece is Kleddamag's exact sweep; for sign -1 it is the exact sweep of the MIRROR image
   (x -> L - x applied to every site and to the box) at +theta: mirroring maps a core at -theta to a core at +theta and
   preserves coverage of every site.  Gamma_k = minimum over all pieces and chain intervals.
Claim checked: sum_k n_k Gamma_k > budget.  Consequently no packing contains, in this physical frame, distinct squares
with n_k of them in class k: their disjoint cores would carry more charge than the budget allows.  That every packing of
the source node lies in one of its physical profiles after a common D4 isometry is a separate (tree-level) statement.

Requires KLEDDAMAG_SRC (Kleddamag commit 57519bb).  Run without -O.
usage: verify_physical_profile.py CERT.json BASE_CERT.json
"""
if not __debug__:
    raise SystemExit('Run without -O')
import os, sys, json, hashlib, time
from fractions import Fraction as F
sys.path.insert(0, os.path.join(os.environ['S'], 'code'))
sys.path.insert(0, os.environ['KLEDDAMAG_SRC'])
import exact_box as xb
from exact_general import expand
from boolean_rule import expansion
from verify_maxtilt_cert import check_interval, LNAT, BASE_SHA


def _d4(x, y, LD):
    return {(a, b) for u, v in ((x, y), (y, x)) for a in (u, LD - u) for b in (v, LD - v)}


def class_min(cl, data, data_m, A, rden):
    """minimum charge over all pieces and chain intervals of a physical class (None: empty)"""
    pieces = cl['pieces']
    assert isinstance(pieces, list) and pieces, 'pieces'
    gam = None; n = 0
    for pc in pieces:
        X0, X1, Y0, Y1 = (F(v) for v in pc['box'])
        assert X0 <= X1 and Y0 <= Y1, 'box'
        sg = pc['sign']
        assert sg in (1, -1), 'sign'
        if sg == 1:
            dat = data; box_nat = (A * X0, A * X1, A * Y0, A * Y1)
        else:
            dat = data_m; box_nat = (LNAT - A * X1, LNAT - A * X0, A * Y0, A * Y1)
        cursor = F(cl['chain_start'])
        for (a, b, t, B) in cl['entries']:
            a, b, t, B = F(a), F(b), F(t), F(B)
            assert a == cursor and a < b, 'interval chain'
            H = check_interval(a, b, t, B, A, rden)
            m = xb.min_units(dat, t, B, H, box_nat)
            if m is not None:
                gam = m if gam is None else min(gam, m)
            cursor = b; n += 1
        assert cursor == F(cl['chain_end']), 'chain end'
    return gam, n


def main(path, base_cert_path):
    raw = open(path, 'rb').read()
    cert = json.loads(raw)
    assert cert.get('type') == 'physical_profile_v1', 'certificate type'
    base_raw = open(base_cert_path, 'rb').read()
    assert hashlib.sha256(base_raw).hexdigest() == BASE_SHA, 'base certificate hash'
    base = json.loads(base_raw)
    T = F(cert['target']); A = LNAT / T
    assert F(cert['A']) == A, 'A'
    D = base['coordinate_denominator']; LDF = F(base['L']) * D
    assert type(D) is int and D > 0 and LDF.denominator == 1
    LD = int(LDF)
    assert cert.get('coordinate_denominator', D) == D and F(cert.get('L', base['L'])) == F(base['L']), 'coordinate system'
    assert F(base['L']) == LNAT, 'Spiegelachse: L der Basis = LNAT (Audit 06.10.)'
    # --- orbit structure (coordinates only; weights come per image)
    nb = len(base['point_orbits'])
    K = cert.get('extra_point_orbits', 0)
    assert type(K) is int and K >= 0, 'extra_point_orbits'
    pts = cert['point_orbits']
    assert len(pts) == nb + K, 'number of point orbits'
    for p, q in zip(pts[:nb], base['point_orbits']):
        assert p[0] == q[0] and p[1] == q[1], 'base point orbit prefix'
    seen = set()
    for j, p in enumerate(pts):
        x, y = p[0], p[1]
        assert type(x) is int and type(y) is int and 0 <= x <= LD and 0 <= y <= LD, 'point orbit %d' % j
        orb = _d4(x, y, LD)
        assert not (orb & seen), 'point orbit %d hits an earlier site' % j
        seen |= orb
    R = cert.get('extra_threshold_orbits', 0)
    assert type(R) is int and R >= 0, 'extra_threshold_orbits'
    nbt = len(base['threshold_orbits'])
    th = cert['threshold_orbits']
    assert len(th) == nbt + R, 'number of threshold orbits'
    for p, q in zip(th[:nbt], base['threshold_orbits']):
        assert {k: v for k, v in p.items() if k != 'weight'} == {k: v for k, v in q.items() if k != 'weight'}, 'base rule'
    for p in th[nbt:]:
        assert set(p.keys()) <= {'sets', 'threshold', 'weight', 'coefficients', 'winning_masks'}, 'extra rule keys'
    # validity of all orbits by expand() (weights 0, budget 0)
    c = dict(base)
    c['point_orbits'] = [[p[0], p[1], 0] for p in pts]
    c['threshold_orbits'] = [dict({k: v for k, v in e.items() if k != 'weight'}, weight=0) for e in th]
    c['budget_units'] = 0
    points, _, triggers, _, D2 = expand(c)
    assert D2 == D
    # --- per-image weights in the order of expand
    piw = cert['point_image_weights']; tiw = cert['threshold_image_weights']
    assert len(piw) == len(pts) and len(tiw) == len(th), 'image weight lists'
    pw = []; idx = 0
    for j, p in enumerate(pts):
        oo = sorted(_d4(p[0], p[1], LD))
        ws = piw[j]
        assert isinstance(ws, list) and len(ws) == len(oo) and all(type(w) is int and w >= 0 for w in ws), 'point image weights %d' % j
        assert points[idx:idx + len(oo)] == oo, 'image order %d' % j
        pw.extend(ws); idx += len(oo)
    assert idx == len(points)
    tw = []
    for e, entry in enumerate(th):
        ws = tiw[e]
        assert isinstance(ws, list) and len(ws) == len(entry['sets']) and all(type(w) is int and w >= 0 for w in ws), 'rule image weights %d' % e
        tw.extend(ws)
    assert len(tw) == len(triggers)
    budget = sum(pw) + sum((1 if rules else sum(coeff) // k) * w for (tri, k, coeff, rules), w in zip(triggers, tw))
    absolute = sum(pw) + sum(w * sum(abs(a) for _, a in expansion(coeff, k, rules)) for (tri, k, coeff, rules), w in zip(triggers, tw))
    assert budget == cert['budget_units'] and absolute < 2 ** 50, 'budget recomputation / overflow bound'
    data = (points, pw, triggers, tw, D)
    data_m = ([(LD - x, y) for x, y in points], pw, triggers, tw, D)
    # --- classes
    t0 = time.time(); gams = []; rows = []
    for cl in cert['classes']:
        g, n = class_min(cl, data, data_m, A, cert['r_denominator'])
        gams.append(g); rows.append(dict(name=cl['name'], pieces=len(cl['pieces']), intervals=n, gamma=g))
    prof = cert['profile']
    assert len(prof) == len(gams) and all(type(v) is int and v >= 0 for v in prof), 'profile'
    total = 0
    for nk, g in zip(prof, gams):
        if nk:
            assert g is not None, 'class with positive count but empty region'
            total += nk * g
    ok = total > budget
    res = dict(status='PASS' if ok else 'FAIL', type='physical_profile_v1', target=str(T), profile=prof, budget_units=budget,
               classes=rows, sum_n_gamma=total, surplus=total - budget, seconds=round(time.time() - t0, 1),
               extra_point_orbits=K, extra_threshold_orbits=R, certificate_sha256=hashlib.sha256(raw).hexdigest())
    print(json.dumps(res, indent=1))
    return ok


if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1], sys.argv[2]) else 1)
