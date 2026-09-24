"""cons-frame geometry helpers, version frame_geom_v1 (own code; Python stdlib only).

Two layers, kept separate:
  * EXACT layer (Fractions): intrusion intervals of closed unit squares into the open depth-1 wall strips,
    exact greedy frame placement (Lemma FE, see LEMMA_FE.tex), exact actual-square check (68 vertices against
    the walls, 136 pairs by the separating-axis test on the 4 edge normals of each pair).
  * FLOAT layer (DISCOVERY / CLASSIFICATION only): the same formulas with stated tolerances, used by the
    zero-CPU census to classify catalogued float structures. Nothing in the float layer is a certificate.

Conventions: squares are closed unit squares c + R(theta)[-1/2,1/2]^2 in the container [0,L]^2; interiors must be
disjoint, contact is allowed.  A FRAME square is an exactly axis-parallel square with an edge on a wall
(wall-flush).  Walls are traversed counter-clockwise, each in its own local frame (u along the wall, v = depth):
  B: u = x,     v = y        R: u = y,     v = L - x
  T: u = L - x, v = L - y    L: u = L - y, v = x
so wall w runs from corner (w-1,w) at u = 0 to corner (w,w+1) at u = L.  The open depth-1 strip of w is
{0 < u < L, 0 < v < 1}.  The intrusion interval of a closed square K into w is the open interval
I_K = u-projection of int(K) intersected with the open strip (empty if that set is empty).
"""
from fractions import Fraction as F
import math

WALLS = ('B', 'R', 'T', 'L')
HALF = F(1, 2)


def to_local(w, x, y, L):
    if w == 'B':
        return x, y
    if w == 'R':
        return y, L - x
    if w == 'T':
        return L - x, L - y
    return L - y, x  # 'L'


def from_local(w, u, v, L):
    if w == 'B':
        return u, v
    if w == 'R':
        return L - v, u
    if w == 'T':
        return L - u, L - v
    return v, L - u


def verts_exact(sq):
    x, y, c, s = sq
    return [(x + c * p - s * q, y + s * p + c * q) for (p, q) in ((-HALF, -HALF), (HALF, -HALF), (HALF, HALF), (-HALF, HALF))]


def verts_float(sq):
    x, y, t = sq
    c, s = math.cos(t), math.sin(t)
    return [(x + c * p - s * q, y + s * p + c * q) for (p, q) in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))]


def clip_interval(poly_uv, depth=1):
    """u-range of the polygon clipped to v <= depth, together with min v; generic (exact or float)."""
    pts = []
    n = len(poly_uv)
    for k in range(n):
        (u1, v1), (u2, v2) = poly_uv[k], poly_uv[(k + 1) % n]
        if v1 <= depth:
            pts.append(u1)
        if (v1 - depth) * (v2 - depth) < 0:
            t = (depth - v1) / (v2 - v1)
            pts.append(u1 + t * (u2 - u1))
    if not pts:
        return None
    return min(pts), max(pts)


def intrusion_exact(sq, w, L):
    """Exact open intrusion interval (lo, hi) of the closed square sq into the open depth-1 strip of wall w,
    or None.  int(K) meets the open strip iff min_v(K) < 1 and max_v(K) > 0 (K has nonempty interior, and
    int(K) is the open convex hull; the strip is open); the projection of the open convex set int(K) & strip
    is the open interval between the min and max of u over the closed polygon K & {0 <= v <= 1}."""
    P = [to_local(w, vx, vy, L) for (vx, vy) in verts_exact(sq)]
    vmin = min(p[1] for p in P)
    vmax = max(p[1] for p in P)
    if not (vmin < 1 and vmax > 0):
        return None
    # clip to 0 <= v <= 1 (the square lies in the container in all exact uses, so v >= 0 already;
    # clip anyway for safety)
    Q = clip_poly(P, 1, upper=True)
    Q = clip_poly(Q, 0, upper=False)
    us = [p[0] for p in Q]
    return min(us), max(us)


