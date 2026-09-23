# SUPERSEDED (kept for provenance): vertex-based contact detection over-constrains at vertex-vertex
# contacts; use dlocal3.py (Minkowski-difference contacts) and dlocal4.py (tilts free).  dlocal.py still
# provides simplex_phase1 and dist_poly used by dlocal3/dlocal4.
# DISCOVERY ONLY (floats): robustness of the first-order R_wall lock of E1 (tilts fixed).
import sys, io, contextlib
import dlocal as DL, dwall as D
sys.path.insert(0, '..')
import wall_core as W

Ld, sqd = D.load_e1()
sq = [W.Sq(x, y, c, s) for (x, y, c, s) in sqd]
L = Ld

def pieces_for(types):
    P = []
    for s in sq:
        if s.sa < 1e-12:
            P.append([s.vertices()])
        else:
            P.append([W.shift(W.piece_O(s), (s.cx, s.cy))] + [Q for (_, Q) in W.wall_pieces(s, L, types=types)])
    return P

def quiet(f, *a):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = f(*a)
    return r, buf.getvalue()

for label, types in (('all types', None), ('AX+DG only', ('AX', 'DG')), ('AX only', ('AX',)),
                     ('DG only', ('DG',)), ('oblique+parallel only', ('OXs', 'OXd', 'OYs', 'OYd', 'Px', 'Py', 'Ps', 'Pd')),
                     ('AX+oblique', ('AX', 'OXs', 'OXd', 'OYs', 'OYd'))):
    lam, out = quiet(DL.analyse, L, sq, pieces_for(types), label)
    print(out.splitlines()[0]); print(out.splitlines()[1])

# essential contacts: remove each locked pair contact of the found support in turn
P = pieces_for(None)
C = DL.contacts(L, sq)
locked = []
for c in C:
    if c[0] == 'wall':
        locked.append(c); continue
    _, i, nrm, j, v = c
    if min(DL.dist_poly(v, Q) for Q in P[i]) < 1e-8 and min(DL.dist_poly(v, Q) for Q in P[j]) < 1e-8:
        locked.append(c)
# margins: how far is each locked contact point from the boundary of the certified region
print('locked pair contacts and their "depth" (min over i,j of the distance from v to the complement is not computed;')
print(' instead: distance of v to the nearest uncertified container-free tip vertex is irrelevant) -- list:')
for c in locked:
    if c[0] == 'pair':
        print('   (%d <- %d) v=(%.4f, %.4f)' % (c[1], c[3], c[4][0], c[4][1]))
