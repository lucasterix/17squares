#!/usr/bin/env python3
"""orient-path-audit-check: independent exact checks for the non-author check of the
orient-path audit of research/master/orientation-path-20260924/ORIENTATION_PATH.tex.

Replay (repository root, Python 3.12 stdlib, never -O):
    python teams/team-b/runs/20260924-06/orient-path-audit-check/oc_check.py
Expected last line: ORIENT-PATH CHECK PASS. Writes oc_check_output.json (LF).

Kernels (deliberately not the audit's):
  S  SAT inequality via the exact Minkowski sum K = A0 + B0 (hull of 16 vertex sums):
     every facet of K is parallel to an edge of A or B and lies at distance (1+w)/2 from 0,
     so the inradius of K is (1+w)/2; contact configurations are generated ON the boundary
     of K along random rational rays and confirmed by exact clipping (area 0; area > 0 after
     a 1e-6 inward move).
  R  mixed-rank chain executed step by step on both E1V rationalisations and on random
     exact admissible small packings (N=5,k=3 and N=10,k=4); every inequality of the chain
     is checked separately; sorted-bound lemma random test.
  C  rational 17-centre control: the hand inequalities of the tex, exactly.
  P  named-consumer proposal inputs: pinned probe files at cfe8ee49 (git show, read-only),
     n_fail versus recorded fails, wall distance of the recorded cells; E1V width counts.
Floats appear only in the random generator (discovery) and in display fields.
"""
from fractions import Fraction as F
import gzip
import hashlib
import io
import json
import os
import random
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
V = F(11689, 2500)
OUT = {}


def need(cond, msg):
    if not cond:
        raise RuntimeError('CHECK FAILED: ' + msg)


# ---------------- exact geometry ----------------
def rot_from_u(u):
    u = F(u)
    d = 1 + u * u
    return ((1 - u * u) / d, 2 * u / d)


def square(cx, cy, c, s):
    pts = []
    for (x, y) in ((F(-1, 2), F(-1, 2)), (F(1, 2), F(-1, 2)), (F(1, 2), F(1, 2)), (F(-1, 2), F(1, 2))):
        pts.append((cx + c * x - s * y, cy + s * x + c * y))
    return pts  # CCW


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def clip(subject, clipper):
    out = list(subject)
    n = len(clipper)
    for i in range(n):
        a, b = clipper[i], clipper[(i + 1) % n]
        inp, out = out, []
        if not inp:
            break
        m = len(inp)
        for j in range(m):
            p, q = inp[j], inp[(j + 1) % m]
            sp, sq = cross(a, b, p), cross(a, b, q)
            if sp >= 0:
                out.append(p)
            if (sp > 0 and sq < 0) or (sp < 0 and sq > 0):
                t = sp / (sp - sq)
                out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def area(poly):
    if len(poly) < 3:
        return F(0)
    s = F(0)
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        s += x1 * y2 - x2 * y1
    return s / 2


def overlap_area(P, Q):
    return area(clip(P, Q))


def hull(points):
    pts = sorted(set(points))
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def width(c, s):
    return abs(c) + abs(s)


# ---------------- S: SAT inequality ----------------
def minkowski_facets(ca, sa, cb, sb):
    A0 = square(F(0), F(0), ca, sa)
    B0 = square(F(0), F(0), cb, sb)
    K = hull([(a[0] + b[0], a[1] + b[1]) for a in A0 for b in B0])
    crel = ca * cb + sa * sb
    srel = sa * cb - ca * sb
    w = width(crel, srel)
    t = (1 + w) / 2
    normals = [(ca, sa), (-sa, ca), (cb, sb), (-sb, cb)]
    facets = []
    for i in range(len(K)):
        P, Q = K[i], K[(i + 1) % len(K)]
        d = (Q[0] - P[0], Q[1] - P[1])
        cr = P[0] * Q[1] - P[1] * Q[0]
        need(cr > 0, 'origin not strictly inside K')
        par = [nv for nv in normals if nv[0] * d[0] + nv[1] * d[1] == 0]
        need(par, 'facet of K not parallel to an edge of A or B')
        need(cr * cr == t * t * (d[0] ** 2 + d[1] ** 2), 'facet distance != (1+w)/2')
        # outward unit normal: rotate d by -90 degrees and normalise with a rational unit normal
        nv = par[0]
        if nv[0] * (P[0]) + nv[1] * (P[1]) < 0:
            nv = (-nv[0], -nv[1])
        need(nv[0] * P[0] + nv[1] * P[1] == t, 'support along facet normal != (1+w)/2')
        facets.append(nv)
    return K, facets, w, t


