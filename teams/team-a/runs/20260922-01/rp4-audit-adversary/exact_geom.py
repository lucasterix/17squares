"""Exact rational geometry for unit squares with rational rotations (auditor's own).
A square is (x, y, m): centre (x,y), rotation with tan(theta/2)=m, so
cos=(1-m^2)/(1+m^2), sin=2m/(1+m^2) exactly. tilt = theta (unsigned |theta|).
Conventions: closed squares, interiors disjoint <=> a separating axis among the
four edge normals with NON-strict projection inequality (touching allowed).
Chords are OPEN interior chords of the vertical line x=q: the length of the
open segment int(square) intersected with the line, computed exactly from the
four edges."""
from fractions import Fraction as Fr

def cs(m):
    m = Fr(m); d = 1 + m*m
    return (1 - m*m)/d, 2*m/d

def verts(sq):
    x, y, m = Fr(sq[0]), Fr(sq[1]), Fr(sq[2]); c, s = cs(m)
    return [(x + c*dx - s*dy, y + s*dx + c*dy) for dx, dy in ((Fr(-1,2),Fr(-1,2)),(Fr(1,2),Fr(-1,2)),(Fr(1,2),Fr(1,2)),(Fr(-1,2),Fr(1,2)))]

def width(sq):
    c, s = cs(sq[2]); return abs(c) + abs(s)

def tan_tilt(sq):
    c, s = cs(sq[2]); return abs(s)/abs(c)

def interiors_disjoint(a, b):
    va, vb = verts(a), verts(b)
    for sq in (a, b):
        c, s = cs(sq[2])
        for ax in ((c, s), (-s, c)):
            pa = [ax[0]*p[0] + ax[1]*p[1] for p in va]; pb = [ax[0]*p[0] + ax[1]*p[1] for p in vb]
            if max(pa) <= min(pb) or max(pb) <= min(pa): return True
    return False

def inside(sq, L):
    return all(0 <= px <= L and 0 <= py <= L for px, py in verts(sq))

def extent(sqs):
    vs = [p for sq in sqs for p in verts(sq)]
    xs = [p[0] for p in vs]; ys = [p[1] for p in vs]
    return min(xs), max(xs), min(ys), max(ys)

def vertical_chord(sq, q):
    """exact length of the OPEN interior chord of the line x=q with the square.
    The closed intersection is a segment [ylo,yhi] (or a point/empty); the open
    interior chord has the same length unless the line contains an edge, in which
    case the interior chord is empty (length 0)."""
    q = Fr(q); vs = verts(sq); ys = []
    for i in range(4):
        (x1, y1), (x2, y2) = vs[i], vs[(i+1) % 4]
        if x1 == x2:
            if x1 == q: return Fr(0)   # line contains an edge: interior chord empty
            continue
        if min(x1, x2) <= q <= max(x1, x2):
            ys.append(y1 + (y2 - y1)*(q - x1)/(x2 - x1))
    if len(ys) < 2: return Fr(0)
    return max(ys) - min(ys)

def check_packing(sqs, L):
    """exact: all inside [0,L]^2 and pairwise disjoint interiors"""
    bad_in = [i for i, sq in enumerate(sqs) if not inside(sq, L)]
    bad_pair = [(i, j) for i in range(len(sqs)) for j in range(i+1, len(sqs)) if not interiors_disjoint(sqs[i], sqs[j])]
    return bad_in, bad_pair
