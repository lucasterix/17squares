"""chk_geom.py -- geometry, margins and constraint gradients (own derivation; worker e1-contacts-check).

Generic over the number type: Fraction (rational data) or chk_kfield.Kel (algebraic E1).

Square q = (x, y, c, s): centre a = (x, y), u = (c, s), v = (-s, c).
Vertex k = a + (e u + d v)/2, (e, d) = (-1,-1), (1,-1), (1,1), (-1,1) for k = 0..3.
Face F of owner o: outward normals F0 = +u, F1 = +v, F2 = -u, F3 = -v.
Margin m(o, F, q, k) = n_F . (P_{q,k} - a_o) - 1/2.
Pair separating gap gamma = max_F min_k m  (8 faces of the two squares); interiors disjoint iff
gamma >= 0 (separating-axis theorem for two convex polygons: the candidate axes are the 4 edge
normals; for unit squares max over the two opposite faces of one normal of min vertex margin
equals the projection gap), closed squares meet iff gamma <= 0.

Constraint rows (first order), variables (x_i, y_i, th_i) at 3i, 3i+1, 3i+2 and L at 51:
  pair row (o, F, q, k):  g = n_F(th_o) . (P_{q,k} - a_o) - 1/2
      d/d a_o = -n, d/d th_o = (J n) . (P - a_o), d/d a_q = n, d/d th_q = n . J(P - a_q),
      J(w) = (-w_y, w_x)  (derivative of a rotation).
  wall rows: x=0: g = P_x;  y=0: g = P_y;  x=L: g = L - P_x;  y=L: g = L - P_y.
"""
from fractions import Fraction as Fr

HALF = Fr(1, 2)
ED = ((-1, -1), (1, -1), (1, 1), (-1, 1))
NV = 52
LCOL = 51


def verts(q):
    x, y, c, s = q
    out = []
    for e, d in ED:
        out.append((x + (c * e - s * d) * HALF, y + (s * e + c * d) * HALF))
    return out


def normals(q):
    c, s = q[2], q[3]
    return [(c, s), (-s, c), (-c, -s), (s, -c)]


def margins(sq, V, o, F, q):
    ax, ay = sq[o][0], sq[o][1]
    nx, ny = normals(sq[o])[F]
    return [nx * (px - ax) + ny * (py - ay) - HALF for (px, py) in V[q]]


def sgn(v):
    if isinstance(v, Fr) or isinstance(v, int):
        return (v > 0) - (v < 0)
    return v.sign()


def is_zero(v):
    if isinstance(v, Fr) or isinstance(v, int):
        return v == 0
    return v.is_zero()


def pair_row(sq, V, o, F, q, k):
    """gradient of margin row as dict col -> value."""
    ax, ay = sq[o][0], sq[o][1]
    bx, by = sq[q][0], sq[q][1]
    nx, ny = normals(sq[o])[F]
    px, py = V[q][k]
    g = {}
    g[3 * o] = -nx
    g[3 * o + 1] = -ny
    g[3 * o + 2] = (-ny) * (px - ax) + nx * (py - ay)
    g[3 * q] = nx
    g[3 * q + 1] = ny
    wx, wy = px - bx, py - by
    g[3 * q + 2] = nx * (-wy) + ny * wx
    return g


def wall_row(sq, V, q, k, wall):
    bx, by = sq[q][0], sq[q][1]
    px, py = V[q][k]
    wx, wy = px - bx, py - by
    g = {}
    if wall == 'x=0':
        g[3 * q] = Fr(1)
        g[3 * q + 2] = -wy
    elif wall == 'y=0':
        g[3 * q + 1] = Fr(1)
        g[3 * q + 2] = wx
    elif wall == 'x=L':
        g[LCOL] = Fr(1)
        g[3 * q] = Fr(-1)
        g[3 * q + 2] = wy
    elif wall == 'y=L':
        g[LCOL] = Fr(1)
        g[3 * q + 1] = Fr(-1)
        g[3 * q + 2] = -wx
    else:
        raise ValueError(wall)
    return g


def wall_values(L, P):
    x, y = P
    return (('x=0', x), ('y=0', y), ('x=L', L - x), ('y=L', L - y))


def row_name_pair(o, F, q, k):
    return 'F%d(sq%d)<-sq%d v%d' % (F, o, q, k)


def row_name_wall(q, k, wall):
    return 'wall %s sq%d v%d' % (wall, q, k)
