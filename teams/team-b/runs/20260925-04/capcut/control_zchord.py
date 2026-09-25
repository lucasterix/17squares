"""capcut control: exact check that the master side-eight six-square example
(ALIGNMENT_SECTION.tex at 2ff7fb35, data transcribed from its proof) exhibits
the Z-chord structure predicted by Theorem Z in CUT section of REPORT.md.
It is a consistency control, not a proof and not a refutation. Never run with -O."""
from fractions import Fraction as F

p = [(F(-3), F(-3, 20)), (F(-1), F(-1, 10)), (F(0), F(0)), (F(1), F(0)), (F(2), F(1, 10)), (F(4), F(3, 20))]
d2 = lambda a, b: (p[a][0] - p[b][0]) ** 2 + (p[a][1] - p[b][1]) ** 2
dot = lambda o, a, b: (p[a][0] - p[o][0]) * (p[b][0] - p[o][0]) + (p[a][1] - p[o][1]) * (p[b][1] - p[o][1])
cr = lambda o, a, b: (p[a][0] - p[o][0]) * (p[b][1] - p[o][1]) - (p[a][1] - p[o][1]) * (p[b][0] - p[o][0])
u, v, w, w2 = 2, 3, 1, 4  # chord uv; cap T=(u,v,w) long edge vw; cap T'=(v,u,w2) long edge u w2
if not (1 <= d2(u, v) <= 2): raise AssertionError('chord length')
if not (d2(u, w) <= 2 and d2(v, w) > 2 and abs(cr(u, v, w)) < 1): raise AssertionError('T is not a deficient cap')
if not (d2(v, w2) <= 2 and d2(u, w2) > 2 and abs(cr(v, u, w2)) < 1): raise AssertionError("T' is not a deficient cap")
if not (dot(u, v, w) < 0 and dot(v, u, w2) < 0): raise AssertionError('apex angles not obtuse')
if not (cr(u, v, w) * cr(u, v, w2) < 0): raise AssertionError('caps not on opposite sides of uv')
# distance^2 of u to line(v,w) and of v to line(u,w2), both must be < 1/2
h1 = cr(v, w, u) ** 2 / d2(v, w); h2 = cr(u, w2, v) ** 2 / d2(u, w2)
if not (h1 < F(1, 2) and h2 < F(1, 2)): raise AssertionError('strip heights')
print('Z-chord (2,3): |uv|^2 =', d2(u, v), ' dist^2(u,line vw) =', h1, ' dist^2(v,line u w2) =', h2)
print('OK: side-eight example is consistent with Theorem Z')