def check_S():
    rng = random.Random(20260924)
    res = {}
    # S1: inradius identity for structured and random rotation pairs
    us = [F(0), F(1, 10**7), F(1, 3), F(1, 2), F(2, 5), F(41, 100), F(4143, 10000), F(-1, 3), F(1, 1)]
    n_pairs = 0
    n8 = n4 = 0
    for ua in us:
        for ub in us:
            ca, sa = rot_from_u(ua)
            cb, sb = rot_from_u(ub)
            K, facets, w, t = minkowski_facets(ca, sa, cb, sb)
            n_pairs += 1
            if len(K) == 8:
                n8 += 1
            elif len(K) == 4:
                n4 += 1
                need(w == 1, '4-gon K only for delta = 0')
            else:
                raise RuntimeError('unexpected K vertex count %d' % len(K))
    for _ in range(300):
        ua = F(rng.randint(-1000, 1000), 1000)
        ub = F(rng.randint(-1000, 1000), 1000)
        ca, sa = rot_from_u(ua)
        cb, sb = rot_from_u(ub)
        K, facets, w, t = minkowski_facets(ca, sa, cb, sb)
        n_pairs += 1
        n8 += len(K) == 8
        n4 += len(K) == 4
    res['S1_inradius_pairs'] = n_pairs
    res['S1_octagons'] = n8
    res['S1_squares_delta0'] = n4
    # S2: facet-normal contact (vertex-to-edge or edge-to-edge) is tight; 1e-6 inward overlaps
    eps = F(1, 10**6)
    n_contact = 0
    for (ua, ub) in [(F(0), F(0)), (F(0), F(1, 3)), (F(1, 2), F(0)), (F(0), F(41, 100)), (F(1, 3), F(-1, 3)), (F(0), F(4143, 10000))]:
        ca, sa = rot_from_u(ua)
        cb, sb = rot_from_u(ub)
        K, facets, w, t = minkowski_facets(ca, sa, cb, sb)
        A = square(F(0), F(0), ca, sa)
        for nv in facets:
            B = square(t * nv[0], t * nv[1], cb, sb)
            need(overlap_area(A, B) == 0, 'contact at facet distance overlaps')
            Bin = square((t - eps) * nv[0], (t - eps) * nv[1], cb, sb)
            need(overlap_area(A, Bin) > 0, 'moving 1e-6 inward does not overlap')
            n_contact += 1
    res['S2_facet_contacts'] = n_contact
    # S3: boundary of K along random rational rays: every contact configuration satisfies r >= (1+w)/2
    n_ray = 0
    min_slack = None
    vv = ev = 0
    for _ in range(400):
        ca, sa = rot_from_u(F(rng.randint(-1000, 1000), 1000))
        cb, sb = rot_from_u(F(rng.randint(-1000, 1000), 1000))
        K, facets, w, t = minkowski_facets(ca, sa, cb, sb)
        d = (F(rng.randint(-1000, 1000), 997), F(rng.randint(-1000, 1000), 991))
        if d == (0, 0):
            continue
        # ray parameter to boundary: min over facets with n.d > 0 of t/(n.d)
        lam = min(t / (nv[0] * d[0] + nv[1] * d[1]) for nv in facets if nv[0] * d[0] + nv[1] * d[1] > 0)
        q = (lam * d[0], lam * d[1])
        A = square(F(0), F(0), ca, sa)
        B = square(q[0], q[1], cb, sb)
        need(overlap_area(A, B) == 0, 'boundary point of K gives overlap')
        sh = 1 - F(1, 10**6)
        need(overlap_area(A, square(sh * q[0], sh * q[1], cb, sb)) > 0, 'point inside K gives no overlap')
        r2 = q[0] ** 2 + q[1] ** 2
        slack = r2 - t * t
        need(slack >= 0, 'SAT inequality violated at a contact configuration')
        if min_slack is None or slack < min_slack:
            min_slack = slack
        # classify: is some vertex of B on the boundary line of A's edge (vertex contact) and vice versa
        vA = sum(1 for p in B if max(abs((p[0]) * ca + p[1] * sa), abs(-p[0] * sa + p[1] * ca)) == F(1, 2))
        vB = sum(1 for p in A if max(abs((p[0] - q[0]) * cb + (p[1] - q[1]) * sb), abs(-(p[0] - q[0]) * sb + (p[1] - q[1]) * cb)) == F(1, 2))
        if vA + vB >= 2:
            ev += 1
        n_ray += 1
    res['S3_boundary_contacts'] = n_ray
    res['S3_min_r2_minus_bound2'] = str(min_slack)
    res['S3_contacts_with_two_or_more_vertex_contacts'] = ev
    # S4: random disjoint pairs (clipping decides), inequality holds
    n_dis = n_all = 0
    for _ in range(600):
        ca, sa = rot_from_u(F(rng.randint(-1000, 1000), 1000))
        cb, sb = rot_from_u(F(rng.randint(-1000, 1000), 1000))
        q = (F(rng.randint(-1500, 1500), 1000), F(rng.randint(-1500, 1500), 1000))
        A = square(F(0), F(0), ca, sa)
        B = square(q[0], q[1], cb, sb)
        n_all += 1
        if overlap_area(A, B) == 0:
            n_dis += 1
            w = width(ca * cb + sa * sb, sa * cb - ca * sb)
            need(4 * (q[0] ** 2 + q[1] ** 2) >= (1 + w) ** 2, 'random disjoint pair violates SAT inequality')
    res['S4_random_pairs'] = n_all
    res['S4_disjoint'] = n_dis
    # S5: B(z) inverse: w(t) <= z iff t <= B(z) on sample rationals via w^2 = 1 + sin 2t (display only)
    return res