def clip_poly(P, level, upper):
    """Sutherland-Hodgman clip of polygon P (list of (u,v)) to v <= level (upper) or v >= level."""
    out = []
    n = len(P)
    inside = (lambda p: p[1] <= level) if upper else (lambda p: p[1] >= level)
    for k in range(n):
        a, b = P[k], P[(k + 1) % n]
        ia, ib = inside(a), inside(b)
        if ia:
            out.append(a)
        if ia != ib:
            t = (level - a[1]) / (b[1] - a[1])
            out.append((a[0] + t * (b[0] - a[0]), level))
    return out


def intrusion_float(sq, w, L, tol=1e-9):
    P = [to_local(w, vx, vy, L) for (vx, vy) in verts_float(sq)]
    vmin = min(p[1] for p in P)
    vmax = max(p[1] for p in P)
    if not (vmin < 1 - tol and vmax > tol):
        return None
    Q = clip_poly(P, 1.0, upper=True)
    Q = clip_poly(Q, 0.0, upper=False)
    if not Q:
        return None
    us = [p[0] for p in Q]
    lo, hi = min(us), max(us)
    if hi - lo <= tol:
        return None
    return lo, hi


# ---------------------------------------------------------------- exact actual-square check
def exact_check(L, sqs):
    """Own exact check: returns (min_wall_margin, min_pair_gap, worst_pair); feasible iff both >= 0."""
    V = [verts_exact(s) for s in sqs]
    wmin = min(min(vx, vy, L - vx, L - vy) for vs in V for (vx, vy) in vs)
    pmin, wp = None, None
    n = len(sqs)
    for i in range(n):
        for j in range(i + 1, n):
            best = None
            for (ax, ay) in ((sqs[i][2], sqs[i][3]), (-sqs[i][3], sqs[i][2]), (sqs[j][2], sqs[j][3]), (-sqs[j][3], sqs[j][2])):
                pa = [vx * ax + vy * ay for (vx, vy) in V[i]]
                pb = [vx * ax + vy * ay for (vx, vy) in V[j]]
                g = max(min(pb) - max(pa), min(pa) - max(pb))
                if best is None or g > best:
                    best = g
            if pmin is None or best < pmin:
                pmin, wp = best, [i, j]
    return wmin, pmin, wp


def float_residuals(L, sqs):
    V = [verts_float(s) for s in sqs]
    wmin = min(min(vx, vy, L - vx, L - vy) for vs in V for (vx, vy) in vs)
    pmin = math.inf
    n = len(sqs)
    for i in range(n):
        for j in range(i + 1, n):
            dx, dy = sqs[j][0] - sqs[i][0], sqs[j][1] - sqs[i][1]
            if dx * dx + dy * dy >= 2.0 + 1e-9:
                continue
            best = -math.inf
            for t in (sqs[i][2], sqs[j][2]):
                c, s = math.cos(t), math.sin(t)
                for (ax, ay) in ((c, s), (-s, c)):
                    pa = [vx * ax + vy * ay for (vx, vy) in V[i]]
                    pb = [vx * ax + vy * ay for (vx, vy) in V[j]]
                    g = max(min(pb) - max(pa), min(pa) - max(pb))
                    best = max(best, g)
            pmin = min(pmin, best)
    return wmin, pmin


# ---------------------------------------------------------------- exact greedy frame placement (Lemma FE)
def free_positions(intervals, s, e):
    """Closed set of left endpoints a in [s, e-1] with (a, a+1) disjoint from every open interval (lo, hi):
    returned as a sorted list of closed intervals [p, q].  Forbidden a: lo - 1 < a < hi."""
    segs = [(s, e - 1)] if e - 1 >= s else []
    for (lo, hi) in intervals:
        a0, a1 = lo - 1, hi  # forbidden open interval (a0, a1)
        new = []
        for (p, q) in segs:
            if a1 <= p or a0 >= q:
                new.append((p, q))
                continue
            if p <= a0:
                new.append((p, a0))
            if a1 <= q:
                new.append((a1, q))
        segs = new
    return sorted(segs)


def greedy_place(intervals, s, e, n):
    """Leftmost greedy placement of n unit intervals [a, a+1], pairwise interior-disjoint, with a in the free
    set; returns the list of a's or None if fewer than n fit.  Greedy-leftmost is optimal for a single line
    (exchange argument: see LEMMA_FE.tex, Lemma 2)."""
    segs = free_positions(intervals, s, e)
    out = []
    cur = None  # next square must have a >= cur
    for _ in range(n):
        placed = False
        for (p, q) in segs:
            a = p if cur is None else max(p, cur)
            if a <= q:
                out.append(a)
                cur = a + 1
                placed = True
                break
        if not placed:
            return None
    return out


