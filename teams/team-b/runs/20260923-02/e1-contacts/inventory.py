"""inventory.py -- exact contact inventory of a packing (worker e1-contacts).  Python stdlib only.

inventory(L, sq) works for Fraction data and for kexact.K data (the algebraic E1).  Every sign is
exact (Fraction) or rigorous (K: zero only for the zero representative, otherwise an enclosure that
excludes 0).  Enclosures of nonzero gaps are rigorous rational intervals.
"""
from fractions import Fraction as Fr
import geom
from geom import sgn


def _enc(x, prec=None):
    if isinstance(x, (Fr, int)):
        return (Fr(x), Fr(x))
    return x.enclose(prec)


def check_unit(sq):
    for i, q in enumerate(sq):
        z = q[2] * q[2] + q[3] * q[3] - 1
        assert sgn(z) == 0, f'square {i}: c^2+s^2 != 1 exactly'


def inventory(L, sq, want_enclosures=True, prec=None):
    check_unit(sq)
    n = len(sq)
    V = [geom.verts(q) for q in sq]
    walls = []
    wall_min_pos = None
    admissible = True
    for i in range(n):
        for k, w, val in geom.wall_values(L, V, i):
            s = sgn(val)
            if s < 0:
                admissible = False
            if s == 0:
                walls.append({'square': i, 'vertex': k, 'wall': w})
            elif want_enclosures:
                e = _enc(val, prec)
                if wall_min_pos is None or e[1] < wall_min_pos[1][1]:
                    wall_min_pos = ((i, k, w), e)
    pairs = []
    for i in range(n):
        for j in range(i + 1, n):
            pa = geom.pair_analysis(sq, V, i, j)
            if pa['gamma_sign'] < 0:
                admissible = False
            rec = {'pair': (i, j), 'gamma_sign': pa['gamma_sign'], 'first_zm': pa['first_zm'],
                   'any_zm': pa['any_zm']}
            if pa['gamma_sign'] == 0:
                act = []
                kinds = set()
                for ln in pa['active']:
                    kind, (lo, hi), zs = geom.contact_set(sq, V, ln, ln['other'])
                    kinds.add(kind)
                    act.append({'owner': ln['owner'], 'face': ln['face'], 'other': ln['other'],
                                'tight_vertices': zs, 'contact_set': kind,
                                'next_margin_enc': None})
                    if want_enclosures:
                        nz = [_enc(m, prec) for m, g in zip(ln['m'], ln['signs']) if g != 0]
                        act[-1]['next_margin_enc'] = min(nz, key=lambda e: e[0]) if nz else None
                rec['active'] = act
                assert len(kinds) == 1 and 'none' not in kinds, (i, j, kinds)
                rec['contact_set'] = kinds.pop()
            elif want_enclosures and pa['gamma_sign'] > 0:
                encs = [[_enc(m, prec) for m in ln['m']] for ln in pa['lines']]
                lo = max(min(e[0] for e in el) for el in encs)
                hi = max(min(e[1] for e in el) for el in encs)
                rec['gamma_enc'] = (lo, hi)
            if pa['gamma_sign'] > 0 and pa['any_zm']:
                # zero-margin vertex on a separating edge line although the pair is apart
                rec['zm_lines'] = [(ln['owner'], ln['face'], [k for k, g in enumerate(ln['signs']) if g == 0])
                                   for ln in pa['sep'] if min(ln['signs']) == 0]
            pairs.append(rec)
    return {'admissible': admissible, 'walls': walls, 'pairs': pairs, 'wall_min_pos': wall_min_pos, 'V': V}


def distinct_lines(sq, rec):
    """group the active faces of a closed-contact pair by geometric line (same line <=> parallel
    normals (n' = +-n, exactly) and the same offset, i.e. the tight vertices of each lie on the other)."""
    groups = []
    for a in rec['active']:
        o, F = a['owner'], a['face']
        n = geom.normals(sq[o])[F]
        placed = False
        for g in groups:
            o2, F2 = g[0]['owner'], g[0]['face']
            n2 = geom.normals(sq[o2])[F2]
            cross = n[0] * n2[1] - n[1] * n2[0]
            if sgn(cross) != 0:
                continue
            # parallel: same line iff centre-offsets agree: n.(a_o) + 1/2 == n.(a_o2) + 1/2 * (n.n2)
            dotn = n[0] * n2[0] + n[1] * n2[1]
            off1 = n[0] * sq[o][0] + n[1] * sq[o][1] + Fr(1, 2)
            off2 = (n2[0] * sq[o2][0] + n2[1] * sq[o2][1] + Fr(1, 2)) * dotn
            if sgn(off1 - off2) == 0:
                g.append(a)
                placed = True
                break
        if not placed:
            groups.append([a])
    return groups
