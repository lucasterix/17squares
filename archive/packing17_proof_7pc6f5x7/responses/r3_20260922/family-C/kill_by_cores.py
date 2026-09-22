"""Which LOST information kills the near-miss / alternative-scale configurations?
The relaxation forgets the three exceptional-row cores (row r=3): open axis squares of side s
with bottom in [3s, 3s+d], so every one of them contains the horizontal line y = y0 for any
y0 in (3s+d, 4s).  On that line their chords are three disjoint open intervals of length s,
disjoint from the interiors of Q_1, Q_2.  Exact count of how many such intervals fit in the
complement of the two squares' chords: if < 3 the configuration cannot be completed.
"""
from fractions import Fraction as F
import json, pairgeom as pg

def kill(z1, u1, z2, u2, s, d, L, y0):
    V1, V2 = pg.vertices(z1, u1), pg.vertices(z2, u2)
    chords = []
    for V in (V1, V2):
        lo, hi = pg.proj_range(V, 1)
        if lo < y0 < hi:
            c = pg.chord_piece(V, 1, y0 - F(1, 10**9), y0 + F(1, 10**9))  # tiny knot-free window around y0
            # exact chord at y0 via edge intersections:
            xs = []
            for A, B in pg.edges(V):
                if A[1] == B[1]: continue
                t = (y0 - A[1]) / (B[1] - A[1])
                if 0 <= t <= 1: xs.append(A[0] + t * (B[0] - A[0]))
            chords.append((min(xs), max(xs)))
    chords.sort()
    free = []; cur = F(0)
    for a, b in chords:
        free.append((cur, a)); cur = b
    free.append((cur, L))
    fits = [(str(a), str(b), float(b - a), int((b - a) // s)) for a, b in free]
    n = sum(f[3] for f in fits)
    return chords, fits, n

L, g = pg.L, pg.G
# official-scale near-miss N1
s, d = pg.S, pg.D
n1 = json.load(open('nearmiss_N1.json'))['config_N1']
z1 = tuple(F(t) for t in n1['z1']); u1 = tuple(F(t) for t in n1['u1']); z2 = tuple(F(t) for t in n1['z2']); u2 = tuple(F(t) for t in n1['u2'])
y0 = 3 * s + d + F(1, 100)
ch, fits, n = kill(z1, u1, z2, u2, s, d, L, y0)
print("N1 (official scale), line y0 =", y0, float(y0), " chords:", [(float(a), float(b)) for a, b in ch])
print("  free intervals (len, #cores of side s that fit):", [(f[2], f[3]) for f in fits], " total fits =", n, "(need 3)")
# alternative-scale witness
w = json.load(open('altscale_witness.json'))
s2, d2 = F(w['scale']['s_prime']), F(w['scale']['d_prime'])
z1 = tuple(F(t) for t in w['Q1']['z']); u1 = tuple(F(t) for t in w['Q1']['u']); z2 = tuple(F(t) for t in w['Q2']['z']); u2 = tuple(F(t) for t in w['Q2']['u'])
y0 = 3 * s2 + d2 + F(1, 100)
ch, fits, n2 = kill(z1, u1, z2, u2, s2, d2, L, y0)
print("ALT (s'=12303/12500), line y0 =", y0, float(y0), " chords:", [(float(a), float(b)) for a, b in ch])
print("  free intervals (len, #cores):", [(f[2], f[3]) for f in fits], " total fits =", n2, "(need 3)")
json.dump({"N1": {"y0": str(3 * s + d + F(1, 100)), "fits": fits, "total": n}, "ALT": {"y0": str(y0), "fits": fits, "total": n2},
           "statement": "On any line y=y0 in (3s+d,4s) every exceptional-row core has a chord of length s disjoint from int Q_1, int Q_2; fewer than 3 fit."},
          open('kill_by_cores.json', 'w'), indent=1)