CORNERS = (('L', 'B'), ('B', 'R'), ('R', 'T'), ('T', 'L'))  # (wall ending at the corner, wall starting at it)


def place_frame_exact(core, L, counts, corners):
    """core: list of exact squares (x, y, c, s); counts: dict wall -> number m_w of NON-corner frame squares;
    corners: dict (w_end, w_start) -> 'sq' (corner square present) | w (empty, owned by wall w) | None (empty,
    owner chosen by enumeration).  Returns (list of frame squares, info) or (None, info).
    Exactness: every interval, position and square is a Fraction; the result is re-checked by exact_check by
    the caller (Lemma FE is never trusted for admission)."""
    intr = {w: [] for w in WALLS}
    for sq in core:
        for w in WALLS:
            I = intrusion_exact(sq, w, L)
            if I is not None:
                intr[w].append(I)
    free_corner = [cn for cn in CORNERS if corners.get(cn) is None]
    best = None
    for mask in range(1 << len(free_corner)):
        own = dict(corners)
        for b, cn in enumerate(free_corner):
            own[cn] = cn[0] if (mask >> b) & 1 else cn[1]
        frame = []
        ok = True
        for cn in CORNERS:
            if own[cn] == 'sq':
                w = cn[1]  # the corner square is the square [0,1] on the starting wall cn[1]
                I_list = intr[w]
                if any(lo < 1 and hi > 0 for (lo, hi) in I_list):
                    ok = False
                    break
                x, y = from_local(w, HALF, HALF, L)
                frame.append((x, y, F(1), F(0), 'corner', cn))
        if not ok:
            continue
        for w in WALLS:
            cprev = [cn for cn in CORNERS if cn[1] == w][0]
            cnext = [cn for cn in CORNERS if cn[0] == w][0]
            s = F(0) if own[cprev] == w else F(1)
            e = L if own[cnext] == w else L - 1
            pos = greedy_place(intr[w], s, e, counts[w])
            if pos is None:
                ok = False
                break
            for a in pos:
                x, y = from_local(w, a + HALF, HALF, L)
                frame.append((x, y, F(1), F(0), 'wall', w))
        if ok:
            best = (frame, own)
            break
    if best is None:
        return None, {'intrusions': {w: len(intr[w]) for w in WALLS}}
    return best[0], {'owners': {'%s%s' % cn: best[1][cn] for cn in CORNERS}, 'intrusions': {w: len(intr[w]) for w in WALLS}}


