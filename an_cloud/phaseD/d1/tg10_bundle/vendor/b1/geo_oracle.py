"""Geometric oracle for TIED class B&B nodes (tbnb.py), stage 2 of b1-geo-oracle.

Node claim (tbnb.py): some packing of 17 closed unit squares in [0,T]^2 has n_k distinct squares
in class k (sum n_k = 17); a square is in class k iff SOME D4 image of it lies in the piece
P_k = (closed centre box, half-angle tangents t in [k0/6000, min(k1/6000, THI)], theta = 2 atan t).

Equivalently every square s of class k lies in g(P_k) for some g in D4 (the 'image' of s).
  * images: g = (r, f), r quarter turns about the centre then diagonal reflection if f
    (convention of n2 check_proof.py); box -> exact image box; t-interval [a,b] -> [a,b] (f=0) or
    [-b,-a] (f=1) in the n2 normal form theta in [-45, 45] (mod 90).  Identical images are merged.
  * WLOG (global D4): the first slot of the anchor class uses image 0 (= identity); WLOG (relabelling
    squares of one class): image indices are non-decreasing inside every class.
Layer 1: conflict (k,a) x (l,b) iff two squares with poses in image a of class k and image b of
    class l can never have disjoint interiors (n2 two-square oracle, INF proof, exact check later).
    Exhaustive enumeration of image assignments avoiding conflicts (forward checking).
Layer 2: every surviving assignment is a 17-square cell (boxes, t-intervals) -> n2 disjunctive-LP
    oracle (Farkas proofs) with CEGAR refinement (split widest violated angle, else largest box);
    refuted assignments give nogoods over the union of the leaf supports (valid for every assignment
    that agrees on those slots).  FEAS at a cell -> concretise (midpoint / snapped angles) and check
    for a REAL packing exactly (decisive if found).
Output: one JSON record per node (stats + certificate file).
"""
import sys, os, json, time, math, itertools
from fractions import Fraction as Fr
W = __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
sys.path.insert(0, W + '/n2')
import cegar
from cegar import Oracle, proof_support, remap_proof, proof_size, real_violations, pair_index_list, theta_deg, T45

T = Fr(4675530093604551, 10 ** 15)
THI = Fr(20711, 50000)
SQRT2 = math.sqrt(2.0)


def d4_point(g, x, y):
    r, f = g % 4, g // 4
    for _ in range(r):
        x, y = T - y, x
    if f:
        x, y = y, x
    return x, y


def d4_box(g, box):
    (x1, y1) = d4_point(g, box[0], box[2]); (x2, y2) = d4_point(g, box[1], box[3])
    return (min(x1, x2), max(x1, x2), min(y1, y2), max(y1, y2))


def d4_iv(g, a, b):
    return (a, b) if g // 4 == 0 else (-b, -a)


def class_piece(c):
    box = tuple(Fr(v) for v in c['box'])
    a = Fr(c['k0'], 6000); b = min(Fr(c['k1'], 6000), THI)
    return box, (a, b)


def class_images(c):
    box, iv = class_piece(c)
    ims = []; seen = set()
    for g in range(8):
        im = (d4_box(g, box), d4_iv(g, *iv))
        if im not in seen:
            seen.add(im); ims.append((g, im))
    return ims


def rmin_f(iv):
    return cegar.r_min_f(float(iv[0]), float(iv[1]))


def tight_f(box, iv):
    r = rmin_f(iv); L = float(T)
    return (max(float(box[0]), r), min(float(box[1]), L - r), max(float(box[2]), r), min(float(box[3]), L - r))


def maxdist(b1, b2):
    dx = max(abs(b2[1] - b1[0]), abs(b1[1] - b2[0])); dy = max(abs(b2[3] - b1[2]), abs(b1[3] - b2[2]))
    return math.hypot(dx, dy)


