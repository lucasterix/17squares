"""s1_reduce_check.py -- independent exact checker (worker c14-rev5-lemmas, Team A run 20260924-01)
for master's reduced diagonal S1 (MASTER_LEMMAS.tex at f2ed548, display (D)):

  for the ordered diagonal pair 12:21 of a constant hole structure with both cells occupied,
  A = X21 - X12, B = Y12 - Y21, the eight signed S1 options are equivalent to
        A + B/64 >= 1   or   B + A/64 >= 1.

Own code, standard library only, exact Fractions.  Explicit raises (valid under python -O).
The analytic proof is in REPORT.txt, section 2.  This script checks its finite ingredients:

  D1  (Fix) core-centre boxes of a constant structure: cell (k,l) (k = column = x index,
      l = row = y index) has centre X in [ks + s/2, ks + d + s/2], Y in [ls + s/2, ls + d + s/2];
      for 12:21 this gives A, B in [s-d, s+d], s - d = 4913/20000 > 0, for ALL 91 hole pairs
      that leave both cells occupied (the Fix box does not depend on the holes; W14 / W+ boxes
      are subsets of it, so the signs persist on every sub-box used by a kernel).
  D2  the eight options, written as linear forms in (dX, dY) = C_b - C_a exactly as the kernels
      o20_verify.py and kc_strong.py name them (a = '12', b = '21'):
        x s1 s2 :  s1*dX + s2*dY/64 >= 1 ;   y s1 s2 :  s1*dY + s2*dX/64 >= 1 ;
      on the closed quadrant dX >= 0 >= dY every x-form is pointwise <= the x+- form and every
      y-form is pointwise <= the y-+ form (coefficient-wise check), hence the 8-disjunction is
      equivalent to {x+-, y-+} = {A + B/64 >= 1, B + A/64 >= 1}; only the quadrant is used.
  D3  classification on the Fix box: which of the six dropped options are impossible there
      (maximum of the form < 1) and which are satisfiable but dominated.
  D4  generalisation (proved by the same argument): every pair of cells differing in BOTH column
      and row has sign-determined (dX, dY) on the Fix boxes (72 of the 120 unordered pairs); the
      kept options are x{sx}{sy} and y{sy}{sx}.  Pairs sharing a column or a row are refused.
  D5  sanity test only (not a proof): 20000 deterministic pseudo-random exact rational points
      of the 12:21 Fix box: the 8-option truth value equals the 2-option truth value.

Usage (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-01/c14-rev5-lemmas/s1_reduce_check.py
Expected last line: S1 REDUCTION CHECK PASS
"""
import itertools
import json
import os
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
V = F(11689, 2500)
s = F(3937, 4000)
d = V - 4 * s
EPS = F(1, 64)


def need(cond, msg):
    if not cond:
        raise RuntimeError("CHECK FAILED: " + msg)


def fix_centre_box(cell):
    k, l = cell
    return ((k * s + s / 2, k * s + d + s / 2), (l * s + s / 2, l * s + d + s / 2))


def diff_box(a, b):
    """interval of C_b - C_a coordinatewise from the Fix boxes."""
    A, B = fix_centre_box(a), fix_centre_box(b)
    return tuple((B[i][0] - A[i][1], B[i][1] - A[i][0]) for i in range(2))


def forms():
    """name -> (coef of dX, coef of dY), meaning coef.(dX,dY) >= 1."""
    out = {}
    for s1, s2 in itertools.product((1, -1), repeat=2):
        n = ("+" if s1 > 0 else "-") + ("+" if s2 > 0 else "-")
        out["x" + n] = (F(s1), s2 * EPS)
        out["y" + n] = (s2 * EPS, F(s1))
    return out


def sgn_name(x):
    return "+" if x > 0 else "-"


def kept_names(sx, sy):
    return ("x" + sgn_name(sx) + sgn_name(sy), "y" + sgn_name(sy) + sgn_name(sx))


def dominated(opt, kept, sx, sy):
    """pointwise opt <= kept on the closed quadrant sx*dX >= 0, sy*dY >= 0:
    (kept - opt) . (dX, dY) = (kx-ox) dX + (ky-oy) dY; need (kx-ox)*sx >= 0 and (ky-oy)*sy >= 0."""
    fs = forms()
    (ox, oy), (kx, ky) = fs[opt], fs[kept]
    return (kx - ox) * sx >= 0 and (ky - oy) * sy >= 0


def form_max(opt, box):
    cx, cy = forms()[opt]
    mx = max(cx * box[0][0], cx * box[0][1])
    my = max(cy * box[1][0], cy * box[1][1])
    return mx + my


