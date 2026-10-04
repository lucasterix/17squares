"""DISCOVERY ONLY (floats).  Not a certificate.

Estimates, for a tilt interval I = [t_a, t_b] in t = tan(theta/2), how many
unit squares with ANY tilts in I can be placed in [0,V]^2 by a robust
"row arrangement":

  rows are lines parallel to e1(phi_L) at e2-coordinates q_1 < q_2 < ...
  with gaps >= sigma; inside a row consecutive centres are sigma apart along
  e1(phi_L); sigma >= max_{theta in I} w(theta - phi_L), w(x)=|cos x|+|sin x|;
  centres lie in C = [W/2, V-W/2]^2 with W >= max_{theta in I} w(theta).

Rows are chosen by dynamic programming over a fine grid of q values.
The exact verification of the chosen arrangement is done separately in
obstruction_check.py with Fractions.  Output of this script is only used
to choose rational parameters.
"""
import math, sys

V = 11689 / 2500


def cs(t):
    return (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)


def params(ta, tb, tL):
    ca, sa = cs(ta)
    cb, sb = cs(tb)
    W = ca + sb                      # upper bound of cos+sin on [ta,tb] (t in [0,1])
    cL, sL = cs(tL)
    c_lo, c_hi, s_lo, s_hi = cb, ca, sa, sb
    cosD = [c_lo * cL + s_lo * sL, c_hi * cL + s_hi * sL]
    sinD = [s_lo * cL - c_hi * sL, s_hi * cL - c_lo * sL]
    sig = max(abs(cosD[0]), abs(cosD[1])) + max(abs(sinD[0]), abs(sinD[1]))
    return W, sig, cL, sL


def chord(q, W, cL, sL):
    """Range of s such that s*e1 + q*e2 in [W/2, V-W/2]^2."""
    lo_b, hi_b = W / 2, V - W / 2
    lo, hi = -1e9, 1e9
    # x = s cL - q sL ; y = s sL + q cL
    for (a, b) in ((cL, -q * sL), (sL, q * cL)):
        if abs(a) < 1e-15:
            if not (lo_b <= b <= hi_b):
                return None
            continue
        l, h = (lo_b - b) / a, (hi_b - b) / a
        if l > h:
            l, h = h, l
        lo, hi = max(lo, l), min(hi, h)
    if hi < lo:
        return None
    return lo, hi


def count_row(q, W, sig, cL, sL):
    ch = chord(q, W, cL, sL)
    if ch is None:
        return 0
    return int(math.floor((ch[1] - ch[0]) / sig + 1e-12)) + 1


def best_rows(W, sig, cL, sL, grid=4000):
    # q range: projections of C onto e2
    corners = [(W / 2, W / 2), (W / 2, V - W / 2), (V - W / 2, W / 2), (V - W / 2, V - W / 2)]
    qs = [-x * sL + y * cL for (x, y) in corners]
    qmin, qmax = min(qs), max(qs)
    n = grid
    step = (qmax - qmin) / n
    vals = [count_row(qmin + k * step, W, sig, cL, sL) for k in range(n + 1)]
    gap = int(math.ceil(sig / step - 1e-12))
    best = [0] * (n + 2)
    choice = [None] * (n + 2)
    # best[k] = max total using rows at indices >= k
    for k in range(n, -1, -1):
        take = vals[k] + (best[k + gap] if k + gap <= n else 0)
        skip = best[k + 1]
        if take >= skip:
            best[k], choice[k] = take, True
        else:
            best[k], choice[k] = skip, False
    rows, k = [], 0
    while k <= n:
        if choice[k]:
            rows.append(qmin + k * step)
            k += gap
        else:
            k += 1
    return best[0], rows


def main():
    tmax = 0.41422  # > tan(pi/8)
    nint = int(sys.argv[1]) if len(sys.argv) > 1 else 45
    res = []
    for k in range(nint):
        ta, tb = tmax * k / nint, tmax * (k + 1) / nint
        tm = (ta + tb) / 2
        W, sig, cL, sL = params(ta, tb, tm)
        n1, _ = best_rows(W, sig, cL, sL)
        # rows along e2 instead: rotate lattice direction by 90 deg
        n2, _ = best_rows(W, sig, -sL, cL)
        deg = [math.degrees(2 * math.atan(ta)), math.degrees(2 * math.atan(tb))]
        res.append((deg, n1, n2))
        print("tilt [%.2f,%.2f] deg  W=%.4f sigma=%.4f  rows_e1=%d rows_e2=%d"
              % (deg[0], deg[1], W, sig, n1, n2))
    print("min capacity over cover:", min(max(r[1], r[2]) for r in res))

def emit_json(nint, path, grid=1200):
    """Row selection by DP with EXACT row counts on a rational q-grid
    (still discovery: the checker re-verifies everything independently)."""
    import json
    from fractions import Fraction as Fr
    import exact_core as X
    Vx = X.V
    tmax = Fr(41422, 100000)
    out = []

    def chord_x(q, W, cL, sL):
        lo_b, hi_b = W / 2, Vx - W / 2
        lo, hi = (lo_b + q * sL) / cL, (hi_b + q * sL) / cL
        if sL > 0:
            lo, hi = max(lo, (lo_b - q * cL) / sL), min(hi, (hi_b - q * cL) / sL)
        elif not (lo_b <= q * cL <= hi_b):
            return None
        return (lo, hi) if lo <= hi else None

    for k in range(nint):
        ta, tb = tmax * k / nint, tmax * (k + 1) / nint
        tL = (ta + tb) / 2
        C, S = X.cs_interval(ta, tb)
        W = C.hi + S.hi
        cL, sL = X.pyth(tL)
        cosD = C * cL + S * sL
        sinD = S * cL - C * sL
        sig = max(abs(cosD.lo), abs(cosD.hi)) + max(abs(sinD.lo), abs(sinD.hi))
        corners = [(W / 2, W / 2), (W / 2, Vx - W / 2), (Vx - W / 2, W / 2), (Vx - W / 2, Vx - W / 2)]
        qv = [-x * sL + y * cL for (x, y) in corners]
        qmin, qmax = min(qv), max(qv)
        step = (qmax - qmin) / grid
        vals = []
        for g in range(grid + 1):
            ch = chord_x(qmin + g * step, W, cL, sL)
            vals.append(0 if ch is None else int((ch[1] - ch[0]) / sig) + 1)
        gap = -((-sig) // step)          # ceil(sig/step), exact
        gap = int(gap)
        best = [0] * (grid + 2 + gap)
        take = [False] * (grid + 2)
        for g in range(grid, -1, -1):
            tk = vals[g] + best[g + gap]
            if tk >= best[g + 1]:
                best[g], take[g] = tk, True
            else:
                best[g] = best[g + 1]
        qs, g = [], 0
        while g <= grid:
            if take[g]:
                qs.append(qmin + g * step)
                g += gap
            else:
                g += 1
        out.append({"t_a": str(ta), "t_b": str(tb), "t_L": str(tL),
                    "rows_q": [str(q) for q in qs], "dp_count": best[0]})
        print(k, float(ta), float(tb), best[0], flush=True)
    json.dump({"V": "11689/2500", "t_max": str(tmax), "intervals": out},
              open(path, "w"), indent=1)
    print("wrote", path, "with", nint, "intervals")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "--emit":
        emit_json(int(sys.argv[1]), "common_tilt_rows.json")
    else:
        main()
