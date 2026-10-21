"""control_cross12.py (c14r3-si12, NEW, exact): POSITIVE CONTROL for the si-12 route.

An ACTUAL configuration of SIXTEEN closed unit squares in [0,V]^2 (not a 17-square packing): the 4x4 grid of pitch
P = V/4; the fourteen A squares are axis-parallel and centred in the occupied cells (k,l) not in H = {(0,1),(1,2)};
two T squares with rational rotation (cos t, sin t) = ((1-m^2)/(1+m^2), 2m/(1+m^2)), sign sigma, are centred in the
two hole cells.  Exact checks:
  (1) actual geometry: every square lies in its own closed grid cell [kP,(k+1)P] x [lP,(l+1)P] (exact vertex test),
      hence interiors are pairwise disjoint and all squares lie in [0,V]^2; tilt t > 1/64 (checked by t > sin t
      = 2m/(1+m^2) > 1/64) and t <= pi/4 (m <= sqrt2 - 1);
  (2) the tuple (T centres, A centres = core centres, tilts) is an exact point of the STRENGTHENED coupled pair
      relaxation of the cross pair (0001 sigma0, 0102 sigma1) with strong = wl + ta + aa on ALL 91 core pairs, using
      exact_point.check (row generation by the verifier o20_verify.Inst at the degenerate tilt box).
Consequence (COMPUTED_RIGOROUS): the cross pair types (0001, 0102) cannot be closed by any certificate of this
relaxation, and a closure of si 12 must not rely on them (it does not: see closure12.py / sk12_closure.py).
The configuration has only 16 squares and is not an element of C14; nothing is excluded or claimed about it.
Usage: python3 control_cross12.py   -> CROSS CONTROL PASS"""
import itertools
import os
import sys
from fractions import Fraction as Q

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import o20_verify as OV     # noqa: E402
import exact_point as EP    # noqa: E402

V = OV.V
P = V / 4
H = [(0, 1), (1, 2)]
OCC = [(k, l) for k in range(4) for l in range(4) if (k, l) not in H]


def verts(cx, cy, c, a):
    return [(cx + sx * c / 2 - sy * a / 2, cy + sx * a / 2 + sy * c / 2) for sx in (-1, 1) for sy in (-1, 1)]


def run(m, signs):
    m = Q(m)
    c, a = (1 - m * m) / (1 + m * m), 2 * m / (1 + m * m)
    assert a > Q(1, 64) and m * m + 2 * m - 1 <= 0          # t > sin t > 1/64 and t <= pi/4
    centre = lambda k, l: ((2 * k + 1) * P / 2, (2 * l + 1) * P / 2)
    squares = [(k, l, 0, Q(1), Q(0)) for (k, l) in OCC]
    tsq = [(H[0][0], H[0][1], signs[0]), (H[1][0], H[1][1], signs[1])]
    for k, l, g in tsq:
        squares.append((k, l, g, c, g * a))
    for k, l, g, cc, aa in squares:
        cx, cy = centre(k, l)
        for x, y in verts(cx, cy, cc, aa):
            assert k * P <= x <= (k + 1) * P and l * P <= y <= (l + 1) * P, ("square leaves its cell", k, l)
    assert len(set((k, l) for k, l, *_ in squares)) == 16
    # relaxation point
    cells = ["0001", "0102"]
    st = OV.structure_for([list(h) for h in H], True)
    inst = OV.Inst(st, cells, [(m, m), (m, m)], list(signs), ["aa", "ta", "wl"])
    z = []
    for k, l, g in tsq:
        z += list(centre(k, l))
    for key in inst.keys:
        z += list(centre(int(key[0]), int(key[1])))
    allpairs = [f"{x}:{y}" for x, y in itertools.combinations(inst.keys, 2)]
    ok, rep, chosen = EP.check(inst, z, allpairs)
    return ok, rep, len(allpairs)


if __name__ == "__main__":
    allok = True
    for m in ("1/64", "1/32", "1/16", "3/40"):
        for signs in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            ok, rep, npairs = run(m, signs)
            allok &= ok
            print("m", m, "signs", signs, "actual 16-square configuration OK;", "EXACT POINT of the strengthened pair"
                  " relaxation (aa on %d pairs, ta, wl)" % npairs if ok else "NOT A POINT", "worst", rep["worst_disjunction"])
    assert allok
    print("CROSS CONTROL PASS")
