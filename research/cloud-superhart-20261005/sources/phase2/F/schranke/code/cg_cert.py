"""Exact bookkeeping of the node-wise column generation (CG) point orbits of the tied B&B (cg-impl, 30.09.2026).

A CG library entry is lib/<fname(id)>.npy (float64 weights of length NB + K: the NB = 3509 Kleddamag base orbits
in the order of kopt.orbits_from_cert, then the K extra point orbits in LP order) plus lib/<fname(id)>.cg.json:

  {"format": "tbnb-cg-1", "node": id, "nbase": NB, "n_extra": K,
   "coordinate_denominator": D, "L": "4613/1000", "target": str(T), "base_certificate_sha256": ...,
   "orbits": [[[X, Y], ...], ...],   one COMPLETE D4 orbit per extra orbit, native integer coordinates on the
                                      grid 1/D of Kleddamag's certificate (0 <= X, Y <= L*D), sorted, same order
                                      as the weights w[NB:],
   "weights_sha256": sha256(w.tobytes()), "binding_sha256": sha256(w.tobytes() + canonical orbits JSON), ...}

Budget semantics (FRAMEWORK §7, Kleddamag METHOD): a point orbit has budget 1 per physical site (image); disjoint
strict cores capture every site at most once, so any additional point orbit with distinct sites is valid, wherever
its sites lie.  The certificate appends the extra orbits AFTER the base point orbits (the threshold orbits keep their
site indices), one representative [X, Y, weight] each; the verifiers regenerate the full D4 orbit.
"""
import json, hashlib
from fractions import Fraction as F

FORMAT = 'tbnb-cg-1'
LNAT = F(4613, 1000)
BASE_SHA = '280af3d46150ca990917d714d83ee73baf4e6c45a0563090bf35588fb22de6e5'


def d4_orbit(X, Y, LD):
    """sorted distinct D4 images of the native integer point (X, Y) in [0, LD]^2 (as exact_general.expand)"""
    return sorted({(a, b) for u, v in ((X, Y), (Y, X)) for a in (u, LD - u) for b in (v, LD - v)})


def base_geometry(base):
    """(D, LD, set of all base sites, number of base orbits NB) of Kleddamag's certificate dict"""
    D = base['coordinate_denominator']
    LDF = F(base['L']) * D
    assert type(D) is int and D > 0 and LDF.denominator == 1, 'base coordinate scale'
    LD = int(LDF)
    sites = set()
    for x, y, w in base['point_orbits']:
        sites.update(d4_orbit(x, y, LD))
    return D, LD, sites, len(base['point_orbits']) + len(base['threshold_orbits'])


def orbits_json(orbits):
    """canonical JSON of an orbit list (used in the binding hash)"""
    return json.dumps([[[int(a), int(b)] for a, b in orb] for orb in orbits], separators=(',', ':'))


def binding_sha(wbytes, orbits):
    return hashlib.sha256(wbytes + orbits_json(orbits).encode()).hexdigest()


def check_doc(doc, wbytes, nw, base):
    """Exact validation of a CG document against its weight vector (raw float64 bytes, length nw) and the base
    certificate dict.  Returns the orbit representatives (X, Y) (smallest image of each orbit) in weight order.
    AssertionError on: wrong format / base / coordinate system, length or hash mismatch with the weights,
    non-integer or out-of-container coordinates, an orbit that is not a complete sorted D4 orbit (image missing,
    moved or duplicated), an orbit site that coincides with a base site or with a site of another extra orbit."""
    D, LD, base_sites, nb = base_geometry(base)
    assert doc.get('format') == FORMAT, 'cg: format'
    assert doc.get('base_certificate_sha256') == BASE_SHA, 'cg: base certificate'
    assert doc['nbase'] == nb, 'cg: number of base orbits'
    assert doc['coordinate_denominator'] == D and F(doc['L']) == F(base['L']), 'cg: coordinate system'
    orbs = doc['orbits']
    K = len(orbs)
    assert doc['n_extra'] == K and K >= 1 and nw == nb + K, 'cg: weight vector length / orbit count'
    assert doc['weights_sha256'] == hashlib.sha256(wbytes).hexdigest(), 'cg: the weights do not belong to this cg file'
    assert doc['binding_sha256'] == binding_sha(wbytes, orbs), 'cg: binding hash (orbits changed)'
    seen = set(base_sites)
    reps = []
    for j, orb in enumerate(orbs):
        assert isinstance(orb, list) and orb, 'cg: orbit %d empty' % j
        pts = []
        for pnt in orb:
            assert isinstance(pnt, list) and len(pnt) == 2 and all(type(z) is int for z in pnt), \
                'cg: orbit %d: integer coordinates' % j
            X, Y = pnt
            assert 0 <= X <= LD and 0 <= Y <= LD, 'cg: orbit %d outside the container' % j
            pts.append((X, Y))
        assert pts == d4_orbit(pts[0][0], pts[0][1], LD), 'cg: orbit %d is not a complete sorted D4 orbit' % j
        assert not (set(pts) & seen), 'cg: orbit %d hits an existing site' % j
        seen.update(pts)
        reps.append(pts[0])
    return reps
