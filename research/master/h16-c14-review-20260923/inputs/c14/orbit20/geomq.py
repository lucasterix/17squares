"""geomq.py -- exact (Fraction) planar geometry for the c14-orbit20 analysis.

Own code (worker c14-orbit20); imports nothing from the producer.  Used by
wit_analyze.py and by the exact checks of ORBIT20.md.

Conventions (PROBLEM.tex): closed unit squares, pairwise disjoint interiors,
boundary contact allowed, container [0,V]^2.  A T square is given by its centre
z=(x,y), m = tan(t/2) (rational) and a sign sg: c=(1-m^2)/(1+m^2), a=2m/(1+m^2)
(exactly c^2+a^2=1), orientation angle sg*t, edge normals u=(c, sg*a),
v=(-sg*a, c).  A core is the open axis-parallel square of side s centred at the
A-square centre (FOURTEEN Lemma core)."""
from fractions import Fraction as Q

V = Q(11689, 2500)
s = Q(3937, 4000)
d = V - 4 * s
gam = V - 4
iota = (1 - s) / 2
sig0 = 1 - d / 64
EPS = Q(1, 64)          # tilt bound of an A square (rad); sin(EPS) <= EPS, cos(EPS) >= 1-EPS^2/2
HALF = Q(1, 2)


def tsq(x, y, m, sg):
    m = Q(m)
    c = (1 - m * m) / (1 + m * m)
    a = 2 * m / (1 + m * m)
    return {"z": (Q(x), Q(y)), "c": c, "a": a, "sg": sg, "u": (c, sg * a), "v": (-sg * a, c), "w": c + a}


def dot(n, p):
    return n[0] * p[0] + n[1] * p[1]


def hw_unit(T, n):
    """support half-width of the unit square T in (unit) direction n."""
    return (abs(dot(n, T["u"])) + abs(dot(n, T["v"]))) / 2


def verts(T):
    x, y = T["z"]
    u, v = T["u"], T["v"]
    out = []
    for a in (HALF, -HALF):
        for b in (HALF, -HALF):
            out.append((x + a * u[0] + b * v[0], y + a * u[1] + b * v[1]))
    return out


def sat_tt(T1, T2):
    """max over the 4 edge normals of |n.dz| - h1(n) - h2(n); >= 0 iff interiors disjoint."""
    dz = (T2["z"][0] - T1["z"][0], T2["z"][1] - T1["z"][1])
    best = None
    for n in (T1["u"], T1["v"], T2["u"], T2["v"]):
        val = abs(dot(n, dz)) - hw_unit(T1, n) - hw_unit(T2, n)
        best = val if best is None else max(best, val)
    return best


def sat_tcore(T, C, side=s):
    """T square vs closed axis-parallel square of side `side` centred at C. >=0 iff interiors disjoint."""
    dz = (Q(C[0]) - T["z"][0], Q(C[1]) - T["z"][1])
    best = None
    for n in (T["u"], T["v"], (Q(1), Q(0)), (Q(0), Q(1))):
        val = abs(dot(n, dz)) - hw_unit(T, n) - side * (abs(n[0]) + abs(n[1])) / 2
        best = val if best is None else max(best, val)
    return best


def core_core(C1, C2):
    """>= 0 iff the two open cores (side s) are disjoint."""
    return max(abs(Q(C1[0]) - Q(C2[0])), abs(Q(C1[1]) - Q(C2[1]))) - s


def aa_nec(C1, C2):
    """necessary condition for two A squares (tilt <= 1/64) centred at C1, C2:
    max(|dx|+|dy|/64, |dy|+|dx|/64) - 1 >= 0 (proof in ORBIT20.md, Lemma S1)."""
    dx = abs(Q(C1[0]) - Q(C2[0]))
    dy = abs(Q(C1[1]) - Q(C2[1]))
    return max(dx + dy * EPS, dy + dx * EPS) - 1


def wmin_lb(T):
    """rational lower bound of min_{|tau|<=1/64} w(t -+ tau) (proof in ORBIT20.md, Lemma S2)."""
    c, a = T["c"], T["a"]
    return (c + a) * (1 - EPS * EPS / 2) - abs(c - a) * EPS