# ---------------------------------------------------------------- float classification (census)
def classify_float(L, sqs, tol_ang=1e-6, tol_pos=1e-6, tol_int=1e-9):
    """Frame analysis of a float structure (discovery-level classification, stated tolerances).
    sqs: list of (x, y, theta).  Returns dict with frame squares per wall, words, count vector, relocation."""
    n = len(sqs)
    info = []
    for i, (x, y, t) in enumerate(sqs):
        q = math.pi / 2
        f = t - q * round(t / q)
        axis = abs(f) <= tol_ang
        flush = set()
        if axis:
            if abs(y - 0.5) <= tol_pos:
                flush.add('B')
            if abs(L - x - 0.5) <= tol_pos:
                flush.add('R')
            if abs(L - y - 0.5) <= tol_pos:
                flush.add('T')
            if abs(x - 0.5) <= tol_pos:
                flush.add('L')
        info.append({'axis': axis, 'flush': flush, 'fold_deg': abs(f) * 180 / math.pi})
    words = {}
    wordsq = {}
    intr = {}
    for w in WALLS:
        items = []
        for i, sq in enumerate(sqs):
            I = intrusion_float(sq, w, L, tol_int)
            if I is not None:
                items.append((I[0], I[1], i))
        items.sort()
        intr[w] = items
        words[w] = ''.join('F' if w in info[i]['flush'] else 'c' for (_, _, i) in items)
        wordsq[w] = [i for (_, _, i) in items]
    frame = sorted(i for i in range(n) if info[i]['flush'])
    corners = {}
    for cn in CORNERS:
        a, b = cn
        corners[a + b] = any(a in info[i]['flush'] and b in info[i]['flush'] for i in range(n))
    counts = {w: sum(1 for i in range(n) if w in info[i]['flush']) for w in WALLS}
    axis_n = sum(1 for d in info if d['axis'])
    # loose-square relocation (greedy): can a non-frame square be removed and re-placed as a frame square
    # with every other square fixed?  (float, tolerance tol_int; classification only)
    reloc_single = {}
    for i in range(n):
        if info[i]['flush']:
            continue
        ok = []
        for w in WALLS:
            ints = [(lo + tol_int, hi - tol_int) for (lo, hi, j) in intr[w] if j != i]
            segs = free_positions_float(ints, 0.0, L)
            if segs:
                ok.append(w)
        reloc_single[i] = ok
    # greedy simultaneous relocation ("slide to the nearest wall slot"): repeatedly take the non-frame square
    # whose nearest admissible frame position (centre distance) is closest, and move it there
    cur = list(sqs)
    moved = []
    todo = set(int(k) for k in reloc_single if reloc_single[k])
    while todo:
        best = None
        for i in sorted(todo):
            for w in WALLS:
                ints = []
                for j, sq in enumerate(cur):
                    if j == i:
                        continue
                    I = intrusion_float(sq, w, L, tol_int)
                    if I is not None:
                        ints.append((I[0] + tol_int, I[1] - tol_int))
                segs = free_positions_float(ints, 0.0, L)
                cu, cv = to_local(w, cur[i][0], cur[i][1], L)
                for (p, q) in segs:
                    a = min(max(cu - 0.5, p), q)
                    d = math.hypot(a + 0.5 - cu, 0.5 - cv)
                    if best is None or d < best[0]:
                        best = (d, i, w, a)
        if best is None:
            break
        d, i, w, a = best
        x, y = from_local(w, a + 0.5, 0.5, L)
        cur[i] = (x, y, 0.0)
        moved.append({'square': i, 'wall': w, 'u': a, 'dist': d})
        todo.discard(i)
        # a square that is no longer relocatable is dropped in the next round automatically (no segment)
    reloc_cfg = cur
    return {'frame': frame, 'f': len(frame), 'k': n - len(frame), 'axis_total': axis_n, 'counts': counts,
            'corners': corners, 'words': words, 'word_squares': wordsq,
            'core_fold_deg': sorted((round(info[i]['fold_deg'], 3) for i in range(n) if not info[i]['flush']), reverse=True),
            'reloc_single': {str(k): v for k, v in reloc_single.items() if v},
            'reloc_greedy': moved, 'f_reloc_greedy': len(frame) + len(moved), 'reloc_cfg': reloc_cfg}


def free_positions_float(intervals, s, e):
    segs = [(s, e - 1.0)] if e - 1.0 >= s else []
    for (lo, hi) in intervals:
        a0, a1 = lo - 1.0, hi
        new = []
        for (p, q) in segs:
            if a1 <= p or a0 >= q:
                new.append((p, q))
                continue
            if p <= a0:
                new.append((p, a0))
            if a1 <= q:
                new.append((a1, q))
        segs = new
    return sorted(segs)


# ---------------------------------------------------------------- D4 canonical form of words / count vectors
def d4_images(words, corners):
    """words: dict wall -> word (CCW traversal); corners: dict 'LB','BR','RT','TL' -> bool.
    Rotation cycles (B,R,T,L); reflection reverses the wall order and every word."""
    seq = [words[w] for w in WALLS]
    cor = [corners['LB'], corners['BR'], corners['RT'], corners['TL']]  # corner at the START of B,R,T,L
    out = []
    for r in range(4):
        s1 = seq[r:] + seq[:r]
        c1 = cor[r:] + cor[:r]
        out.append((tuple(s1), tuple(c1)))
        # reflection: reverse traversal. New wall order B', R', T', L' = B, L, T, R (reversed), words reversed;
        # the corner at the start of wall X' is the corner at the END of X.
        s2 = [s1[0][::-1], s1[3][::-1], s1[2][::-1], s1[1][::-1]]
        # end corners of (B, L, T, R) in s1 order: end of B = start of R = c1[1]; end of L = start of B = c1[0];
        # end of T = start of L = c1[3]; end of R = start of T = c1[2]
        c2 = [c1[1], c1[0], c1[3], c1[2]]
        out.append((tuple(s2), tuple(c2)))
    return out


