"""orient-path-audit: independent exact checks for ORIENTATION_PATH.tex (master c73df17).

Team B auditor orient-path-audit (B-20260924-010 rev 2, queue revision 18).
Stdlib only, exact Fractions/integers, explicit raises (never run with -O anyway).
Does NOT import the master check.py. Kernels differ from check.py on purpose:
  * interior disjointness is decided by exact convex clipping (intersection area),
    not by the separating-axis rule under audit;
  * angle upper bounds use w(t)^2 = 1 + sin(2t) with a 7th-order alternating
    lower bound for sin and dyadic bisection (check.py: cubic w-bound, 1/1000 grid);
  * shortest paths by exact Dijkstra (check.py: Bellman-Ford).

Replay (from the repository root):
    python teams/team-b/runs/20260924-06/orient-path-audit/audit_check.py
Expected last stdout line: ORIENT-PATH AUDIT CHECKS PASS
Writes audit_check_output.json next to this file (UTF-8, newline='\\n').
Inputs (all copied into inputs/ with sha256 in AUDIT.md):
  inputs/e1_rational_at_V.json   (Team B 8788a6b lp-branch; byte-identical to master e1v.json)
  inputs/e1v_certificate.json    (Team B 8788a6b struct-extremal; half-angle tangents)
  inputs/orientation_lens.json   (master c73df17 free-square-q4 control)
"""
import json
import random
from fractions import Fraction as F
from itertools import combinations
from math import isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
INP = HERE / "inputs"
V = F(11689, 2500)
OUT = {}


def need(cond, msg):
    if not cond:
        raise AssertionError(msg)


# ---------------------------------------------------------------- exact geometry
def rot_from_tau(tau):
    tau = F(tau)
    d = 1 + tau * tau
    return (1 - tau * tau) / d, 2 * tau / d


def verts(x, y, c, s, side=F(1)):
    """CCW vertices of the closed square of given side, centre (x,y), edge direction (c,s)."""
    ux, uy = c * side / 2, s * side / 2
    vx, vy = -s * side / 2, c * side / 2
    return [(x - ux - vx, y - uy - vy), (x + ux - vx, y + uy - vy),
            (x + ux + vx, y + uy + vy), (x - ux + vx, y - uy + vy)]


def _side(a, b, p):
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def clip_area2(P, Q):
    """Twice the exact area of P intersect Q (both convex, CCW). >0 iff interiors meet."""
    poly = list(P)
    n = len(Q)
    for i in range(n):
        a, b = Q[i], Q[(i + 1) % n]
        if not poly:
            return F(0)
        out = []
        m = len(poly)
        for j in range(m):
            p, q = poly[j], poly[(j + 1) % m]
            sp, sq = _side(a, b, p), _side(a, b, q)
            if sp >= 0:
                out.append(p)
            if (sp > 0 and sq < 0) or (sp < 0 and sq > 0):
                t = sp / (sp - sq)
                out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
        poly = out
    if len(poly) < 3:
        return F(0)
    A = F(0)
    for j in range(len(poly)):
        p, q = poly[j], poly[(j + 1) % len(poly)]
        A += p[0] * q[1] - q[0] * p[1]
    need(A >= 0, "clip produced negative orientation")
    return A


def rel_width(c1, s1, c2, s2):
    """|cos(a-b)|+|sin(a-b)| = w(d_T(a,b)) for rational rotations."""
    C = c1 * c2 + s1 * s2
    S = s1 * c2 - c1 * s2
    need(C * C + S * S == 1, "relative rotation not orthonormal")
    return abs(C) + abs(S)


def reduced_rep(C, S):
    """Quarter-turn representative (C',S') with C' >= |S'| (angle in [-pi/4,pi/4])."""
    for (a, b) in ((C, S), (-S, C), (-C, -S), (S, -C)):
        if a >= abs(b):
            return a, b
    raise AssertionError("no reduced representative")


def sqrt_up(q, scale=10 ** 30):
    q = F(q)
    need(q >= 0, "sqrt of negative")
    n = q.numerator * scale * scale // q.denominator
    k = isqrt(n)
    while F(k * k, scale * scale) < q:
        k += 1
    return F(k, scale)


# ------------------------------------------------ trig kernels (valid for x >= 0)
def sin_lo(x):   # sin x >= x - x^3/6 + x^5/120 - x^7/5040, x >= 0
    return x - x ** 3 / 6 + x ** 5 / 120 - x ** 7 / 5040


