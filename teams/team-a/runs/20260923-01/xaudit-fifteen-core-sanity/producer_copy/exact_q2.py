"""EXACT check, in the field Q(sqrt2), of the explicit class packing P_h at
L = 4 + h, h = 1/sqrt2 = sqrt2/2:
  rows 0,1 : unit squares [i, i+1] x [j, j+1], i = 0..3, j = 0,1         (8)
  rows 2,3 : columns X = {0, 1+h, 2+h, 3+h}, rows Y = {2, 3+h}:
             [x, x+1] x [y, y+1], x in X, y in Y                         (8)
  diamond  : centre (1 + h/2, 3 + h/2), angle pi/4                      (1)
All 16 axis squares have tilt 0; the diamond has tilt pi/4.
Numbers a + b*sqrt2 (a, b Fractions); sign decided exactly (compare a^2, 2b^2).
Admissibility test = the same SAT / containment test as exact.py.
Replay: /opt/homebrew/bin/python3 exact_q2.py   (expected: 'P_h ADMISSIBLE ...')
"""
from fractions import Fraction as Fr


class Q2:
    __slots__ = ("a", "b")

    def __init__(self, a, b=0):
        self.a, self.b = Fr(a), Fr(b)

    def __add__(s, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return Q2(s.a + o.a, s.b + o.b)
    __radd__ = __add__

    def __sub__(s, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return Q2(s.a - o.a, s.b - o.b)

    def __rsub__(s, o):
        return Q2(o) - s

    def __neg__(s):
        return Q2(-s.a, -s.b)

    def __mul__(s, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return Q2(s.a * o.a + 2 * s.b * o.b, s.a * o.b + s.b * o.a)
    __rmul__ = __mul__

    def sign(s):
        a, b = s.a, s.b
        if a >= 0 and b >= 0:
            return 0 if (a == 0 and b == 0) else 1
        if a <= 0 and b <= 0:
            return -1
        # opposite signs: sign of a + b sqrt2 = sign(a) iff a^2 > 2 b^2
        d = a * a - 2 * b * b
        assert d != 0  # impossible: sqrt2 irrational
        return (1 if a > 0 else -1) if d > 0 else (1 if b > 0 else -1)

    def __le__(s, o):
        return (s - o).sign() <= 0

    def __ge__(s, o):
        return (s - o).sign() >= 0

    def __eq__(s, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return s.a == o.a and s.b == o.b

    def __float__(s):
        return float(s.a) + float(s.b) * 2 ** 0.5


R2 = Q2(0, 1)
h = Q2(0, Fr(1, 2))            # sqrt2/2 = 1/sqrt2
L = 4 + h
half = Fr(1, 2)


def square(cx, cy, co, si):
    ux, uy = co * half, si * half
    vx, vy = -si * half, co * half
    return {"c": (cx, cy), "cos": co, "sin": si,
            "V": [(cx + a * ux + b * vx, cy + a * uy + b * vy) for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1))]}


S = []
for j in (0, 1):
    for i in range(4):
        S.append(square(Q2(i) + half, Q2(j) + half, Q2(1), Q2(0)))
for x in (Q2(0), 1 + h, 2 + h, 3 + h):
    for y in (Q2(2), 3 + h):
        S.append(square(x + half, y + half, Q2(1), Q2(0)))
S.append(square(1 + h * half, 3 + h * half, h, h))   # cos = sin = sqrt2/2
assert len(S) == 17


def mx(v):
    m = v[0]
    for t in v[1:]:
        if t >= m:
            m = t
    return m


def mn(v):
    m = v[0]
    for t in v[1:]:
        if t <= m:
            m = t
    return m


for k, s in enumerate(S):
    assert s["cos"] * s["cos"] + s["sin"] * s["sin"] == Q2(1), k
    for (x, y) in s["V"]:
        assert Q2(0) <= x and x <= L and Q2(0) <= y and y <= L, ("containment", k)
for i in range(17):
    for j in range(i + 1, 17):
        axes = [(S[t]["cos"], S[t]["sin"]) for t in (i, j)] + [(-S[t]["sin"], S[t]["cos"]) for t in (i, j)]
        ok = False
        for (nx, ny) in axes:
            a = [nx * x + ny * y for x, y in S[i]["V"]]
            b = [nx * x + ny * y for x, y in S[j]["V"]]
            if mx(a) <= mn(b) or mx(b) <= mn(a):
                ok = True
                break
        assert ok, ("overlap", i, j)
print("P_h ADMISSIBLE: 17 unit squares in [0, 4+1/sqrt2]^2 (L = %.12f), 16 with tilt 0, one with tilt pi/4;"
      " L - V = %.9f > 0" % (float(L), float(L) - 11689 / 2500))
