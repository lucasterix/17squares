"""
Wave-1 variants (b)-(e) for the S2 cell tree: code interfaces (DESIGN; (c) and (e) are
implemented and unit-tested on small data, (b) and (d) have working close() tests but their
data builders are wave-1 work).  All closures plug into Engine.closers (called after
propagation, before the node LP; outcome 'closed_variant').  FLOAT pilot only.

(b) WordClosure  : node closed if, for some role assignment, the node box satisfies every
                   inequality of a proven type (pocket theorem for E1, Burns word theorem).
(c) BallClosure  : node closed if the boxes of the 13 E1 core roles lie inside the sup-norm
                   ball of radius r around E1's centres (some C4 image, some class-respecting
                   role matching).  Hypothetical for r > 0.01 (LOCAL-E1 proves r = 1/100).
(d) ChargeTable  : node closed if sum_i min_charge(cell(box_i), angle_i) > M.
(e) chain_pairs  : branching priority (Engine(branch='chainfirst', chain_order=chain_pairs(...))).
"""
import json, math
import numpy as np

WS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
E1_CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]
E1_AXIS = [1, 2, 6, 9, 10, 11, 12, 14, 15, 16]
E1_BLOCK = [0, 3, 4, 5, 8, 13]
E1_SEVEN = [7]


def e1_centres():
    d = json.load(open(WS + '/phase1/shared/e1_exact.json'))
    c = np.zeros((17, 2))
    for s in d['squares']:
        i = int(s['i'])
        f = s['float'] if isinstance(s['float'], list) else json.loads(s['float'])
        c[i] = f[0], f[1]
    return c, float(str(d['U_float']).strip('[').split('+/-')[0])


def e1_roles_in_profile():
    """E1 profile order used in profiles.json: [0]*10 (E1_AXIS order), [blk]*6 (E1_BLOCK order), [a7].
    returns role_of_profile_index (E1 label) for the identity labelling."""
    return E1_AXIS + E1_BLOCK + E1_SEVEN


def _bipartite_match(adj, nleft, nright):
    """adj[l] = list of right vertices; returns size of maximum matching (simple augmenting paths)."""
    match_r = [-1] * nright

    def aug(l, seen):
        for r in adj[l]:
            if not seen[r]:
                seen[r] = True
                if match_r[r] < 0 or aug(match_r[r], seen):
                    match_r[r] = l
                    return True
        return False
    size = 0
    for l in range(nleft):
        if aug(l, [False] * nright):
            size += 1
    return size


class BallClosure:
    """(c) hypothetical ball closure around E1 (profile 'E1' of profiles.json, identity class order).
    close(): exists a C4 image g of E1 (rotation about the container centre, E1 translated to be
    centred in [0,L]^2) and, inside each class, an injective map core-role -> profile square with
    box_i contained in [t_k - r, t_k + r]^2.  Then every configuration of the node region is within
    sup-distance r of g(E1) on the core, and the (hypothetical, for r>0.01) theorem 'L >= U in the
    ball' closes the node at L < U."""

    def __init__(self, prof, r):
        self.r = r
        c, U = e1_centres()
        L = prof.L
        c = c - (U - L) / 2.0  # centre E1 in the smaller container
        roles = e1_roles_in_profile()
        self.cls_of_role = {}
        for idx, role in enumerate(roles):
            self.cls_of_role[role] = prof.class_of[idx]
        self.images = []
        ctr = np.array([L / 2, L / 2])
        for k in range(4):
            R = np.array([[0, -1], [1, 0]]) if k % 2 else np.eye(2)
            M = np.linalg.matrix_power(np.array([[0, -1], [1, 0]]), k)
            t = (c - ctr) @ M.T + ctr
            self.images.append(t)
        self.core = E1_CORE
        self.n = prof.n
        self.class_of = prof.class_of

    def close(self, eng, lo, hi):
        n = self.n
        r = self.r
        for t in self.images:
            ok = True
            for cl in set(self.class_of[self.core[k]] if False else self.cls_of_role[k] for k in self.core):
                roles = [k for k in self.core if self.cls_of_role[k] == cl]
                sqs = [i for i in range(n) if self.class_of[i] == cl]
                adj = []
                for k in roles:
                    tx, ty = t[k]
                    a = [q for q, i in enumerate(sqs)
                         if lo[i] >= tx - r and hi[i] <= tx + r and lo[n + i] >= ty - r and hi[n + i] <= ty + r]
                    if not a:
                        ok = False
                        break
                    adj.append(a)
                if not ok or _bipartite_match(adj, len(roles), len(sqs)) < len(roles):
                    ok = False
                    break
            if ok:
                return True
        return False