def sin_hi(x):   # sin x <= x - x^3/6 + x^5/120, x >= 0
    return x - x ** 3 / 6 + x ** 5 / 120


T_MAX = F(785, 1000)          # < pi/4 (pi > 3.14 suffices: 4*0.785 = 3.14)
SQRT2_UP = sqrt_up(2)


def angle_up_from_target(target):
    """Given target >= sin(2*delta) with delta in [0,pi/4], return rational t with
    delta < t <= T_MAX, or None (no certified bound below pi/4)."""
    need(target >= 0, "target < 0: configuration infeasible (argument below one)")
    if not sin_lo(2 * T_MAX) > target:
        return None
    lo, hi = F(0), T_MAX
    for _ in range(48):
        mid = (lo + hi) / 2
        if sin_lo(2 * mid) > target:
            hi = mid
        else:
            lo = mid
    need(sin_lo(2 * hi) > target and hi <= T_MAX, "bisection invariant")
    return hi


def wall_angle_up(H):
    """Upper wall distance H (>=1/2) -> bound on unsigned tilt: w(t)<=2H <=> sin2t<=4H^2-1."""
    return angle_up_from_target(4 * H * H - 1)


def pair_angle_up(R2):
    """Upper bound R2 on squared centre distance -> relative orientation bound.
    w(delta) <= 2r-1 <= 2R-1, so sin(2 delta) <= (2R-1)^2-1 = 4R(R-1) (increasing for R>=1)."""
    need(R2 >= 1, "R < 1: pair infeasible")
    R = sqrt_up(R2)
    return angle_up_from_target(4 * R * (R - 1))


def width_up(t):
    """w(t) = sqrt(1+sin 2t) <= sqrt(1 + sin_hi(2t)) for 0 <= t <= pi/4; None -> sqrt2 cap."""
    if t is None:
        return SQRT2_UP
    return min(SQRT2_UP, sqrt_up(1 + sin_hi(2 * t)))


def graph_screen(boxes, L, k_terms=3):
    """boxes: list of (x0,x1,y0,y1) closed centre rectangles (exact). Container [0,L]^2,
    L is the upper side used for right/top walls (sup-distance direction)."""
    n = len(boxes)
    INF = None
    wall = []
    for (x0, x1, y0, y1) in boxes:
        H = min(x1, y1, L - x0, L - y0)          # sup over the box of min(x,y,L-x,L-y) <= this
        need(H >= F(1, 2), "box violates wall containment everywhere")
        wall.append(wall_angle_up(H))
    edge = {}
    for i, j in combinations(range(n), 2):
        a, b = boxes[i], boxes[j]
        dx = max(abs(a[1] - b[0]), abs(b[1] - a[0]))
        dy = max(abs(a[3] - b[2]), abs(b[3] - a[2]))
        R2 = dx * dx + dy * dy                    # exact sup of squared distance over the boxes
        e = pair_angle_up(R2)
        if e is not None:
            edge[(i, j)] = edge[(j, i)] = e
    # exact Dijkstra from the wall vertex; None = no certified bound (cap pi/4)
    dist = list(wall)
    done = [False] * n
    for _ in range(n):
        best = None
        for i in range(n):
            if not done[i] and dist[i] is not INF and (best is None or dist[i] < dist[best]):
                best = i
        if best is None:
            break
        done[best] = True
        for j in range(n):
            if j != best and (best, j) in edge:
                cand = dist[best] + edge[(best, j)]
                if cand <= T_MAX and (dist[j] is INF or cand < dist[j]):
                    dist[j] = cand
    W = [width_up(t) for t in dist]
    Ws = sorted(W, reverse=True)
    bound = 2 + sum(1 / w for w in Ws[:k_terms])
    return {"tilt_up": [None if t is None else str(t) for t in dist],
            "tilt_up_float_display": [None if t is None else float(t) for t in dist],
            "W": W, "W_sorted_float_display": [float(w) for w in Ws],
            "L_lower": bound, "excluded": bound > L}


