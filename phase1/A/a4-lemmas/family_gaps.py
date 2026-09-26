"""a4-lemmas: 80-digit gaps and slide limits of the E1 equality family (core frozen at E1).
Tangent t = e_theta = (cos th, sin th); slides: a4(u4) = a4E1 + u4 t, a13(u13) = a13E1 + u13 t.
Prints exact-looking rational values of the Bidwell representative (gap(4,13), gap(0,4))."""
import mpmath as mp
from e1 import SQ, L, th, verts
mp.mp.dps = 80
c, s = mp.cos(th), mp.sin(th)
t = (c, s); n83 = (s, -c)          # n_{8,3} = n_{3,3} (same angle)
def sub(p, q): return (p[0]-q[0], p[1]-q[1])
def dot(p, q): return p[0]*q[0] + p[1]*q[1]
A = {i: (SQ[i][0], SQ[i][1]) for i in range(17)}
def tn(i, j):  # coordinates of a_j - a_i in (t, n83) frame
    d = sub(A[j], A[i]); return dot(d, t), dot(d, n83)
out = {}
for (i, j) in [(4, 13), (4, 5), (0, 4), (8, 13), (8, 4), (3, 13), (3, 4)]:
    tt, nn = tn(i, j)
    out[(i, j)] = (tt, nn)
    print("a_%d - a_%d : t=%s  n=%s" % (j, i, mp.nstr(tt, 30), mp.nstr(nn, 30)))
g413 = -out[(4, 13)][0] - 1
g45 = out[(4, 5)][0] - 1
g04 = out[(0, 4)][0]; g04 = abs(g04) - 1
g813 = abs(out[(8, 13)][0]) - 1
print("gap(4,13) along t =", mp.nstr(g413, 40), " minus 3/125 =", mp.nstr(g413 - mp.mpf(3)/125, 5))
print("gap(4,5)  along t =", mp.nstr(g45, 40))
print("gap(0,4)  along t =", mp.nstr(g04, 40), " minus 2/25 =", mp.nstr(g04 - mp.mpf(2)/25, 5))
print("gap(8,13) along t =", mp.nstr(g813, 40))
# 9's upper-right corner vs 13's edge-2 line (normal -t): need t.(v - a13) <= -1/2
v9ur = (SQ[9][0] + mp.mpf(1)/2, SQ[9][1] + mp.mpf(1)/2)
g913 = -mp.mpf(1)/2 - dot(sub(v9ur, A[13]), t)
print("gap(9,13) (9 corner to 13 edge-2 line) =", mp.nstr(g913, 40))
print("cos th =", mp.nstr(c, 30), " sin th =", mp.nstr(s, 30))
print("s2max(u13=0) = gap(9,13)/cos th =", mp.nstr(g913 / c, 30))
u4max = g45; u13max = min(u4max + g413, g813)
print("u4max =", mp.nstr(u4max, 30), " u13max(coupled) =", mp.nstr(u13max, 30))
print("s2max(coupled, 9 axis on floor) = (gap(9,13)+u13max)/cos th =", mp.nstr((g913 + u13max)/c, 30))
print("u13min(9 at E1) = -gap(9,13) =", mp.nstr(-g913, 30), "; u4min(coupled) = u13min - gap(4,13) =", mp.nstr(-g913 - g413, 30))
# strut data: 16's corner on 4's edge-3 face, 12's corner on 13's edge-3 face, foot offsets on 8's and 3's faces
Jn = (c, s)   # J n83 = (-(-c), s) = (c, s) = t
for (sq, own, P) in [(4, 8, verts(*SQ[16])[1]), (13, 3, verts(*SQ[12])[1])]:
    beta = dot(sub(P, A[sq]), t); alpha = dot(sub(P, A[sq]), n83)
    foot = dot(sub(P, A[own]), t); h = dot(sub(P, A[own]), n83)
    print("slider %d: corner P alpha=%s beta=%s mu=1/2-|beta|=%s ; strut h=n.(P-a_%d)=%s foot offset on %d's face=%s" % (
        sq, mp.nstr(alpha, 20), mp.nstr(beta, 20), mp.nstr(mp.mpf(1)/2 - abs(beta), 20), own, mp.nstr(h, 25), own, mp.nstr(foot, 20)))