def canonical(words, corners):
    """Canonical (lexicographically minimal) D4 image; the count vector is derived from it."""
    imgs = d4_images(words, corners)
    key = lambda im: (tuple(-w.count('F') for w in im[0]), tuple(not c for c in im[1]), im[0])
    best = min(imgs, key=key)
    cnt = tuple(w.count('F') for w in best[0])
    return {'words': dict(zip(WALLS, best[0])), 'corners_at_start': dict(zip(WALLS, best[1])),
            'counts': dict(zip(WALLS, cnt)), 'n_corners': sum(best[1]),
            'vector': 'B%dR%dT%dL%d/c%d%d%d%d' % (cnt + tuple(int(c) for c in best[1]))}


def canonical_vector(counts, corners_at_start):
    """Canonical count vector only (D4), from counts (incl. corners) and corner flags at the start of each wall."""
    words = {w: 'F' * counts[w] for w in WALLS}
    cor = {'LB': corners_at_start['B'], 'BR': corners_at_start['R'], 'RT': corners_at_start['T'], 'TL': corners_at_start['L']}
    return canonical(words, cor)['vector']


# ---------------------------------------------------------------- float capacity analysis (census; classification)
def wall_caps_float(core, L, tol=1e-8):
    """For a float core (list of (x,y,theta)), per wall the sorted intrusion intervals (shrunk by tol)."""
    intr = {}
    for w in WALLS:
        its = []
        for sq in core:
            I = intrusion_float(sq, w, L, 1e-12)
            if I is not None and I[1] - I[0] > 2 * tol:
                its.append((I[0] + tol, I[1] - tol))
        intr[w] = its
    return intr


def greedy_count_float(intervals, s, e, tol=1e-8):
    """Maximum number of pairwise interior-disjoint unit intervals [a,a+1] in [s-tol, e+tol] avoiding the open
    intervals (leftmost greedy; optimal on a line)."""
    segs = free_positions_float(intervals, s - tol, e + tol)
    cnt, cur = 0, None
    while True:
        placed = False
        for (p, q) in segs:
            a = p if cur is None else max(p, cur)
            if a <= q:
                cnt += 1
                cur = a + 1
                placed = True
                break
        if not placed:
            return cnt


def corner_free_float(intervals, tol=1e-8):
    return not any(lo < 1 - tol and hi > tol for (lo, hi) in intervals)


def feasible_vectors_float(core, L, f_target, tol=1e-8, delta=1e-6):
    """All D4-canonical count vectors with exactly f_target frame squares that can be placed around the float
    core (per wall counts incl. corners, corner flags).  Classification only.  An EMPTY corner owned by wall w
    lets w's squares enter the corner cell but keeps them at least delta away from the corner position
    (otherwise the square would be a corner square); tol << delta, so float noise cannot create an 'empty
    corner' vector without real slack of about delta."""
    intr = wall_caps_float(core, L, tol)
    cfree = {cn: corner_free_float(intr[cn[1]], tol) for cn in CORNERS}
    out = {}
    best_total = 0
    # corner state per corner: 'sq' (occupied), or owner cn[0] / cn[1]
    import itertools
    for states in itertools.product(*[('sq', cn[0], cn[1]) for cn in CORNERS]):
        own = dict(zip(CORNERS, states))
        if any(own[cn] == 'sq' and not cfree[cn] for cn in CORNERS):
            continue
        caps = {}
        for w in WALLS:
            cprev = [cn for cn in CORNERS if cn[1] == w][0]
            cnext = [cn for cn in CORNERS if cn[0] == w][0]
            s = delta if own[cprev] == w else 1.0
            e = L - delta if own[cnext] == w else L - 1.0
            caps[w] = greedy_count_float(intr[w], s, e, tol)
        occ = [own[cn] == 'sq' for cn in CORNERS]
        tot_max = sum(caps.values()) + sum(occ)
        best_total = max(best_total, tot_max)
        need = f_target - sum(occ)
        if need < 0 or need > sum(caps.values()):
            continue
        # enumerate distributions m_w <= caps[w] with sum = need
        for mB in range(min(caps['B'], need) + 1):
            for mR in range(min(caps['R'], need - mB) + 1):
                for mT in range(min(caps['T'], need - mB - mR) + 1):
                    mL = need - mB - mR - mT
                    if mL < 0 or mL > caps['L']:
                        continue
                    m = {'B': mB, 'R': mR, 'T': mT, 'L': mL}
                    # counts incl. corners: corner at start of w is CORNERS[k] with cn[1]==w, at end cn[0]==w
                    cnt = {}
                    for w in WALLS:
                        cprev = [cn for cn in CORNERS if cn[1] == w][0]
                        cnext = [cn for cn in CORNERS if cn[0] == w][0]
                        cnt[w] = m[w] + (own[cprev] == 'sq') + (own[cnext] == 'sq')
                    cstart = {w: own[[cn for cn in CORNERS if cn[1] == w][0]] == 'sq' for w in WALLS}
                    v = canonical_vector(cnt, cstart)
                    out[v] = out.get(v, 0) + 1
    return sorted(out), best_total