# ============================================================ A: Lemma (SAT distance)
def part_A():
    res = {}
    # A1 equality family: axis square at 0, rotated square at ((1+w)/2, 0); contact; eps inward -> overlap
    taus = [F(0), F(1, 100), F(1, 10), F(1, 5), F(1, 4), F(1, 3), F(2, 5), F(41, 100)]
    fam = []
    for tau in taus:
        c, s = rot_from_tau(tau)
        need(c >= s >= 0, "tau outside [0, tan(pi/8)]")
        w = c + s
        x = (1 + w) / 2
        P = verts(F(0), F(0), F(1), F(0))
        Q = verts(x, F(0), c, s)
        need(clip_area2(P, Q) == 0, "equality configuration overlaps")
        # contact: some vertex of Q lies on the closed edge x=1/2 of P
        touch = [v for v in Q if v[0] == F(1, 2) and abs(v[1]) <= F(1, 2)]
        need(len(touch) >= 1, "equality configuration has no contact")
        Qe = verts(x - F(1, 10 ** 9), F(0), c, s)
        need(clip_area2(P, Qe) > 0, "inward shift does not overlap")
        fam.append({"tau": str(tau), "cos": str(c), "sin": str(s), "r": str(x),
                    "contact_vertex_y": str(touch[0][1])})
    res["A1_equality_family"] = {"cases": fam, "result": "tight: r=(1+w)/2 with vertex-edge contact; r-1e-9 overlaps"}

    # A2 random + near-contact stress of 4r^2 >= (1+w_rel)^2 on exactly disjoint pairs
    rng = random.Random(20260924)

    def rtau():
        return F(rng.randint(-60, 60), rng.randint(1, 60))

    n_disjoint = n_overlap = n_contact = 0
    min_slack = None
    for trial in range(1500):
        c1, s1 = rot_from_tau(rtau())
        c2, s2 = rot_from_tau(rtau())
        if trial % 2 == 0:
            d = (F(rng.randint(-1500, 1500), 1000), F(rng.randint(-1500, 1500), 1000))
        else:
            normals = [(c1, s1), (-s1, c1), (c2, s2), (-s2, c2)]
            nx, ny = normals[rng.randrange(4)]
            sg = rng.choice((1, -1))
            nx, ny = sg * nx, sg * ny
            h1 = (abs(nx * c1 + ny * s1) + abs(-nx * s1 + ny * c1)) / 2
            h2 = (abs(nx * c2 + ny * s2) + abs(-nx * s2 + ny * c2)) / 2
            lam = h1 + h2 - (F(rng.randint(0, 3), 10 ** 6) if trial % 4 == 3 else 0)
            mu = F(rng.randint(-500, 500), 1000)
            d = (lam * nx - mu * ny, lam * ny + mu * nx)
        P = verts(F(0), F(0), c1, s1)
        Q = verts(d[0], d[1], c2, s2)
        A2 = clip_area2(P, Q)
        if A2 > 0:
            n_overlap += 1
            continue
        n_disjoint += 1
        wr = rel_width(c1, s1, c2, s2)
        slack = 4 * (d[0] ** 2 + d[1] ** 2) - (1 + wr) ** 2
        need(slack >= 0, "SAT distance inequality violated on an exactly disjoint pair")
        if trial % 2 == 1:
            n_contact += 1
        if min_slack is None or slack < min_slack:
            min_slack = slack
    res["A2_random_stress"] = {"seed": 20260924, "trials": 1500, "disjoint": n_disjoint,
                               "overlapping_skipped": n_overlap, "face_contact_or_near": n_contact,
                               "min_slack_4r2_minus_(1+w)^2": str(min_slack), "violations": 0}

    # A3 w(d_T) equals |cos|+|sin| of the relative angle, via the reduced quarter-turn representative
    for _ in range(300):
        c1, s1 = rot_from_tau(rtau())
        c2, s2 = rot_from_tau(rtau())
        C, S = c1 * c2 + s1 * s2, s1 * c2 - c1 * s2
        a, b = reduced_rep(C, S)
        need(a + abs(b) == abs(C) + abs(S), "reduced representative width mismatch")
        need(a >= abs(b) and a > 0, "representative not in [-pi/4,pi/4]")
    res["A3_reduction"] = "300 random rational relative rotations: w(d_T)=|cos|+|sin| exactly"

    # A4 wall lemma: vertex containment in [0,L]^2  <=>  w <= 2*min(x,y,L-x,L-y); tight at x=w/2
    L = F(9, 2)
    n_in = n_out = 0
    for trial in range(1500):
        c, s = rot_from_tau(rtau())
        w = abs(c) + abs(s)
        if trial % 3 == 0:
            x = w / 2
            y = F(rng.randint(1000, 3500), 1000)
        else:
            x = F(rng.randint(0, 4500), 1000)
            y = F(rng.randint(0, 4500), 1000)
        inside = all(0 <= vx <= L and 0 <= vy <= L for vx, vy in verts(x, y, c, s))
        pred = w <= 2 * min(x, y, L - x, L - y)
        need(inside == pred, "wall lemma equivalence fails")
        n_in += inside
        n_out += (not inside)
    res["A4_wall"] = {"trials": 1500, "contained": n_in, "not_contained": n_out,
                      "result": "containment <=> w <= 2h exactly, incl. vertex-on-wall cases x=w/2"}

    # A5 quarter-turn metric, angles as exact rational multiples of pi
    def dT(a, b):
        x = a - b
        q = x / F(1, 2)
        x = x - (q.numerator // q.denominator) * F(1, 2)
        return min(x, F(1, 2) - x)

    for _ in range(3000):
        a, b, c = (F(rng.randint(-720, 720), rng.randint(1, 360)) for _ in range(3))
        need(F(0) <= dT(a, b) <= F(1, 4), "d_T range")
        need(dT(a, b) == dT(b, a), "d_T symmetry")
        need(dT(a + F(1, 2), b) == dT(a, b) == dT(a, b - F(3, 2)), "d_T well-definedness")
        q2 = 2 * (a - b)
        k0 = q2.numerator // q2.denominator
        need(dT(a, b) == min(abs(a - b - F(k, 2)) for k in range(k0 - 3, k0 + 4)), "d_T brute min")
        need(dT(a, c) <= dT(a, b) + dT(b, c), "d_T triangle")
    res["A5_metric"] = "3000 random exact triples (units of pi): range, symmetry, mod pi/2, brute min, triangle"
    return res


# ============================================================ C: rank theorem checks
def load_e1v_lp():
    d = json.loads((INP / "e1_rational_at_V.json").read_text(encoding="utf-8"))
    sq = [(F(o["x"]), F(o["y"]), F(o["cos"]), F(o["sin"])) for o in d["squares"]]
    return F(d["L"]), sq


def load_e1v_tau():
    d = json.loads((INP / "e1v_certificate.json").read_text(encoding="utf-8"))
    sq = []
    for o in d["squares_E1V"]:
        c, s = rot_from_tau(F(o["half_angle_tangent"]))
        sq.append((F(o["cx"]), F(o["cy"]), c, s))
    return F(d["V"]), sq


def verify_packing(L, sq):
    need(len(sq) == 17, "not 17 squares")
    for (x, y, c, s) in sq:
        need(c * c + s * s == 1, "rotation not orthonormal")
        need(all(0 <= vx <= L and 0 <= vy <= L for vx, vy in verts(x, y, c, s)), "square not contained")
    for i, j in combinations(range(17), 2):
        need(clip_area2(verts(*sq[i]), verts(*sq[j])) == 0, "interiors intersect %d %d" % (i, j))


def rank_chain(L, sq, k=5):
    """Execute the proof's chain construction on an actual packing; returns its data."""
    N = len(sq)
    need(N > (k - 1) ** 2, "N too small")
    w = [abs(c) + abs(s) for (_, _, c, s) in sq]
    b = [1 / wi for wi in w]
    # inner axis square of side 1/w inside the unit square: support 1/2 on both edge normals
    for (x, y, c, s), bi in zip(sq, b):
        for vx, vy in verts(x, y, F(1), F(0), bi):
            pu = abs(c * (vx - x) + s * (vy - y))
            pv = abs(-s * (vx - x) + c * (vy - y))
            need(pu <= F(1, 2) and pv <= F(1, 2), "inner square not inside")
    out = {}
    for coord in (0, 1):
        iv = sorted(((sq[i][coord] - b[i] / 2, sq[i][coord] + b[i] / 2, i) for i in range(N)))

        def meet(p, q):
            return max(p[0], q[0]) < min(p[1], q[1])   # open intervals intersect
        # clique number: max #intervals containing a point just right of a left endpoint
        omega = 0
        for (l, r, i) in iv:
            cnt = sum(1 for (l2, r2, _) in iv if l2 <= l < r2)
            omega = max(omega, cnt)
        colour = {}
        for idx, (l, r, i) in enumerate(iv):
            used = {colour[j] for (l2, r2, j) in iv[:idx] if meet((l2, r2), (l, r))}
            cc = 0
            while cc in used:
                cc += 1
            colour[i] = cc
        ncol = max(colour.values()) + 1
        need(ncol <= omega, "greedy colouring exceeded clique number")
        classes = {}
        for i, cc in colour.items():
            classes.setdefault(cc, []).append(i)
        for cl in classes.values():
            for i, j in combinations(cl, 2):
                need(not meet((sq[i][coord] - b[i] / 2, sq[i][coord] + b[i] / 2),
                              (sq[j][coord] - b[j] / 2, sq[j][coord] + b[j] / 2)), "colour class meets")
        out["coord%d" % coord] = {"omega": omega, "colours": ncol,
                                  "largest_class": max(len(v) for v in classes.values())}
        if omega >= k:
            # clique: k intervals through a common point -> chain in the other coordinate
            for (l, r, i) in iv:
                members = [j for (l2, r2, j) in iv if l2 <= l < r2]
                if len(members) >= k:
                    chain_ids, chain_coord = members[:k], 1 - coord
                    break
        else:
            cl = max(classes.values(), key=len)
            need(len(cl) >= k, "pigeonhole failed")
            chain_ids, chain_coord = cl[:k], coord
        ch = sorted(chain_ids, key=lambda i: sq[i][chain_coord])
        for p, q in zip(ch, ch[1:]):
            need(sq[q][chain_coord] - sq[p][chain_coord] >= (b[p] + b[q]) / 2, "chain gap")
        val = (w[ch[0]] + b[ch[0]]) / 2 + (w[ch[-1]] + b[ch[-1]]) / 2 + sum(b[i] for i in ch[1:-1])
        ws = sorted(w, reverse=True)
        glob = 2 + sum(1 / x for x in ws[:k - 2])
        need(val <= L, "chain inequality violated by an actual packing")
        need(val >= glob, "chain value below global sorted bound")
        out["coord%d" % coord].update({"chain_coord": chain_coord, "chain": ch,
                                       "chain_value": str(val), "chain_value_float": float(val)})
    ws = sorted(w, reverse=True)
    glob = 2 + sum(1 / x for x in ws[:k - 2])
    need(glob <= L, "global sorted rank bound exceeds L for an actual packing")
    out["global_sorted_bound_float"] = float(glob)
    out["true_widths_desc_float"] = [float(x) for x in ws]
    return out, w


def part_C():
    res = {}
    # sorted-bound lemma: w_i <= W_i  =>  w_(j) <= W_(j)
    rng = random.Random(7)
    for _ in range(2000):
        n = rng.randint(1, 12)
        Wv = [F(rng.randint(1000, 1415), 1000) for _ in range(n)]
        wv = [F(rng.randint(1000, int(x * 1000)), 1000) for x in Wv]
        a, bb = sorted(wv, reverse=True), sorted(Wv, reverse=True)
        need(all(x <= y for x, y in zip(a, bb)), "sorted bound lemma")
    res["C1_sorted_bounds"] = "2000 random exact instances"
    # hypothesis sharpness and tight case
    grid16 = [(F(i) + F(1, 2), F(j) + F(1, 2), F(1), F(0)) for i in range(4) for j in range(4)]
    b16 = 2 + 3 * F(1)
    need(b16 > 4, "sharpness example")
    for p, q in combinations(grid16, 2):
        need(clip_area2(verts(*p), verts(*q)) == 0, "grid16 overlap")
    res["C2_sharpness"] = ("N=16=(k-1)^2 axis grid is an actual packing at L=4 while 2+sum_{j<=3}1/w_(j)=5>4: "
                           "hypothesis N>(k-1)^2 cannot be dropped")
    grid17 = [(F(i) + F(1, 2), F(j) + F(1, 2), F(1), F(0)) for i in range(5) for j in range(5)][:17]
    out17, _ = rank_chain(F(5), grid17)
    res["C3_tight_contact_case"] = {"L": "5", "global_bound": out17["global_sorted_bound_float"],
                                    "note": "17 axis squares in [0,5]^2: bound 5 = L, equality with contacts"}
    return res


# ============================================================ D: two-obstacle lens control
def part_D():
    res = {}
    d = json.loads((INP / "orientation_lens.json").read_text(encoding="utf-8"))
    L = F(d["L"])
    bx = [F(v) for v in d["centre_box"]]
    obs = [(F(o["x"]), F(o["y"]), F(o["cos"]), F(o["sin"])) for o in d["obstacles"]]
    need(all(F(o["side"]) == 1 for o in d["obstacles"]), "non-unit obstacle")
    for (x, y, c, s) in obs:
        need(c * c + s * s == 1, "obstacle rotation")
        need(all(0 <= vx <= L and 0 <= vy <= L for vx, vy in verts(x, y, c, s)), "obstacle not contained")
    need(clip_area2(verts(*obs[0]), verts(*obs[1])) == 0, "obstacles overlap")
    C = obs[0][2] * obs[1][2] + obs[0][3] * obs[1][3]
    S = obs[0][3] * obs[1][2] - obs[0][2] * obs[1][3]
    a, b = reduced_rep(C, S)
    need((a, abs(b)) == (F(4, 5), F(3, 5)), "Delta is not the 4/5-3/5 angle")
    need(a * a > F(1, 2), "Delta not < pi/4")          # cos Delta > 1/sqrt2
    # half angle: cos^2(D/2)=(1+4/5)/2=9/10, sin^2(D/2)=1/10 ; R=(1+(3+1)/sqrt10)/2
    need((1 + a) / 2 == F(9, 10) and (1 - a) / 2 == F(1, 10), "half-angle identities")
    # R > 9/8  <=>  4/sqrt10 > 5/4  <=>  16*16 > 25*10
    need(16 * 16 > 25 * 10, "R > 9/8")
    # sup distance from box to each obstacle centre: convex -> attained at a corner
    corners = [(x, y) for x in bx[0:2] for y in bx[2:4]]
    centre = ((bx[0] + bx[1]) / 2, (bx[2] + bx[3]) / 2)
    need(centre == (F(2), F(2)), "box centre")
    sup2 = []
    for (ox, oy, _, _) in obs:
        need((ox - 2) ** 2 + (oy - 2) ** 2 == F(1001, 1000) ** 2, "obstacle centre distance")
        m = max((px - ox) ** 2 + (py - oy) ** 2 for px, py in corners)
        need(m < F(1076, 1000) ** 2 < F(9, 8) ** 2, "box not inside both lens disks")
        sup2.append(m)
    need((F(1076, 1000) - F(1001, 1000)) ** 2 > F(2, 400), "sqrt2/20 < 75/1000")
    # radius-1/2 disk at the box centre: strictly clear of both obstacles and the walls

    def dist2_point_square(px, py, x, y, c, s):
        u = c * (px - x) + s * (py - y)
        v = -s * (px - x) + c * (py - y)
        du = max(F(0), abs(u) - F(1, 2))
        dv = max(F(0), abs(v) - F(1, 2))
        return du * du + dv * dv

    dc = [dist2_point_square(F(2), F(2), *o) for o in obs]
    need(all(x > F(1, 4) for x in dc), "disk at box centre not strictly clear")
    need(min(F(2), L - 2) > F(1, 2), "disk at box centre not in container")
    # scope: the disk does NOT fit throughout the box (e.g. corner (41/20,2))
    dcorner = dist2_point_square(F(41, 20), F(2), *obs[0])
    res.update({"Delta_cos": str(a), "Delta_sin": str(abs(b)),
                "R_gt_9_8": "4/sqrt10 > 5/4 since 256 > 250",
                "sup_dist2_box_to_centres": [str(x) for x in sup2],
                "sup_dist_float": [float(x) ** 0.5 for x in sup2],
                "disk_centre_dist2_to_obstacles": [str(x) for x in dc],
                "disk_at_corner_41/20,2_dist2_to_obstacle0": str(dcorner),
                "disk_fits_at_every_box_point": dcorner > F(1, 4)})
    return res


# ============================================================ E: rational 17-centre control
def control_centres():
    a, h = F(1001, 2000), F(2001, 2000)
    cs = []
    for r in range(5):
        for j in range(4 if r < 4 else 1):
            cs.append((r, j, a + h * (j + F(r % 2, 2)), a + F(7 * r, 8)))
    return cs


def part_E():
    res = {}
    rho, a, h = F(1, 10000), F(1001, 2000), F(2001, 2000)
    cs = control_centres()
    need(len(cs) == 17, "17 centres")
    boxes = [(x - rho, x + rho, y - rho, y + rho) for (_, _, x, y) in cs]
    # E1: inscribed disks contained and pairwise strictly disjoint throughout the boxes
    minwall = min(min(x0, y0, V - x1, V - y1) for (x0, x1, y0, y1) in boxes)
    need(minwall > F(1, 2), "disk not contained")
    min_by_class = {}
    for (i, p), (j, q) in combinations(enumerate(cs), 2):
        dr = abs(p[0] - q[0])
        cls = "same_row" if dr == 0 else ("adjacent_rows" if dr == 1 else "rows_apart_ge2")
        ref2 = (p[2] - q[2]) ** 2 + (p[3] - q[3]) ** 2
        bi, bj = boxes[i], boxes[j]
        gx = max(F(0), abs(p[2] - q[2]) - 2 * rho)
        gy = max(F(0), abs(p[3] - q[3]) - 2 * rho)
        need(gx * gx + gy * gy > 1, "disks not strictly disjoint on boxes")
        if cls not in min_by_class or ref2 < min_by_class[cls]:
            min_by_class[cls] = ref2
    need(min_by_class["same_row"] == h * h, "same-row minimum")
    need(min_by_class["adjacent_rows"] == h * h / 4 + F(49, 64), "adjacent-row minimum")
    need(min_by_class["rows_apart_ge2"] >= F(49, 16), "far-row minimum")
    need(h * h / 4 + F(49, 64) > h * h and h - 3 * rho > 1 and 8 < 9, "tex distance claims")
    res["E1_disks"] = {"min_wall_over_boxes": str(minwall),
                       "min_ref_dist2_by_row_class": {k: str(v) for k, v in min_by_class.items()},
                       "result": "all radius-1/2 disks contained and pairwise strictly disjoint on the whole 34-dim box"}

    # E2: the tex's hand inequalities (its cubic kernel (2)), recomputed here
    def wl3(t):
        return 1 + t - t * t / 2 - t ** 3 / 6
    need(wl3(F(1, 500)) > 2 * (a + rho), "tex wall step")
    need(wl3(F(1, 500)) > 2 * (h + 3 * rho) - 1, "tex horizontal step")
    need(h * h / 4 + F(49, 64) < F(101, 100) ** 2, "tex diagonal length")
    need(wl3(F(1, 40)) > 2 * (F(101, 100) + 3 * rho) - 1, "tex diagonal step")
    # sup distances used by the tex are true upper bounds (exact sup over boxes)
    need((h + 2 * rho) ** 2 + (2 * rho) ** 2 <= (h + 3 * rho) ** 2, "horizontal sup")
    need((h / 2 + 2 * rho) ** 2 + (F(7, 8) + 2 * rho) ** 2 < (F(101, 100) + 3 * rho) ** 2, "diagonal sup")
    need(F(4, 500) + F(1, 40) == F(33, 1000), "tilt sum")
    need(2 + 3 / F(1033, 1000) == F(5066, 1033) and F(5066, 1033) > V, "rank arithmetic")
    tex_tilt = []
    for (r, j, x, y) in cs:
        t = F(j + 1, 500) if r % 2 == 0 else F(j + 1, 500) + F(1, 40)
        need(t <= F(33, 1000), "tex tilt bound")
        tex_tilt.append(str(t))
    res["E2_tex_argument"] = {"per_square_tilt_bound_from_tex_paths": tex_tilt,
                              "L_lower": "5066/1033", "L_lower_float": float(F(5066, 1033)),
                              "result": "every inequality of the tex proof holds exactly"}

    # E3: own conservative screen (different kernels) on the boxes
    scr = graph_screen(boxes, V)
    need(scr["excluded"], "own screen does not exclude the control boxes")
    need(all(t is not None and F(t) < F(33, 1000) for t in scr["tilt_up"]), "own tilts exceed tex bound")
    # the same width bounds also violate accepted count theorems (alternative consumers):
    # CM9: some width > 2289/2000; H16-R3: >=2 widths > 5479/5000; H16W105: >=3 widths > 21/20
    Wl = scr["W"]
    alt = {"CM9_violated": max(Wl) <= F(2289, 2000),
           "H16R3_violated": sum(1 for x in Wl if x > F(5479, 5000)) <= 1,
           "H16W105_violated": sum(1 for x in Wl if x > F(21, 20)) <= 2}
    need(all(alt.values()), "alternative consumers")
    res["E3a_alternative_consumers"] = alt
    res["E3_own_screen"] = {"L_lower": str(scr["L_lower"]), "L_lower_float": float(scr["L_lower"]),
                            "excluded": scr["excluded"], "max_tilt_up_float": max(scr["tilt_up_float_display"]),
                            "W_sorted_float_display": scr["W_sorted_float_display"][:5]}
    # robustness display (not a claim): larger radii
    rob = {}
    for rr in (F(1, 1000), F(1, 100)):
        bx = [(x - rr, x + rr, y - rr, y + rr) for (_, _, x, y) in cs]
        try:
            s2 = graph_screen(bx, V)
            rob[str(rr)] = {"L_lower_float": float(s2["L_lower"]), "excluded": s2["excluded"]}
        except AssertionError as e:
            rob[str(rr)] = {"error": str(e)}
    res["E3b_radius_display"] = rob
    return res


# ============================================================ F: E1V positive controls
def part_F():
    res = {}
    for name, loader in (("E1V_lp_branch_rational", load_e1v_lp), ("E1V_half_angle_certificate", load_e1v_tau)):
        L, sq = loader()
        need(L == V, "E1V side")
        verify_packing(L, sq)
        boxes = [(x, x, y, y) for (x, y, _, _) in sq]
        scr = graph_screen(boxes, L)
        need(not scr["excluded"], "own screen EXCLUDES the legal E1V packing")
        w = [abs(c) + abs(s) for (_, _, c, s) in sq]
        need(all(wi <= Wi for wi, Wi in zip(w, scr["W"])), "true width exceeds proved bound W_i")
        # pointwise lemma checks on the actual packing
        min_pair = None
        for i, j in combinations(range(17), 2):
            (x1, y1, c1, s1), (x2, y2, c2, s2) = sq[i], sq[j]
            slack = 4 * ((x1 - x2) ** 2 + (y1 - y2) ** 2) - (1 + rel_width(c1, s1, c2, s2)) ** 2
            need(slack >= 0, "E1V violates SAT distance inequality")
            if min_pair is None or slack < min_pair[0]:
                min_pair = (slack, i, j)
        min_wall = None
        for i, (x, y, c, s) in enumerate(sq):
            sl = 2 * min(x, y, L - x, L - y) - w[i]
            need(sl >= 0, "E1V violates wall inequality")
            if min_wall is None or sl < min_wall[0]:
                min_wall = (sl, i)
        chain, _ = rank_chain(L, sq)
        n_bounded = sum(1 for t in scr["tilt_up"] if t is not None)
        res[name] = {"admissible_exact_clip": True, "excluded": scr["excluded"],
                     "L_lower_float": float(scr["L_lower"]),
                     "squares_with_certified_tilt_bound": n_bounded,
                     "max_certified_tilt_up_float": max(t for t in scr["tilt_up_float_display"] if t is not None),
                     "true_width_le_W_all": True,
                     "min_pair_slack_float": float(min_pair[0]), "min_pair": [min_pair[1], min_pair[2]],
                     "min_wall_slack_float": float(min_wall[0]), "min_wall_square": min_wall[1],
                     "rank_chain": chain}
    return res


def main():
    OUT["object"] = "research/master/orientation-path-20260924 @ c73df17 (identical at origin/main 10e8a54)"
    OUT["A_lemma"] = part_A()
    print("A lemma/metric/wall checks PASS")
    OUT["C_rank"] = part_C()
    print("C rank checks PASS")
    OUT["D_lens"] = part_D()
    print("D lens control PASS")
    OUT["E_control"] = part_E()
    print("E 17-centre control PASS: own L_lower = %.6f > V" % OUT["E_control"]["E3_own_screen"]["L_lower_float"])
    OUT["F_E1V"] = part_F()
    print("F E1V positive controls PASS (not excluded, true widths within bounds)")

    def conv(o):
        if isinstance(o, F):
            return str(o)
        if isinstance(o, dict):
            return {k: conv(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [conv(v) for v in o]
        return o

    OUT["status"] = "PASS"
    with open(HERE / "audit_check_output.json", "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(conv(OUT), indent=1, sort_keys=True) + "\n")
    print("ORIENT-PATH AUDIT CHECKS PASS")


if __name__ == "__main__":
    main()