def d1_boxes():
    cells = [(k, l) for k in range(4) for l in range(4)]
    a, b = (1, 2), (2, 1)
    n = 0
    for H in itertools.combinations(cells, 2):
        if a in H or b in H:
            continue
        n += 1
        dx, dy = diff_box(a, b)          # does not depend on H
        need(dx[0] == s - d and dx[1] == s + d, "dX range")
        need(dy[0] == -(s + d) and dy[1] == -(s - d), "dY range")
    need(n == 91, "91 structures with both cells occupied")
    need(s - d == F(4913, 20000) and s - d > 0, "s - d")
    return {"structures": n, "A_range": [str(s - d), str(s + d)], "B_range": [str(s - d), str(s + d)]}


def d2_d3():
    box = diff_box((1, 2), (2, 1))
    sx, sy = 1, -1
    kx, ky = kept_names(sx, sy)
    need((kx, ky) == ("x+-", "y-+"), "kept option names for 12:21")
    fs = forms()
    need(fs["x+-"] == (F(1), -EPS), "x+- is dX - dY/64 = A + B/64")
    need(fs["y-+"] == (EPS, F(-1)), "y-+ is -dY + dX/64 = B + A/64")
    table = {}
    for opt in sorted(fs):
        if opt in (kx, ky):
            table[opt] = "kept"
            continue
        kept = kx if opt[0] == "x" else ky
        need(dominated(opt, kept, sx, sy), "dominance " + opt)
        mx = form_max(opt, box)
        table[opt] = ("impossible on Fix box (max %s < 1)" % mx) if mx < 1 else ("satisfiable, dominated by " + kept)
    imp = [o for o, v in table.items() if v.startswith("impossible")]
    dom = [o for o, v in table.items() if v.startswith("satisfiable")]
    need(sorted(imp) == ["x-+", "x--", "y++", "y+-"], "impossible set")
    need(sorted(dom) == ["x++", "y--"], "dominated-but-satisfiable set")
    return table


def d4_general():
    cells = [(k, l) for k in range(4) for l in range(4)]
    det = und = 0
    for a, b in itertools.combinations(cells, 2):
        dx, dy = diff_box(a, b)
        sx = 1 if dx[0] >= 0 else (-1 if dx[1] <= 0 else 0)
        sy = 1 if dy[0] >= 0 else (-1 if dy[1] <= 0 else 0)
        if a[0] != b[0] and a[1] != b[1]:
            need(sx != 0 and sy != 0, "diagonal-type pair must be sign-determined")
            for opt in forms():
                kept = kept_names(sx, sy)[0 if opt[0] == "x" else 1]
                need(dominated(opt, kept, sx, sy), "general dominance")
            det += 1
        else:
            need(sx == 0 or sy == 0, "same row/column pair is not sign-determined in that axis")
            und += 1
    need(det == 72 and und == 48, "pair counts")
    return {"sign_determined_pairs": det, "refused_pairs": und}


def d5_sanity():
    box = diff_box((1, 2), (2, 1))
    fs = forms()
    x = 123456789
    for _ in range(20000):
        x = (x * 1103515245 + 12345) % (2 ** 31)
        u = F(x % 100003, 100003)
        x = (x * 1103515245 + 12345) % (2 ** 31)
        v = F(x % 100019, 100019)
        dX = box[0][0] + u * (box[0][1] - box[0][0])
        dY = box[1][0] + v * (box[1][1] - box[1][0])
        eight = any(c[0] * dX + c[1] * dY >= 1 for c in fs.values())
        A, B = dX, -dY
        two = (A + B * EPS >= 1) or (B + A * EPS >= 1)
        need(eight == two, "sanity equivalence")
    # boundary points of the two kept options
    for A in (s - d, F(1) - (s - d) * EPS, s + d):
        for B in (s - d, F(1) - (s - d) * EPS, s + d):
            eight = any(c[0] * A + c[1] * (-B) >= 1 for c in fs.values())
            need(eight == ((A + B * EPS >= 1) or (B + A * EPS >= 1)), "boundary equivalence")
    return {"random_points": 20000}


def main():
    res = {"D1": d1_boxes(), "D2_D3": d2_d3(), "D4": d4_general(), "D5": d5_sanity()}
    with open(os.path.join(HERE, "s1_reduce_check.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    print("D1 Fix boxes: A,B in [s-d, s+d] for", res["D1"]["structures"], "structures")
    for k, v in sorted(res["D2_D3"].items()):
        print("   ", k, v)
    print("D4 sign-determined pairs", res["D4"]["sign_determined_pairs"], "refused", res["D4"]["refused_pairs"],
          "; D5 sanity", res["D5"]["random_points"], "points")
    print("S1 REDUCTION CHECK PASS")


if __name__ == "__main__":
    main()