def ta_nec(T, C):
    """necessary condition for T vs a full A square (tilt <= 1/64) centred at C
    (Lemma S2): max(|u.D|,|v.D|, |Dx|+|Dy|/64, |Dy|+|Dx|/64) - (1+W)/2 >= 0."""
    D = (Q(C[0]) - T["z"][0], Q(C[1]) - T["z"][1])
    W = wmin_lb(T)
    val = max(abs(dot(T["u"], D)), abs(dot(T["v"], D)),
              abs(D[0]) + abs(D[1]) * EPS, abs(D[1]) + abs(D[0]) * EPS)
    return val - (1 + W) / 2


def contain(T):
    x, y = T["z"]
    h = T["w"] / 2
    return min(x - h, V - h - x, y - h, V - h - y)


def chord(T, axis, x0):
    """open chord of the closed square T on the line {coord_axis = x0}: returns (lo, hi) or None.
    axis 0: vertical line x = x0, chord in y.  axis 1: horizontal line y = x0, chord in x.
    Exact: intersect the 4 slabs |n.(p - z)| <= 1/2."""
    x0 = Q(x0)
    o = 1 - axis
    lo, hi = None, None
    for n in (T["u"], T["v"]):
        # |n.(p - z)| <= 1/2 with p_axis = x0, p_o = t :  n_o * t + n_axis*(x0 - z_axis) - n_o*z_o in [-1/2,1/2]
        k = n[axis] * (x0 - T["z"][axis]) - n[o] * T["z"][o]
        if n[o] == 0:
            if abs(k) >= HALF:
                return None
            continue
        t1 = (-HALF - k) / n[o]
        t2 = (HALF - k) / n[o]
        a, b = min(t1, t2), max(t1, t2)
        lo = a if lo is None else max(lo, a)
        hi = b if hi is None else min(hi, b)
    if lo is None or lo >= hi:
        return None
    return (lo, hi)


def line_feasible(x0, axis, Ts, cores):
    """exact 1-D test on the line {coord_axis = x0} (Lemma S3 of ORBIT20.md): the A squares whose
    open core the line crosses have disjoint open chords of length >= 1 that contain the core chord,
    lie in (0,V) and avoid the T chords.  Returns (ok, detail). ok False = contradiction."""
    x0 = Q(x0)
    o = 1 - axis
    R = []
    for key, C in cores.items():
        if Q(C[axis]) - s / 2 < x0 < Q(C[axis]) + s / 2:
            R.append((Q(C[o]) - s / 2, Q(C[o]) + s / 2, key))
    R.sort()
    tch = []
    for i, T in enumerate(Ts):
        ch = chord(T, axis, x0)
        if ch is not None:
            tch.append((ch[0], ch[1], i))
    tch.sort()
    # T chords must be disjoint from core chords (else the T-core separation already fails)
    for (a, b, i) in tch:
        for (lo, hi, k) in R:
            if a < hi and lo < b:
                return False, ("T chord meets core chord", i, k)
    # free segments between T chords
    bounds = [Q(0)] + [x for (a, b, i) in tch for x in (a, b)] + [V]
    segs = [(bounds[2 * j], bounds[2 * j + 1]) for j in range(len(bounds) // 2)]
    for (Lseg, Rseg) in segs:
        prev = Lseg
        inside = [(lo, hi, k) for (lo, hi, k) in R if Lseg <= lo and hi <= Rseg]
        for (lo, hi, k) in inside:
            a = max(prev, hi - 1)
            if a > lo:
                return False, ("no room for A chord", k, float(Lseg), float(Rseg))
            prev = a + 1
        if prev > Rseg:
            return False, ("segment overfull", [k for *_, k in inside], float(Lseg), float(Rseg), float(prev - Rseg))
    return True, None


def dist2_point_box(p, lo, hi):
    """squared distance from p to the axis box [lo0,hi0]x[lo1,hi1] (exact)."""
    out = Q(0)
    for k in range(2):
        if p[k] < lo[k]:
            out += (lo[k] - p[k]) ** 2
        elif p[k] > hi[k]:
            out += (p[k] - hi[k]) ** 2
    return out


def dist2_point_T(p, T):
    """squared distance from p to the closed square T (exact: T frame is a rational rotation)."""
    D = (p[0] - T["z"][0], p[1] - T["z"][1])
    a = dot(T["u"], D)
    b = dot(T["v"], D)
    out = Q(0)
    for q in (a, b):
        if abs(q) > HALF:
            out += (abs(q) - HALF) ** 2
    return out