class WordClosure:
    """(b) word closure.  A type T is given by
         role_box[k] = (xlo, xhi, ylo, yhi)   positional cell of role k (the theorem's domain),
         ineqs       = [(ka, kb, nx, ny, h), ...]  meaning n.(c_kb - c_ka) >= h on T,
         role_class[k] = class index in the profile.
    close(): find the role assignment by bipartite matching of boxes into role cells (box_i inside
    role_box[k]); if a perfect matching exists (for the roles of T) and every inequality has
    LB_box(n.Delta) >= h, the node region lies in T and the theorem (pocket theorem: L >= U with
    equality only for the E1 family; Burns word theorem: L >= L_B > U) closes it at L < U.
    Only one matching is tried (sound: closing needs one witness).  The E1 spec must be built from
    B3's type definition (frame 1,6,12,14,15,16,10 axis-parallel -- automatic at fixed angles;
    tight chain 6|3|8|0|14 faces; struts 13/4/5; sliders 15,10; pocket 7 wedged by 1,15,10,8; band
    P7a), i.e. from phase1/B/b3-max-tilt code; Burns spec from the Burns word theorem (B4 F-words)."""

    def __init__(self, spec, n):
        self.role_box = np.asarray(spec['role_box'], dtype=float)
        self.ineqs = spec['ineqs']
        self.role_class = spec['role_class']
        self.n = n

    def close(self, eng, lo, hi):
        n = self.n
        K = len(self.role_box)
        cls = eng.p.class_of
        assign = {}
        for c in set(self.role_class):
            roles = [k for k in range(K) if self.role_class[k] == c]
            sqs = [i for i in range(n) if cls[i] == c]
            adj = []
            for k in roles:
                xl, xh, yl, yh = self.role_box[k]
                adj.append([q for q, i in enumerate(sqs) if lo[i] >= xl and hi[i] <= xh and lo[n + i] >= yl and hi[n + i] <= yh])
                if not adj[-1]:
                    return False
            # greedy unique-candidate assignment (cells of a type are disjoint in practice)
            used = set()
            for k, a in zip(roles, adj):
                a2 = [q for q in a if q not in used]
                if not a2:
                    return False
                assign[k] = sqs[a2[0]]
                used.add(a2[0])
        for (ka, kb, nx, ny, h) in self.ineqs:
            i, j = assign[ka], assign[kb]
            dxl, dxu = lo[j] - hi[i], hi[j] - lo[i]
            dyl, dyu = lo[n + j] - hi[n + i], hi[n + j] - lo[n + i]
            lb = (nx * dxl if nx > 0 else nx * dxu) + (ny * dyl if ny > 0 else ny * dyu)
            if lb < h:
                return False
        return True


