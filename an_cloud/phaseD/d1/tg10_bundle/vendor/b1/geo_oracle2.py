"""Geometric oracle v2 for tied tbnb nodes: DPLL(T)-style search over D4 image assignments.

Semantics and WLOG rules as in geo_oracle.py (v1).  New in v2:
  * lifted nogoods: a nogood is a MULTISET of pieces (class k, image a) with a refutation of the
    product cell (any distinct squares with poses in these pieces cannot be pairwise disjoint in
    [0,T]^2).  Pairwise conflicts are nogoods of size 2.  A (partial) assignment is dead as soon as
    it contains a nogood (counted with multiplicity over distinct slots).
  * partial pruning: after each assignment the n2 oracle is run on the connected component of the
    new square (edges: tightened boxes at distance < sqrt 2); INF -> new nogood from the proof support.
  * MRV variable order with forward checking of pairwise conflicts.
  * full assignments: CEGAR refinement (angle/box splits) of the whole cell; a closed refinement tree
    gives a nogood over the union of the leaf supports.
"""
import sys, os, json, time, math
from fractions import Fraction as Fr
W = __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
sys.path.insert(0, W + '/n2'); sys.path.insert(0, W + '/src')
import cegar
from cegar import Oracle, proof_support, remap_proof, proof_size, real_violations, pair_index_list, theta_deg
from geo_oracle import class_images, tight_f, maxdist, T, SQRT2


def safe_solve(oracle, boxes, ivs):
    try:
        return oracle.solve(boxes, ivs)
    except RuntimeError:
        return ('UNK', None)


def mindist(b1, b2):
    dx = max(0.0, b2[0] - b1[1], b1[0] - b2[1]); dy = max(0.0, b2[2] - b1[3], b1[2] - b2[3])
    return math.hypot(dx, dy)


def compress_proof(pf, n_members):
    """support S (member indices) and proof remapped to S."""
    pairs_of = pair_index_list(n_members)
    S = sorted(proof_support(pf, pairs_of))
    sqm = {s: q for q, s in enumerate(S)}
    sub = {pq: q for q, pq in enumerate(pair_index_list(len(S)))}
    pm = {p: sub[(sqm[i], sqm[j])] for p, (i, j) in enumerate(pairs_of) if i in sqm and j in sqm}
    return S, remap_proof(pf, sqm, pm)