# ---------------- R: mixed rank chain ----------------
def open_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1]


def clique_number(ivs):
    ev = []
    for (l, r) in ivs:
        ev.append((l, 1))
        ev.append((r, 0))  # right ends first at ties: open intervals
    ev.sort()
    cur = best = 0
    for _, typ in ev:
        cur += 1 if typ == 1 else -1
        best = max(best, cur)
    return best


def greedy_colour(ivs):
    order = sorted(range(len(ivs)), key=lambda i: ivs[i][0])
    col = {}
    for idx, i in enumerate(order):
        used = {col[j] for j in order[:idx] if open_overlap(ivs[i], ivs[j])}
        c = 0
        while c in used:
            c += 1
        col[i] = c
    return col


def find_clique(ivs, k):
    # a point just right of some left endpoint covered by >= k open intervals
    for (l, r) in ivs:
        members = [j for j, (a, b) in enumerate(ivs) if a <= l < b]
        if len(members) >= k:
            return members[:k]
    return None


def chain_check(sq, L, k):
    """sq: list of (cx, cy, c, s). Verifies containment, runs the chain construction,
    checks every inequality; returns dict."""
    N = len(sq)
    need(N > (k - 1) ** 2, 'hypothesis N > (k-1)^2')
    ws = [width(c, s) for (_, _, c, s) in sq]
    bs = [1 / w for w in ws]
    for (cx, cy, c, s), w in zip(sq, ws):
        need(min(cx, cy, L - cx, L - cy) * 2 >= w, 'square not contained')
        # inner axis square of side 1/w inside the unit square: support 1/2 on edge normals
        b = 1 / w
        for (vx, vy) in ((b / 2, b / 2), (b / 2, -b / 2)):
            m = max(abs(vx * c + vy * s), abs(-vx * s + vy * c))
            need(m == F(1, 2), 'inner square support != 1/2')
    xi = [(cx - b / 2, cx + b / 2) for (cx, _, _, _), b in zip(sq, bs)]
    yi = [(cy - b / 2, cy + b / 2) for (_, cy, _, _), b in zip(sq, bs)]
    for i in range(N):
        for j in range(i + 1, N):
            need(not (open_overlap(xi[i], xi[j]) and open_overlap(yi[i], yi[j])), 'inner squares overlap')
    om = clique_number(xi)
    col = greedy_colour(xi)
    ncol = max(col.values()) + 1
    need(ncol == om, 'greedy colouring does not use omega colours')
    for i in range(N):
        for j in range(i + 1, N):
            if col[i] == col[j]:
                need(not open_overlap(xi[i], xi[j]), 'colour class not independent')
    if om >= k:
        mem = find_clique(xi, k)
        need(mem is not None, 'clique not found')
        coord, ivs, cen = 'y', yi, [sq[i][1] for i in range(N)]
    else:
        classes = {}
        for i in range(N):
            classes.setdefault(col[i], []).append(i)
        big = max(classes.values(), key=len)
        need(len(big) >= k, 'pigeonhole failed')
        mem = big[:k]
        coord, ivs, cen = 'x', xi, [sq[i][0] for i in range(N)]
    for a in range(len(mem)):
        for b in range(a + 1, len(mem)):
            need(not open_overlap(ivs[mem[a]], ivs[mem[b]]), 'chain intervals overlap')
    ch = sorted(mem, key=lambda i: cen[i])
    need(cen[ch[0]] >= ws[ch[0]] / 2 and L - cen[ch[-1]] >= ws[ch[-1]] / 2, 'wall insets')
    for a in range(k - 1):
        need(cen[ch[a + 1]] - cen[ch[a]] >= (bs[ch[a]] + bs[ch[a + 1]]) / 2, 'chain gap')
    val = (ws[ch[0]] + bs[ch[0]]) / 2 + (ws[ch[-1]] + bs[ch[-1]]) / 2 + sum(bs[i] for i in ch[1:-1])
    need(val <= L, 'chain value exceeds L')
    srt = sorted(ws, reverse=True)
    bound = 2 + sum(1 / srt[j] for j in range(k - 2))
    need(bound <= val, 'chain value below sorted bound')
    return {'omega_x': om, 'coord': coord, 'chain_value': float(val), 'sorted_bound': float(bound),
            'L': float(L), 'slack_L_minus_bound': float(L - bound)}