def capacity_classify_float(L, sqs, tol_ang=1e-6, tol=1e-8):
    """Census classification with LOOSE squares treated explicitly.
    T = squares tilted by more than tol_ang (after folding mod pi/2); A = the axis squares.
    G(T) = maximum number of frame squares placeable around T.  If G(T) >= |A| every axis square can be a
    wall-flush frame square simultaneously (frame-complete) and f = |A|; otherwise the axis squares that are not
    wall-flush in the export are kept in the core.  Loose tilted squares: t in T is RELOCATABLE if
    G(T minus t) >= |A| + 1 (then an f = |A|+1 frame exists around the 16-|A| remaining tilted squares).
    Returns the frame range and the D4-canonical feasible count vectors for each realisable f."""
    q = math.pi / 2
    T, A = [], []
    for i, (x, y, t) in enumerate(sqs):
        f = t - q * round(t / q)
        (A if abs(f) <= tol_ang else T).append(i)
    core = [sqs[i] for i in T]
    vecsA, GT = feasible_vectors_float(core, L, len(A), tol)
    res = {'n_tilted': len(T), 'n_axis': len(A), 'G_T': GT, 'frame_complete': GT >= len(A)}
    if GT >= len(A):
        res['f_min'] = len(A)
        res['vectors'] = {str(len(A)): vecsA}
    else:
        # keep non-flush axis squares in the core
        cl = classify_float(L, sqs)
        fr = set(cl['frame'])
        core2 = [sqs[i] for i in range(len(sqs)) if i not in fr]
        v2, _ = feasible_vectors_float(core2, L, len(fr), tol)
        res['f_min'] = len(fr)
        res['vectors'] = {str(len(fr)): v2}
        res['interior_axis'] = [i for i in A if i not in fr]
    reloc = []
    if res['frame_complete']:
        # iterated relocation of loose tilted squares: repeatedly replace a tilted square t by one more frame
        # square when G(T_cur - t) >= f_cur + 1 (first such t in index order); record the vectors at each f
        Tcur, fcur = list(T), len(A)
        changed = True
        while changed:
            changed = False
            for t in Tcur:
                core_t = [sqs[i] for i in Tcur if i != t]
                v1, g1 = feasible_vectors_float(core_t, L, fcur + 1, tol)
                if g1 >= fcur + 1 and v1:
                    reloc.append(t)
                    Tcur = [i for i in Tcur if i != t]
                    fcur += 1
                    res['vectors'][str(fcur)] = v1
                    changed = True
                    break
        res['core_after_relocation'] = Tcur
    res['relocatable_tilted'] = reloc
    res['f_max'] = max(int(k) for k in res['vectors']) if res['vectors'] else res['f_min']
    # representative vector per f: the feasible vector with the most corners (ties: canonical string order)
    res['representative'] = {k: (max(v, key=lambda s: (sum(int(ch) for ch in s.split('/c')[1]), [-ord(ch) for ch in s])) if v else None)
                             for k, v in res['vectors'].items()}
    res['tilt_deg'] = sorted((round(abs(sqs[i][2] - q * round(sqs[i][2] / q)) * 180 / math.pi, 3) for i in T), reverse=True)
    return res