class NodeOracle:
    def __init__(self, classes, node_limit=3000, max_cells=400, time_limit=600.0, max_assign=20000, min_width=0.05):
        self.classes = classes
        assert sum(c['n'] for c in classes) == 17
        self.imgs = [class_images(c) for c in classes]
        self.slots = [k for k, c in enumerate(classes) for _ in range(c['n'])]
        self.oracle = Oracle(T, node_limit=node_limit)
        self.max_cells = max_cells; self.time_limit = time_limit; self.max_assign = max_assign
        self.min_width = min_width
        self.st = dict(pair_tests=0, conflicts=0, assignments=0, l2_closed=0, l2_cells=0, l2_unres=0, found=0,
                       nogood_hits=0, oracle_calls=0, l2_proof_nodes=0, l1_proof_nodes=0)
        self.cert = dict(conflicts=[], nogoods=[])

    # ---------------- layer 1
    def layer1(self):
        C = len(self.classes)
        self.conf = set()
        tb = [[tight_f(*im) for (g, im) in self.imgs[k]] for k in range(C)]
        for k in range(C):
            for l in range(k, C):
                if k == l and self.classes[k]['n'] < 2:
                    continue
                for a, (ga, ia) in enumerate(self.imgs[k]):
                    for b, (gb, ib) in enumerate(self.imgs[l]):
                        if k == l and b < a:
                            continue
                        if maxdist(tb[k][a], tb[l][b]) >= SQRT2:
                            continue
                        self.st['pair_tests'] += 1
                        res = self.oracle.solve([ia[0], ib[0]], [ia[1], ib[1]])
                        if res[0] == 'INF':
                            self.conf.add((k, a, l, b)); self.conf.add((l, b, k, a))
                            self.cert['conflicts'].append([k, a, l, b, res[1]])
                            self.st['conflicts'] += 1
                            self.st['l1_proof_nodes'] += proof_size(res[1])

    def conflict(self, k, a, l, b):
        return (k, a, l, b) in self.conf

    # ---------------- enumeration
    def anchor(self):
        # anchor class: most distinct images, then n == 1 preferred
        C = len(self.classes)
        return max(range(C), key=lambda k: (len(self.imgs[k]), -self.classes[k]['n'], -k))

    def enumerate(self, limit):
        """yield assignments (list of image index per slot) satisfying WLOG + no conflicts."""
        slots = self.slots; n = len(slots)
        ka = self.anchor()
        first = {}
        for s, k in enumerate(slots):
            first.setdefault(k, s)
        s_anchor = first[ka]
        dom = []
        for s, k in enumerate(slots):
            dom.append([0] if s == s_anchor else list(range(len(self.imgs[k]))))
        order = sorted(range(n), key=lambda s: (len(dom[s]), s))
        # keep within-class order constraints simple: process slots of a class consecutively
        order = sorted(range(n), key=lambda s: (s != s_anchor, len(self.imgs[slots[s]]), slots[s], s))
        assign = [None] * n
        out = []

        def ok(s, a):
            k = slots[s]
            for t in range(n):
                b = assign[t]
                if b is None or t == s:
                    continue
                l = slots[t]
                if l == k and ((t < s and b > a) or (t > s and b < a)):
                    return False
                if self.conflict(k, a, l, b):
                    return False
            return True

        def dfs(i):
            if len(out) >= limit:
                return
            if i == n:
                out.append(list(assign)); return
            s = order[i]
            for a in dom[s]:
                if ok(s, a):
                    assign[s] = a
                    dfs(i + 1)
                    assign[s] = None
        dfs(0)
        self.s_anchor = s_anchor
        return out

    # ---------------- layer 2
    def cell_of(self, asg):
        return [self.imgs[self.slots[s]][a][1] for s, a in enumerate(asg)]

    def refute(self, asg, t_end):
        """CEGAR refinement of one assignment. Returns ('INF', tree, U) | ('FOUND', data) | ('LIMIT', None)."""
        n = len(asg)
        pairs_of = pair_index_list(n)
        root = tuple(self.cell_of(asg))
        cells = 0

        def rec(cell, depth):
            nonlocal cells
            cells += 1; self.st['l2_cells'] += 1
            if cells > self.max_cells or time.time() > t_end:
                raise TimeoutError
            boxes = [b for (b, iv) in cell]; ivs = [iv for (b, iv) in cell]
            self.st['oracle_calls'] += 1
            res = self.oracle.solve(boxes, ivs)
            if res[0] == 'INF':
                pf = res[1]
                S = sorted(proof_support(pf, pairs_of))
                sqm = {s: q for q, s in enumerate(S)}
                sub = {pq: q for q, pq in enumerate(pair_index_list(len(S)))}
                pm = {p: sub[(sqm[i], sqm[j])] for p, (i, j) in enumerate(pairs_of) if i in sqm and j in sqm}
                pf2 = remap_proof(pf, sqm, pm)
                self.st['l2_proof_nodes'] += proof_size(pf2)
                return dict(leaf=pf2, S=S), set(S)
            widths = [theta_deg(iv[1]) - theta_deg(iv[0]) for iv in ivs]
            if res[0] == 'UNK':
                def bsize(q):
                    b = boxes[q]; return max(b[1] - b[0], b[3] - b[2])
                s = max(range(n), key=lambda q: (bsize(q), widths[q]))
                kind = 'b' if bsize(s) > Fr(1, 64) else 'a'
                if kind == 'a':
                    s = max(range(n), key=lambda q: widths[q])
            else:
                z = res[1]
                mids = [(iv[0] + iv[1]) / 2 for iv in ivs]
                bad = real_violations(z, [float(t) for t in mids], T, n)
                if not bad:
                    return ('FOUND', dict(z=[float(v) for v in z], t=[str(t) for t in mids])), None
                for cand_t in (mids,):
                    r2 = self.oracle.solve(boxes, [(t, t) for t in cand_t])
                    if r2[0] == 'FEAS':
                        return ('FOUND', dict(z=[float(v) for v in r2[1]], t=[str(t) for t in cand_t])), None
                cand = set()
                for v, sq in bad:
                    cand.update(sq)
                s = max(cand, key=lambda q: (widths[q], -q)); kind = 'a'
                if widths[s] < self.min_width:
                    s2 = max(range(n), key=lambda q: widths[q])
                    if widths[s2] < self.min_width:
                        def bsize(q):
                            b = boxes[q]; return max(b[1] - b[0], b[3] - b[2])
                        s = max(cand, key=lambda q: bsize(q)); kind = 'b'
                    else:
                        s = s2
            b, (a0, b0) = cell[s]
            if kind == 'a':
                mid = (a0 + b0) / 2
                c1 = list(cell); c1[s] = (b, (a0, mid)); c2 = list(cell); c2[s] = (b, (mid, b0)); spl = [s, 'a', str(mid)]
            else:
                xlo, xhi, ylo, yhi = b
                if xhi - xlo >= yhi - ylo:
                    mid = (xlo + xhi) / 2
                    c1 = list(cell); c1[s] = ((xlo, mid, ylo, yhi), (a0, b0)); c2 = list(cell); c2[s] = ((mid, xhi, ylo, yhi), (a0, b0)); spl = [s, 'x', str(mid)]
                else:
                    mid = (ylo + yhi) / 2
                    c1 = list(cell); c1[s] = ((xlo, xhi, ylo, mid), (a0, b0)); c2 = list(cell); c2[s] = ((xlo, xhi, mid, yhi), (a0, b0)); spl = [s, 'y', str(mid)]
            t1, U1 = rec(tuple(c1), depth + 1)
            if U1 is None:
                return t1, None
            if s not in U1:            # split irrelevant for the left subtree: its proofs cover the whole cell
                return t1, U1
            t2, U2 = rec(tuple(c2), depth + 1)
            if U2 is None:
                return t2, None
            if s not in U2:
                return t2, U2
            return dict(split=spl, kids=[t1, t2]), U1 | U2

        try:
            tree, U = rec(root, 0)
        except TimeoutError:
            return ('LIMIT', None, None)
        if U is None:
            return ('FOUND', tree[1], None)
        return ('INF', tree, U)

    def run(self):
        t0 = time.time()
        self.layer1()
        t1 = time.time()
        asgs = self.enumerate(self.max_assign)
        self.st['assignments'] = len(asgs)
        self.st['assign_capped'] = len(asgs) >= self.max_assign
        self.st['l1_secs'] = t1 - t0; self.st['enum_secs'] = time.time() - t1
        status = 'CLOSED_L1' if not asgs else None
        nogoods = []
        open_asg = 0
        t_end = t0 + self.time_limit
        if asgs and not self.st['assign_capped']:
            for asg in asgs:
                hit = False
                for (U, imgs) in nogoods:
                    if all(asg[s] == imgs[s] for s in U):
                        hit = True; break
                if hit:
                    self.st['nogood_hits'] += 1; continue
                if time.time() > t_end:
                    open_asg += 1; continue
                r = self.refute(asg, t_end)
                if r[0] == 'INF':
                    tree, U = r[1], r[2]
                    imgs = {s: asg[s] for s in U}
                    nogoods.append((sorted(U), imgs))
                    self.cert['nogoods'].append(dict(slots=sorted(U), images={str(s): asg[s] for s in U}, tree=tree))
                    self.st['l2_closed'] += 1
                elif r[0] == 'FOUND':
                    self.st['found'] += 1
                    self.found = dict(assignment=asg, data=r[1])
                    status = 'FOUND_RELAXED'
                    break
                else:
                    open_asg += 1
            if status is None:
                status = 'CLOSED_L12' if open_asg == 0 else 'OPEN'
        elif asgs:
            status = 'OPEN_CAPPED'
        self.st['open_assignments'] = open_asg
        self.st['secs'] = time.time() - t0
        self.st['nogoods'] = len(nogoods)
        return status