def load_e1v():
    """both E1V rationalisations from the immutable Team B commit 8788a6b (read-only git show)."""
    out = {}
    specs = {'rational': ('teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json',
                          '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70'),
             'halfangle': ('teams/team-b/runs/20260922-01/struct-extremal/e1v_certificate.json',
                           'e6198777246fc43de9e1fbb1d89cb5536de7e23279a77eb88545ec89e81ee6bb')}
    for name, (path, sha) in specs.items():
        b = git_bytes('8788a6b', path)
        need(hashlib.sha256(b).hexdigest() == sha, 'E1V hash ' + name)
        d = json.loads(b.decode('utf-8'))
        if name == 'rational':
            need(F(d['L']) == V, 'E1V side')
            out[name] = [(F(q['x']), F(q['y']), F(q['cos']), F(q['sin'])) for q in d['squares']]
        else:
            need(F(d['V']) == V, 'E1V side')
            sq = []
            for q in d['squares_E1V']:
                c, s = rot_from_u(F(q['half_angle_tangent']))
                sq.append((F(q['cx']), F(q['cy']), c, s))
            out[name] = sq
        need(len(out[name]) == 17, '17 squares')
    return out


def admissible(sq):
    polys = [square(*q) for q in sq]
    for i in range(len(polys)):
        for j in range(i + 1, len(polys)):
            if overlap_area(polys[i], polys[j]) != 0:
                return False
    return True


def random_packing(rng, N, L, tries):
    """discovery: random sequential addition with float prefilter; exact acceptance."""
    placed = []
    polys = []
    t = 0
    while len(placed) < N and t < tries:
        t += 1
        c, s = rot_from_u(F(rng.randint(-200, 200), 200))
        w = width(c, s)
        lo = w / 2
        if 2 * lo > L:
            continue
        cx = lo + (L - 2 * lo) * F(rng.randint(0, 1000), 1000)
        cy = lo + (L - 2 * lo) * F(rng.randint(0, 1000), 1000)
        ok = True
        for (px, py, _, _) in placed:
            if (float(px - cx)) ** 2 + (float(py - cy)) ** 2 < 0.999:
                ok = False
                break
        if not ok:
            continue
        P = square(cx, cy, c, s)
        for (px, py, _, _), Q in zip(placed, polys):
            if (float(px - cx)) ** 2 + (float(py - cy)) ** 2 < 2.01 and overlap_area(P, Q) != 0:
                ok = False
                break
        if ok:
            placed.append((cx, cy, c, s))
            polys.append(P)
    return placed if len(placed) == N else None