class ChargeTable:
    """(d) static charge table.  Weights: point set P = {(p_k, w_k)} (+ threshold triples) frozen from
    a Kleddamag/R052/EXT46198-style certificate (e.g. work/probe-profile-charging/cert46198.json:
    point_orbits, threshold_orbits, budget_units) rescaled to L = U, or re-optimised point weights
    (work/probe-profile-charging, W1192_f3.json).  charge(Q) = sum of w_k over points in the closed
    square Q (+ threshold terms).  M = budget (capacity of the point set: every point lies in the
    interior of at most one square; boundary points handled by the certificate's closed-boundary
    rule).  Table: centre domain [r_a, L-r_a]^2 cut into a uniform grid of cell side g (e.g. 1/200);
    for each profile class angle a: T_a[cx, cy] = min over centres c in the cell of charge(Q(c, a)),
    computed exactly by the certificate's slab sweep, or in FLOAT by sampling at spacing s plus the
    Lipschitz safety term (max point weight density x 4 s) -- float suffices (plan v2, change 4).
    Node test: for square i take the FBBT box of c_i, the cells meeting it, m_i = min of T_a over those
    cells; closed iff sum_i m_i > M.  box_min is a 2-D sparse-table query (overlapping dyadic square
    blocks, O(aspect ratio^2) lookups per square), checked against brute force in test T7d."""

    def __init__(self, tables, grid_lo, cell, M, class_of):
        self.T = tables            # list of 2-D arrays, one per class
        self.grid_lo = grid_lo     # (list of) lower-left corner per class
        self.cell = cell
        self.M = M
        self.class_of = class_of
        self.pyr = [self._pyramid(t) for t in tables]

    @staticmethod
    def _pyramid(t):
        # 2-D sparse table: levels[l][i, j] = min of t[i:i+2^l, j:j+2^l] (square blocks, overlapping starts)
        levels = [np.asarray(t, dtype=np.float64)]
        while True:
            a = levels[-1]
            k = 1 << (len(levels) - 1)       # block side of level l-1; new side 2k
            if a.shape[0] <= k or a.shape[1] <= k:
                break
            levels.append(np.minimum(np.minimum(a[:-k, :-k], a[k:, :-k]), np.minimum(a[:-k, k:], a[k:, k:])))
        return levels

    def box_min(self, c, x0, x1, y0, y1):
        """min of table c over the grid cells meeting [x0,x1]x[y0,y1]: sparse-table query.
        level l of the pyramid holds minima over 2^l x 2^l blocks (overlapping starts); the query
        rectangle (w x h cells) is covered by ceil(w/s) x ceil(h/s) overlapping blocks of side
        s = 2^floor(log2(min(w,h))) (min is idempotent, so overlaps are harmless)."""
        t = self.T[c]
        g0 = self.grid_lo[c]
        i0 = max(0, int(math.floor((x0 - g0[0]) / self.cell)))
        i1 = min(t.shape[0] - 1, int(math.floor((x1 - g0[0]) / self.cell)))
        j0 = max(0, int(math.floor((y0 - g0[1]) / self.cell)))
        j1 = min(t.shape[1] - 1, int(math.floor((y1 - g0[1]) / self.cell)))
        w = i1 - i0 + 1
        h = j1 - j0 + 1
        if w <= 0 or h <= 0:
            return float('inf')
        lev = self.pyr[c]
        l = min(int(math.floor(math.log2(min(w, h)))), len(lev) - 1)
        sz = 1 << l
        a = lev[l]
        ii = list(range(i0, i1 - sz + 2, sz))
        if ii[-1] != i1 - sz + 1:
            ii.append(i1 - sz + 1)
        jj = list(range(j0, j1 - sz + 2, sz))
        if jj[-1] != j1 - sz + 1:
            jj.append(j1 - sz + 1)
        return float(a[np.ix_(ii, jj)].min())

    def close(self, eng, lo, hi):
        n = len(self.class_of)
        s = 0.0
        for i in range(n):
            s += self.box_min(self.class_of[i], lo[i], hi[i], lo[n + i], hi[n + i])
            if s > self.M:
                return True
        return False


def chain_pairs(prof, block_angle, corner_angle=0.0):
    """(e) chain-first priority: pairs inside the block class (stack/block links), then
    (corner-class, block) pairs (block -> corner square links).  Returns np.int64 array of pair ids."""
    def cls(a):
        for c, ang in enumerate(prof.class_angles):
            if abs(ang - round(a, 9)) < 1e-6:
                return c
        raise KeyError(a)
    cb = cls(block_angle)
    cc = cls(corner_angle)
    first, second = [], []
    for q, (i, j) in enumerate(prof.pairs):
        ci, cj = prof.class_of[i], prof.class_of[j]
        if ci == cb and cj == cb:
            first.append(q)
        elif (ci == cc and cj == cb) or (ci == cb and cj == cc):
            second.append(q)
    return np.array(first + second, dtype=np.int64)
