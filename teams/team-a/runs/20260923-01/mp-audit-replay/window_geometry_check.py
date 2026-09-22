"""Task 3: exact geometry of lem:window (chord formula, windows K_h, both wall bounds).

Exact rational rotations c=(m^2-n^2)/(m^2+n^2), s=2mn/(m^2+n^2).  For every rotation
(both signs, and the quarter-turn-shifted copy) and both line directions (vertical
lines x=X and horizontal lines y=Y), the INTERIOR chord int(Q) cap line is computed by
exact polygon-line intersection:
  * the line meets int(Q) iff X lies strictly between the min and max vertex
    x-coordinates (Q convex, the interior projects onto the open projection interval);
  * in that case line cap int(Q) is the relative interior of line cap Q, whose
    length is max(y) - min(y) of the edge intersection points (all rational).
Checked: the chord formula of the proof, the window K_h for h in {H=1, R, J}
(chord = h at the window endpoints, > h strictly inside for h < 1, >= h for h = 1,
< h just outside), the t = 0 case (supporting lines give interior chord 0), the
identities V - w/2 - ell/2 = V-1+e_h(w) and w/2 + ell/2 = 1 - e_h(w), and both
wall bounds for squares placed against each wall and in the interior (containment
in [0,V]^2 verified at the vertices).  Also the domain statements: for tilts <= delta
(resp. <= beta) the exact values satisfy ell_H(w) >= S, e_H(w) <= E, ell_R(w) >= L_R,
ell_J(w) >= L_J for the certificate rows.

Replay: /opt/homebrew/bin/python3 window_geometry_check.py  -> window_geometry_check.json
"""
import json
import math
from fractions import Fraction as Fr
from math import gcd
from pathlib import Path

import my_kernel as K

HERE = Path(__file__).resolve().parent
V = Fr(11689, 2500)
H1, R, J = Fr(1), V - 4, (V - 3) / 2

# certificate rows (values from certificate.json @4973931, re-derived in replay_mp.py)
ROWS = {
    'MP6a': dict(delta=('1/64', 'rad'), beta='817/100', S=Fr(492128691, 500000000), E=Fr(120161, 10**9),
                 LR=Fr(470945181, 500000000), LJ=Fr(896257547, 10**9)),
    'MP6b': dict(delta=('24/5', 'deg'), beta='817/100', S=Fr(182680391, 200000000), E=Fr(3213671, 10**9),
                 LR=Fr(470945181, 500000000), LJ=Fr(896257547, 10**9)),
    'MP7a': dict(delta=('1/64', 'rad'), beta='391/50', S=Fr(492128691, 500000000), E=Fr(120161, 10**9),
                 LR=Fr(944625337, 10**9), LJ=Fr(900897487, 10**9)),
    'MP7b': dict(delta=('21/4', 'deg'), beta='391/50', S=Fr(45253551, 50000000), E=Fr(3811217, 10**9),
                 LR=Fr(944625337, 10**9), LJ=Fr(900897487, 10**9)),
}


def pythagorean_rotations():
    targets = [0.5, 0.75, 180 / math.pi / 64, 1.5, 2, 3, 4, 4.8, 5, 5.25, 6, 7, 7.82, 8, 8.17, 9, 10, 12.5,
               15, 20, 25, 30, 35, 40, 43, 44.9]
    cands = []
    for m in range(2, 400):
        for n in range(1, m):
            if gcd(m, n) == 1 and (m - n) % 2 == 1:
                cands.append((2 * math.degrees(math.atan2(n, m)), m, n))
    out = []
    for tg in targets:
        best = min(cands, key=lambda z: abs(z[0] - tg))
        # take the nearest from below and from above when available (labelled discovery only)
        below = [z for z in cands if z[0] <= tg]
        above = [z for z in cands if z[0] > tg]
        for z in ([max(below)] if below else []) + ([min(above)] if above else []):
            if 0.5 <= z[0] <= 45 and z not in out:
                out.append(z)
    return out


def square_vertices(px, py, c, s):
    return [(px + c * dx - s * dy, py + s * dx + c * dy) for dx, dy in
            ((Fr(1, 2), Fr(1, 2)), (Fr(-1, 2), Fr(1, 2)), (Fr(-1, 2), Fr(-1, 2)), (Fr(1, 2), Fr(-1, 2)))]


