# certio.py -- export a class-conditioned charging certificate in (extended) Kleddamag v1.1.0 format.
# Unit-parent coordinates: container [0,L]^2 with L = T, parent side A = 1.
import json, hashlib
from fractions import Fraction as Fr
from design import d4_images


def orbit_groups(des):
    """split the flat site list into consecutive sorted D4 orbits; returns list of (start, size)."""
    L = des.Lc
    groups = []
    i = 0
    n = len(des.sites)
    while i < n:
        imgs = sorted(set(d4_images(des.sites[i][0], des.sites[i][1], L)))
        k = len(imgs)
        assert des.sites[i:i + k] == imgs, 'site list is not a concatenation of sorted D4 orbits at %d' % i
        groups.append((i, k))
        i += k
    return groups


def export(des, w_int, rows, class_info, path, note=''):
    D = des.D
    LD = des.Lc * D
    assert LD.denominator == 1
    groups = orbit_groups(des)
    point_orbits = []
    for (s, k) in groups:
        x, y = des.sites[s]
        X, Y = x * D, y * D
        assert X.denominator == 1 and Y.denominator == 1
        point_orbits.append([X.numerator, Y.numerator, 0])
    thr = []
    M = 0
    for oi, lst in zip(des.orbit_ids, des.orbit_images):
        w = int(w_int[des.orbit_index[oi]])
        if w == 0:
            continue
        im0 = des.images[lst[0]]
        kind, coeff, k, winsets = im0[2], im0[3], im0[4], im0[5]
        e = dict(sets=[list(des.images[i][1]) for i in lst], threshold=k, weight=w)
        if kind == 'win':
            e['winning_masks'] = [sum(1 << j for j in W) for W in winsets]
        elif any(c != 1 for c in coeff):
            e['coefficients'] = list(coeff)
        for i in lst:
            assert des.images[i][2:] == im0[2:], 'mixed rule shapes in one orbit'
        thr.append(e)
        b = 1 if kind == 'win' else sum(coeff) // k
        M += w * b * len(lst)
    entries = [[str(r['a']), str(r['b']), str(r['t']), str(r['B'])] for r in rows]
    cert = dict(format='g2-class-charge-v1', L=str(des.Lc), A='1', coordinate_denominator=D, weight_denominator=1,
                point_orbits=point_orbits, threshold_orbits=thr, budget_units=M, entries=entries,
                class_split=class_info, note=note,
                attribution='sites/rule shapes partly from Kleddamag/17-squares-certified-bound v1.1.0 (MIT, (c) 2026 Kleddamag and contributors), transported by a D4-equivariant site map; weights re-optimised')
    raw = json.dumps(cert, separators=(',', ':')).encode()
    open(path, 'wb').write(raw)
    return hashlib.sha256(raw).hexdigest(), M