def check_R():
    res = {}
    e = load_e1v()
    for name, sq in e.items():
        need(admissible(sq), 'E1V %s not admissible by exact clipping' % name)
        res['E1V_' + name] = chain_check(sq, V, 5)
        ws = [width(c, s) for (_, _, c, s) in sq]
        res['E1V_' + name]['n_width_gt_107_100'] = sum(1 for w in ws if w > F(107, 100))
        res['E1V_' + name]['n_width_gt_5479_5000'] = sum(1 for w in ws if w > F(5479, 5000))
        wide = [(x, y) for (x, y, c, s), w in zip(sq, ws) if w > F(5479, 5000)]
        res['E1V_' + name]['min_wall_dist_of_wide'] = float(min(min(x, y, V - x, V - y) for (x, y) in wide))
    rng = random.Random(17)
    stats = {}
    for (N, k, Llo, Lhi) in ((5, 3, F(290, 100), F(340, 100)), (10, 4, F(410, 100), F(470, 100))):
        got = 0
        min_slack = None
        attempts = 0
        while got < 30 and attempts < 200:
            attempts += 1
            L = Llo + (Lhi - Llo) * F(rng.randint(0, 100), 100)
            sq = random_packing(rng, N, L, 3000)
            if sq is None:
                continue
            r = chain_check(sq, L, k)
            got += 1
            if min_slack is None or r['slack_L_minus_bound'] < min_slack:
                min_slack = r['slack_L_minus_bound']
        stats['N%d_k%d' % (N, k)] = {'packings': got, 'attempts': attempts, 'min_L_minus_bound_display': min_slack}
    res['R_random_packings'] = stats
    # sorted-bound lemma
    for _ in range(2000):
        n = rng.randint(1, 12)
        W = [F(rng.randint(1000, 1414), 1000) for _ in range(n)]
        w = [F(rng.randint(1000, int(x * 1000)), 1000) for x in W]
        sw, sW = sorted(w, reverse=True), sorted(W, reverse=True)
        for j in range(n):
            need(sw[j] <= sW[j], 'sorted-bound lemma')
    res['R_sorted_bound_trials'] = 2000
    # sharpness arithmetic: 16 axis squares at L=4 vs k=5 bound; 17 axis squares at L=5
    grid16 = [(F(i) + F(1, 2), F(j) + F(1, 2), F(1), F(0)) for i in range(4) for j in range(4)]
    need(admissible(grid16), 'grid16')
    need(2 + 3 * F(1) > 4, 'k=5 bound exceeds 4 for the 16-grid (hypothesis N>16 needed)')
    grid17 = [(F(i) + F(1, 2), F(j) + F(1, 2), F(1), F(0)) for i in range(5) for j in range(5)][:17]
    need(admissible(grid17), 'grid17')
    r17 = chain_check(grid17, F(5), 5)
    need(r17['sorted_bound'] == 5.0, 'equality case')
    res['R_grid17_L5'] = r17
    return res


# ---------------- C: rational 17-centre control ----------------
def wlow(t):
    t = F(t)
    return 1 + t - t * t / 2 - t ** 3 / 6