class Search:
    def __init__(self, classes, node_limit=1500, leaf_node_limit=4000, max_cells=300, time_limit=300.0,
                 min_width=0.05, partial=True, max_local=7):
        self.classes = classes
        assert sum(c['n'] for c in classes) == 17
        self.C = len(classes)
        self.imgs = [class_images(c) for c in classes]
        self.slots = [k for k, c in enumerate(classes) for _ in range(c['n'])]
        self.n = len(self.slots)
        self.tb = [[tight_f(*im) for (g, im) in self.imgs[k]] for k in range(self.C)]
        self.po = Oracle(T, node_limit=node_limit)          # partial checks
        self.lo = Oracle(T, node_limit=leaf_node_limit)     # leaf refinement
        self.max_cells = max_cells; self.time_limit = time_limit; self.min_width = min_width
        self.partial = partial; self.max_local = max_local
        self.nogoods = []            # list of dict(members=[[k,a],...], tree=...)
        self.ng_index = {}           # (k,a) -> list of nogood ids
        self.pair_conf = set()
        self.st = dict(pair_tests=0, conflicts=0, dfs_nodes=0, partial_calls=0, partial_inf=0, partial_unk=0,
                       leaves=0, leaf_closed=0, leaf_limit=0, found=0, l2_cells=0, ng_hits=0, proof_nodes=0,
                       max_ng_size=0)
        self.found = None

    def piece(self, k, a):
        return self.imgs[k][a][1]

    def add_nogood(self, members, tree):
        members = [list(m) for m in members]
        assert members == sorted(members), 'nogood members must be canonically sorted (tree indices refer to this order)'
        key = json.dumps(members)
        if key in getattr(self, '_ngkeys', set()):
            return
        self._ngkeys = getattr(self, '_ngkeys', set()); self._ngkeys.add(key)
        nid = len(self.nogoods)
        self.nogoods.append(dict(members=members, tree=tree))
        need = {}
        for k, a in members:
            need[(k, a)] = need.get((k, a), 0) + 1
        self.nogoods[-1]['_need'] = need
        for ka in need:
            self.ng_index.setdefault(ka, []).append(nid)
        self.st['max_ng_size'] = max(self.st['max_ng_size'], len(members))
        if len(members) == 2:
            (k, a), (l, b) = members
            self.pair_conf.add((k, a, l, b)); self.pair_conf.add((l, b, k, a))

    # -------- layer 1 (pairwise conflicts, also same piece twice)
    def layer1(self):
        for k in range(self.C):
            for l in range(k, self.C):
                if k == l and self.classes[k]['n'] < 2:
                    continue
                for a in range(len(self.imgs[k])):
                    for b in range(len(self.imgs[l])):
                        if k == l and b < a:
                            continue
                        if maxdist(self.tb[k][a], self.tb[l][b]) >= SQRT2:
                            continue
                        self.st['pair_tests'] += 1
                        pa, pb = self.piece(k, a), self.piece(l, b)
                        res = safe_solve(self.po, [pa[0], pb[0]], [pa[1], pb[1]])
                        if res[0] == 'INF':
                            self.st['conflicts'] += 1
                            self.st['proof_nodes'] += proof_size(res[1])
                            self.add_nogood([[k, a], [l, b]], dict(leaf=res[1], S=[0, 1]))

    # -------- nogood containment for the counts after adding (k,a)
    def hits_nogood(self, counts, k, a):
        for nid in self.ng_index.get((k, a), ()):
            need = self.nogoods[nid]['_need']
            if all(counts.get(ka, 0) >= m for ka, m in need.items()):
                return True
        return False

    def component(self, asg, s):
        k = self.slots[s]; a = asg[s]
        comp = [s]; seen = {s}; stack = [s]
        while stack:
            u = stack.pop(); ku = self.slots[u]; au = asg[u]
            for v, av in asg.items():
                if v in seen:
                    continue
                if mindist(self.tb[ku][au], self.tb[self.slots[v]][av]) < SQRT2:
                    seen.add(v); comp.append(v); stack.append(v)
        return comp

    # -------- leaf refinement (members = list of (k,a)); returns ('INF', tree, U) | ('FOUND', data, None) | ('LIMIT', ..)
    def refute(self, members, t_end):
        n = len(members)
        root = tuple(self.piece(k, a) for (k, a) in members)
        cells = 0

        def bsize(b):
            return max(b[1] - b[0], b[3] - b[2])

        def rec(cell):
            nonlocal cells
            cells += 1; self.st['l2_cells'] += 1
            if cells > self.max_cells or time.time() > t_end:
                raise TimeoutError
            boxes = [b for (b, iv) in cell]; ivs = [iv for (b, iv) in cell]
            res = safe_solve(self.lo, boxes, ivs)
            if res[0] == 'INF':
                S, pf2 = compress_proof(res[1], n)
                self.st['proof_nodes'] += proof_size(pf2)
                return dict(leaf=pf2, S=S), set(S)
            widths = [theta_deg(iv[1]) - theta_deg(iv[0]) for iv in ivs]
            if res[0] == 'UNK':
                s = max(range(n), key=lambda q: (bsize(boxes[q]), widths[q]))
                kind = 'b' if bsize(boxes[s]) > Fr(1, 64) else 'a'
                if kind == 'a':
                    s = max(range(n), key=lambda q: widths[q])
            else:
                z = res[1]
                mids = [(iv[0] + iv[1]) / 2 for iv in ivs]
                bad = real_violations(z, [float(t) for t in mids], T, n)
                if not bad:
                    return ('FOUND', dict(z=[float(v) for v in z], t=[str(t) for t in mids], members=members)), None
                r2 = safe_solve(self.lo, boxes, [(t, t) for t in mids])
                if r2[0] == 'FEAS':
                    return ('FOUND', dict(z=[float(v) for v in r2[1]], t=[str(t) for t in mids], members=members)), None
                cand = set()
                for v, sq in bad:
                    cand.update(sq)
                s = max(cand, key=lambda q: (widths[q], -q)); kind = 'a'
                if widths[s] < self.min_width:
                    s = max(cand, key=lambda q: bsize(boxes[q])); kind = 'b'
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
            t1, U1 = rec(tuple(c1))
            if U1 is None:
                return t1, None
            if s not in U1:
                return t1, U1
            t2, U2 = rec(tuple(c2))
            if U2 is None:
                return t2, None
            if s not in U2:
                return t2, U2
            return dict(split=spl, kids=[t1, t2]), U1 | U2

        try:
            tree, U = rec(root)
        except TimeoutError:
            return ('LIMIT', None, None)
        if U is None:
            return ('FOUND', tree[1], None)
        return ('INF', tree, U)

    @staticmethod
    def remap_tree(tree, mp):
        if 'leaf' in tree:
            return dict(leaf=tree['leaf'], S=[mp[s] for s in tree['S']])
        s, kind, mid = tree['split']
        return dict(split=[mp[s], kind, mid], kids=[Search.remap_tree(t, mp) for t in tree['kids']])

    def nogood_from(self, members, tree, U):
        U = sorted(U)
        mp = {s: q for q, s in enumerate(U)}
        mem = [members[s] for s in U]
        # sort members canonically and remap
        order = sorted(range(len(mem)), key=lambda q: mem[q])
        mp2 = {q: r for r, q in enumerate(order)}
        mp_full = {s: mp2[mp[s]] for s in U}
        self.add_nogood([mem[q] for q in order], self.remap_tree(tree, mp_full))

    # -------- DPLL search
    def anchor(self):
        return max(range(self.C), key=lambda k: (len(self.imgs[k]), -self.classes[k]['n'], -k))

    def run(self):
        t0 = time.time(); self.t_end = t0 + self.time_limit
        self.layer1()
        self.st['l1_secs'] = time.time() - t0
        ka = self.anchor()
        self.s_anchor = self.slots.index(ka)
        n = self.n
        asg = {}; counts = {}
        dom = {s: ([0] if s == self.s_anchor else list(range(len(self.imgs[self.slots[s]])))) for s in range(n)}
        status = [None]

        def ok_order(s, a):
            k = self.slots[s]
            for t, b in asg.items():
                if self.slots[t] == k and ((t < s and b > a) or (t > s and b < a)):
                    return False
            return True

        def dfs(dom):
            if time.time() > self.t_end:
                raise TimeoutError
            self.st['dfs_nodes'] += 1
            free = [s for s in range(n) if s not in asg]
            if not free:
                return leaf()
            s = min(free, key=lambda q: (len(dom[q]), q))
            k = self.slots[s]
            for a in list(dom[s]):
                if not ok_order(s, a):
                    continue
                counts[(k, a)] = counts.get((k, a), 0) + 1
                asg[s] = a
                try:
                    if self.hits_nogood(counts, k, a):
                        self.st['ng_hits'] += 1
                        continue
                    if self.partial and len(asg) >= 3:
                        tbs = self.tb[k][a]
                        nb = [(mindist(tbs, self.tb[self.slots[u]][asg[u]]), u) for u in asg if u != s]
                        nb = [u for dd, u in sorted(nb) if dd < SQRT2][:self.max_local - 1]
                        comp = [s] + nb
                        if len(comp) >= 3:
                            members = [(self.slots[u], asg[u]) for u in comp]
                            self.st['partial_calls'] += 1
                            res = safe_solve(self.po, [self.piece(*m)[0] for m in members], [self.piece(*m)[1] for m in members])
                            if res[0] == 'INF':
                                S, pf2 = compress_proof(res[1], len(members))
                                self.st['partial_inf'] += 1
                                self.st['proof_nodes'] += proof_size(pf2)
                                self.nogood_from(members, dict(leaf=pf2, S=S), set(S))
                                continue
                            if res[0] == 'UNK':
                                self.st['partial_unk'] += 1
                    # forward checking with pairwise conflicts
                    nd = {}
                    dead = False
                    for t in range(n):
                        if t in asg:
                            continue
                        l = self.slots[t]
                        nd[t] = [b for b in dom[t] if (k, a, l, b) not in self.pair_conf]
                        if not nd[t]:
                            dead = True; break
                    if dead:
                        continue
                    r = dfs(nd)
                    if r == 'FOUND':
                        return r
                finally:
                    del asg[s]
                    counts[(k, a)] -= 1
                    if not counts[(k, a)]:
                        del counts[(k, a)]
            return None

        def leaf():
            self.st['leaves'] += 1
            order = sorted(range(n))
            members = [(self.slots[s], asg[s]) for s in order]
            r = self.refute(members, self.t_end)
            if r[0] == 'INF':
                self.st['leaf_closed'] += 1
                self.nogood_from(members, r[1], r[2])
                return None
            if r[0] == 'FOUND':
                self.st['found'] += 1; self.found = dict(assignment=dict(asg), data=r[1])
                return 'FOUND'
            self.st['leaf_limit'] += 1
            raise TimeoutError

        try:
            r = dfs(dom)
            result = 'FOUND_RELAXED' if r == 'FOUND' else ('CLOSED_L1' if self.st['leaves'] == 0 and self.st['partial_inf'] == 0 else 'CLOSED_L12')
        except TimeoutError:
            result = 'OPEN'
        self.st['secs'] = time.time() - t0
        self.st['nogoods'] = len(self.nogoods)
        return result

    def certificate(self):
        return dict(slots=self.slots, anchor_slot=self.s_anchor,
                    nogoods=[dict(members=g['members'], tree=g['tree']) for g in self.nogoods])