def interior_chord(verts, X, axis=0):
    """Length of int(Q) cap {coord_axis = X}; axis 0: vertical line x=X."""
    o = 1 - axis
    xs = [v[axis] for v in verts]
    if not (min(xs) < X < max(xs)):
        return Fr(0)
    ys = []
    for i in range(4):
        p, q = verts[i], verts[(i + 1) % 4]
        if p[axis] == q[axis]:
            if p[axis] == X:
                ys += [p[o], q[o]]
            continue
        lam = (X - p[axis]) / (q[axis] - p[axis])
        if 0 <= lam <= 1:
            ys.append(p[o] + lam * (q[o] - p[o]))
    return max(ys) - min(ys)


def formula(u, c, s):
    """Chord formula stated in the proof of lem:window, for the unsigned tilt (c >= s >= 0)."""
    u = abs(u)
    w = c + s
    if s == 0:
        return Fr(1) if u < Fr(1, 2) else Fr(0)
    if u <= (c - s) / 2:
        return 1 / c
    if u < w / 2:
        return (w / 2 - u) / (c * s)
    return Fr(0)


def unsigned(c, s):
    c, s = abs(c), abs(s)
    return (c, s) if c >= s else (s, c)


def check_rotation(cs, ss, px, py, tiny):
    res = {'formula': True, 'window': True, 'strict': True, 'outside': True, 'identities': True}
    for axis in (0, 1):
        c, s = unsigned(cs, ss)
        w = c + s
        verts = square_vertices(px, py, cs, ss)
        centre = (px, py)[axis]
        span = [v[axis] for v in verts]
        assert max(span) - min(span) == w  # width in this coordinate direction equals w
        # formula at a grid of offsets including all breakpoints
        offs = [Fr(0), (c - s) / 4, (c - s) / 2, (c - s) / 2 + tiny, (c - s + w) / 4, w / 2 - tiny, w / 2, w / 2 + tiny]
        for h in (H1, R, J):
            offs += [K.ell(h, w) / 2 + d for d in (-tiny, 0, tiny)]
        for u in offs:
            for sg in (1, -1):
                X = centre + sg * u
                if interior_chord(verts, X, axis) != formula(u, c, s):
                    res['formula'] = False
        for h in (H1, R, J):
            half = K.ell(h, w) / 2
            # endpoint value equals h exactly (sloping part) unless t = 0 and h = 1 (then half = 1/2 = w/2)
            for sg in (1, -1):
                at = interior_chord(verts, centre + sg * half, axis)
                inside = [interior_chord(verts, centre + sg * half * k / 7, axis) for k in range(0, 7)]
                inside.append(interior_chord(verts, centre + sg * (half - tiny), axis))
                out = interior_chord(verts, centre + sg * (half + tiny), axis)
                if s == 0:
                    ok_end = at == 0  # t=0: ell_h(1)=1, endpoints are supporting edge lines, interior chord zero
                else:
                    ok_end = at == h
                res['window'] &= ok_end and all(x >= h for x in inside)
                if h < 1:
                    res['strict'] &= all(x > h for x in inside)
                res['outside'] &= out < h
            e = K.e_fn(h, w)
            ell = K.ell(h, w)
            res['identities'] &= (V - w / 2 - ell / 2 == V - 1 + e) and (w / 2 + ell / 2 == 1 - e)
    return res


def wall_bounds(cs, ss):
    """Place the square against each wall of [0,V]^2 and in the interior; check containment and
    alpha <= V-1+e_h(w), omega >= 1-e_h(w) with equality at the touching walls."""
    c, s = unsigned(cs, ss)
    w = c + s
    ok = True
    eq = True
    for axis in (0, 1):
        for p in (w / 2, V / 2, V - w / 2, w / 2 + Fr(1, 3)):
            q = V / 2
            px, py = (p, q) if axis == 0 else (q, p)
            verts = square_vertices(px, py, cs, ss)
            inside = all(0 <= v[0] <= V and 0 <= v[1] <= V for v in verts)
            ok &= inside
            for h in (H1, R, J):
                ell = K.ell(h, w)
                al, om = p - ell / 2, p + ell / 2
                e = K.e_fn(h, w)
                ok &= al <= V - 1 + e and om >= 1 - e
                if p == V - w / 2:
                    eq &= al == V - 1 + e
                if p == w / 2:
                    eq &= om == 1 - e
    return ok, eq