def check_C():
    rho, a, h = F(1, 10000), F(1001, 2000), F(2001, 2000)
    res = {}
    need(wlow(F(1, 500)) > 2 * (a + rho), 'left wall step')
    need(wlow(F(1, 500)) > 2 * (h + 3 * rho) - 1, 'horizontal step')
    diag2 = h * h / 4 + F(49, 64)
    need(diag2 < F(101, 100) ** 2, 'diagonal < 101/100')
    need(diag2 > h * h, 'diagonal > h')
    need(wlow(F(1, 40)) > 2 * (F(101, 100) + 3 * rho) - 1, 'diagonal step')
    need(4 * F(1, 500) + F(1, 40) == F(33, 1000), 'tilt sum')
    need(2 + 3 / F(1033, 1000) == F(5066, 1033) and F(5066, 1033) > V, 'rank contradiction')
    need(8 * rho * rho < 9 * rho * rho, '2 sqrt2 rho < 3 rho')
    need(h - 3 * rho > 1, 'min distance > 1')
    # perturbation bound: |d(p+e1, q+e2) - d(p,q)| <= |e1-e2| <= 2 sqrt2 rho, exact on the boxes
    cen = []
    for r in range(5):
        for j in range(4 if r < 4 else 1):
            cen.append((a + h * (j + F(r % 2, 2)), a + F(7 * r, 8)))
    need(len(cen) == 17, '17 centres')
    minwall = min(min(x - rho, y - rho, V - x - rho, V - y - rho) for (x, y) in cen)
    need(minwall > F(1, 2), 'wall distances > 1/2 in [0,V]^2')
    res['min_wall_distance_over_boxes'] = str(minwall)
    # exact sup/inf of pair distances over boxes (coordinatewise separable): inf |dx|, sup |dx|
    def inf_sup(u, v):
        d = u - v
        lo = max(abs(d) - 2 * rho, F(0))
        return lo, abs(d) + 2 * rho
    min_inf2 = None
    for i in range(17):
        for j in range(i + 1, 17):
            lx, _ = inf_sup(cen[i][0], cen[j][0])
            ly, _ = inf_sup(cen[i][1], cen[j][1])
            v = lx * lx + ly * ly
            if min_inf2 is None or v < min_inf2:
                min_inf2 = v
    need(min_inf2 > 1, 'pairwise box distance > 1')
    res['min_pair_dist2_over_boxes'] = str(min_inf2)
    # the tree used by the hand argument: sup distances of its edges
    def sup2(p, q):
        _, ux = inf_sup(p[0], q[0])
        _, uy = inf_sup(p[1], q[1])
        return ux * ux + uy * uy
    idx = {}
    k = 0
    for r in range(5):
        for j in range(4 if r < 4 else 1):
            idx[(r, j)] = k
            k += 1
    for r in (0, 2):
        for j in range(3):
            need(sup2(cen[idx[(r, j)]], cen[idx[(r, j + 1)]]) < (h + 3 * rho) ** 2, 'horizontal sup')
    for r in (1, 3):
        for j in range(4):
            need(sup2(cen[idx[(r, j)]], cen[idx[(r - 1, j)]]) < (F(101, 100) + 3 * rho) ** 2, 'diagonal sup')
    for r in (0, 2, 4):
        need(cen[idx[(r, 0)]][0] + rho == a + rho, 'first even centre x')
    res['hand_inequalities'] = 'all exact, pass'
    res['L_lower_display'] = float(F(5066, 1033))
    return res


# ---------------- P: proposal inputs ----------------
def git_bytes(commit, path):
    return subprocess.run(['git', '-C', REPO, 'show', '%s:%s' % (commit, path)], check=True, capture_output=True).stdout


def check_P():
    res = {}
    base = 'teams/team-b/runs/20260923-01/h16w/cert/'
    want = {'probe_1070.json.gz': '909155b433a47d06cfe8d330a3539546b83cb6065bb723ec0a7800d38b1519ef',
            'probe_1070_ns32.json.gz': '0de8e84bb0692266764a07f00a7d768566cd259424c8511f51a394b4386bd6b9'}
    OW = F(5479, 10000)
    for fn, sha in want.items():
        b = git_bytes('cfe8ee49', base + fn)
        hx = hashlib.sha256(b).hexdigest()
        need(hx == sha, 'probe hash ' + fn)
        d = json.load(io.TextIOWrapper(gzip.GzipFile(fileobj=io.BytesIO(b)), encoding='utf-8'))
        fails = d['fails']
        pxhi = [F(c['p'][1]) for c in fails]
        pxlo = [F(c['p'][0]) for c in fails]
        res[fn] = {
            'sha256': hx, 'n_fail': d['n_fail'], 'recorded_fails': len(fails),
            'recorded_share': round(len(fails) / d['n_fail'], 4),
            'why': sorted({c['why'] for c in fails}), 'vol': d['stats']['vol'] if 'stats' in d else None,
            'timeout': d['timeout'], 'root': d['root'], 'L': d['L'], 'w1': d['w1'],
            'recorded_px_lo_min': str(min(pxlo)), 'recorded_px_hi_max': str(max(pxhi)),
            'recorded_px_hi_max_display': float(max(pxhi)),
            'recorded_cells_with_px_hi_le_OW': sum(1 for x in pxhi if x <= OW),
            'first_cell_p': fails[0]['p'],
        }
    return res


def main():
    OUT['S_sat_inequality'] = check_S()
    OUT['R_mixed_rank_chain'] = check_R()
    OUT['C_control'] = check_C()
    OUT['P_proposal_inputs'] = check_P()
    with open(os.path.join(HERE, 'oc_check_output.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(OUT, indent=1, sort_keys=True) + '\n')
    print(json.dumps(OUT, indent=1, sort_keys=True))
    print('ORIENT-PATH CHECK PASS')


if __name__ == '__main__':
    main()
