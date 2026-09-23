"""certtools.py -- auditor's own certificate utilities (wp147-kernel-audit).

Imports nothing from wp_indep.py or the producer.  Exact integers only in every
decision.  Placements are (CX, CY, M) with the centre at scale 2^SC and the slope
m = M / 2^TM of the side direction u = (1, m)/n, n = sqrt(1+m^2); any sign of m.
"""
import math

SC = 40     # centre scale
TM = 40     # slope scale


def parse(text):
    v = [int(t) for t in text.split()]
    K, Lint, W0, n = v[:4]
    assert len(v) == 4 + 3 * n
    return K, Lint, W0, [tuple(v[4 + 3 * i: 7 + 3 * i]) for i in range(n)]


def write(path, K, Lint, W0, pts):
    with open(path, "w") as f:
        f.write("%d %d %d %d\n" % (K, Lint, W0, len(pts)))
        for (x, y, w) in pts:
            f.write("%d %d %d\n" % (x, y, w))


def orbit(x, y, Lint):
    return {(x, y), (Lint - x, y), (x, Lint - y), (Lint - x, Lint - y),
            (y, x), (Lint - y, x), (y, Lint - x), (Lint - y, Lint - x)}


def exact_checks(K, Lint, W0, pts):
    wm = {}
    errs = []
    for (x, y, w) in pts:
        if w <= 0 or not (0 <= x <= Lint and 0 <= y <= Lint) or (x, y) in wm:
            errs.append("bad point %d %d" % (x, y))
        wm[(x, y)] = w
    for (x, y, w) in pts:
        for q in orbit(x, y, Lint):
            if wm.get(q) != w:
                errs.append("asym %d %d" % (x, y))
                break
    if not sum(w for (_, _, w) in pts) < 17 * W0:
        errs.append("total")
    if W0 < 1 or Lint < (1 << K):
        errs.append("W0/L")
    return errs


def weight(K, pts, CX, CY, M):
    """exact weight of the closed unit square, centre (CX,CY)/2^SC, slope M/2^TM.
    p inside iff 4 s^2 <= 1+m^2 and 4 t^2 <= 1+m^2, s = dx + m dy, t = dy - m dx:
    at integer scale: 4 (DX 2^TM + M DY)^2 <= 2^(2 SC) (2^(2TM) + M^2)."""
    sh = SC - K
    TT = 1 << TM
    rhs = (1 << (2 * SC)) * (TT * TT + M * M)
    tot = 0
    for (x, y, w) in pts:
        dx = (x << sh) - CX
        dy = (y << sh) - CY
        s = dx * TT + M * dy
        t = dy * TT - M * dx
        if 4 * s * s <= rhs and 4 * t * t <= rhs:
            tot += w
    return tot


def contained(K, Lint, CX, CY, M):
    """closed square inside [0, Lint/2^K]^2: half extent in x and y is
    (1+|m|)/(2n); need v >= that for v in {cx, cy, L-cx, L-cy}:
    4 V^2 (2^(2TM) + M^2) >= 2^(2SC) (2^TM + |M|)^2 at integer scale."""
    L = Lint << (SC - K)
    TT = 1 << TM
    rhs = (1 << (2 * SC)) * (TT + abs(M)) ** 2
    for v in (CX, CY, L - CX, L - CY):
        if v < 0 or 4 * v * v * (TT * TT + M * M) < rhs:
            return False
    return True


def reduce_placement(K, Lint, CX, CY, M):
    """own D4 reduction of one placement with |m| <= 1 (slope scale TM): returns
    (CX', CY', M') with centre in [0,L/2]^2 and 0 <= m' <= 1; same weight whenever the
    weighted set is D4-invariant.  Reflection x -> L - x maps the side direction
    (1, m) to (-1, m) ~ (1, -m): slope -> -m; the same for y; the swap (x,y)->(y,x)
    maps (1, m) to (m, 1), i.e. the square with slope m to the square with side
    direction (1, 1/m) ~ perpendicular (1, -m): slope -> -m (quarter-turn invariance)."""
    L = Lint << (SC - K)
    TT = 1 << TM
    assert -TT <= M <= TT
    if 2 * CX > L:
        CX, M = L - CX, -M
    if 2 * CY > L:
        CY, M = L - CY, -M
    if M < 0:
        CX, CY, M = CY, CX, -M
    return CX, CY, M


def task_of(K, Lint, CX, CY, M, grid=(20, 20, 8), extra_s=36, t_bits=48):
    """index of a top box (kernel parameters as recorded) that contains the reduced
    placement; computed from the breakpoints lo + floor(i (hi-lo)/g) re-derived here."""
    S = K + extra_s
    T = t_bits
    lo = 1 << (S - 1)
    hi = Lint << (S - K - 1)
    # rescale the placement to the kernel scales (exact when SC <= S and TM <= T)
    assert SC <= S and TM <= T
    X, Y, MM = CX << (S - SC), CY << (S - SC), M << (T - TM)
    gx, gy, gm = grid

    def find(v, lo_, hi_, g):
        for i in range(g):
            a = lo_ + (hi_ - lo_) * i // g
            b = lo_ + (hi_ - lo_) * (i + 1) // g
            if a <= v <= b:
                return i
        return None
    ix, iy, im = find(X, lo, hi, gx), find(Y, lo, hi, gy), find(MM, 0, 1 << T, gm)
    if None in (ix, iy, im):
        return None
    return (ix * gy + iy) * gm + im