def main():
    rots = pythagorean_rotations()
    tiny = Fr(1, 10**12)
    records = []
    allok = True
    wencl = {name: (K.width_encl(*r['delta']), K.width_encl(r['beta'], 'deg')) for name, r in ROWS.items()}
    domain_ok = True
    domain_counts = {name: [0, 0] for name in ROWS}
    for deg, m, n in rots:
        c0 = Fr(m * m - n * n, m * m + n * n)
        s0 = Fr(2 * m * n, m * m + n * n)
        assert c0 * c0 + s0 * s0 == 1
        rec = {'m': m, 'n': n, 'tilt_deg_float_label': round(deg, 6)}
        variants = [(c0, s0), (c0, -s0), (-s0, c0), (s0, c0)]  # +t, -t, t+90deg, 90deg-t
        per = []
        for cs, ss in variants:
            r = check_rotation(cs, ss, Fr(7, 3), Fr(5, 2), tiny)
            wb = wall_bounds(cs, ss)
            r['walls_contained_and_bounds'] = wb[0]
            r['wall_equalities'] = wb[1]
            per.append(all(r.values()))
        rec['all_checks'] = all(per)
        allok &= rec['all_checks']
        # domain statements of lem:window / thm:main with the certificate constants
        c, s = unsigned(c0, s0)
        w = c + s
        for name, r in ROWS.items():
            (wdl, wdh), (wbl, wbh) = wencl[name]
            if w < wdl:  # tilt < delta: A-type window statements
                domain_counts[name][0] += 1
                domain_ok &= K.ell(1, w) >= r['S'] and K.e_fn(1, w) <= r['E']
            if w < wbl:  # tilt < beta: T-type chord windows
                domain_counts[name][1] += 1
                domain_ok &= K.ell(R, w) >= r['LR'] and K.ell(J, w) >= r['LJ']
        records.append(rec)
    # t = 0 exactly
    r0 = check_rotation(Fr(1), Fr(0), Fr(7, 3), Fr(5, 2), tiny)
    wb0 = wall_bounds(Fr(1), Fr(0))
    zero_ok = all(r0.values()) and wb0[0] and wb0[1]
    # interior chord on the supporting lines at t=0 is zero, and one on interior lines
    v0 = square_vertices(Fr(2), Fr(2), Fr(1), Fr(0))
    zero_support = interior_chord(v0, Fr(3, 2)) == 0 and interior_chord(v0, Fr(5, 2)) == 0 and \
        interior_chord(v0, Fr(3, 2) + tiny) == 1
    # symbolic identity check (polynomial identity in w, verified on 50 rational points of each h)
    ident = all(V - w / 2 - K.ell(h, w) / 2 == V - 1 + K.e_fn(h, w) for h in (H1, R, J, Fr(3, 5))
                for w in (1 + Fr(k, 120) for k in range(0, 50)))
    out = {
        'rotations_tested': len(rots), 'variants_per_rotation': 4, 'line_directions': 2,
        'tilt_range_deg_float_label': [min(r['tilt_deg_float_label'] for r in records),
                                       max(r['tilt_deg_float_label'] for r in records)],
        'all_rotation_checks_pass': allok,
        't0_case_pass': zero_ok and zero_support,
        'identity_check': ident,
        'certificate_domain_statements_pass': domain_ok,
        'domain_counts_[tilt<delta, tilt<beta]': domain_counts,
        'rotations': records,
    }
    out['overall'] = 'PASS' if allok and zero_ok and zero_support and ident and domain_ok else 'FAIL'
    (HERE / 'window_geometry_check.json').write_text(json.dumps(out, indent=1) + '\n')
    print('rotations', len(rots), 'x4 variants x2 axes; all pass:', allok, '| t=0:', zero_ok and zero_support,
          '| identities:', ident, '| domain:', domain_ok, domain_counts)
    print('OVERALL', out['overall'])


if __name__ == '__main__':
    main()
