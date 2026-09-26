"""
S2.3 variant closures (FLOAT pilot; plug into Engine.closers, called after propagation and before the node LP).

(b) WordCellClosure(word spec, images): the node closes if, for one of the 4 rotation images (rotations about the
    container centre keep every angle mod 90; reflections would change the profile) and one injective,
    class-respecting assignment roles -> squares, every link's Minkowski-difference range over the node's FBBT
    box lies in the link's OPEN forcing cell:  UB_box(m . Delta) <= rho - 1e-9 for every non-candidate face
    normal m.  Then every packing in the node region contains the word (octagon lemma, disjunctive form), so the
    word theorem gives L >= bound(word) (E1 contact word: word-LP value = U; Burns word: L_B), and the node is
    closed when L < bound.  Candidate squares for a role: same class, FBBT-box centre within POS_TOL = 0.35 of the
    role's anchor position (E1 / Burns anchor centred in [0, L]^2, rotated); any assignment passing all cells is a
    valid witness, the positional filter only limits the search.
(c) BallClosure(r): S2.1's hypothetical ball closure (13 E1 core roles, 4 rotation images of E1 centred in
    [0, L]^2, class-respecting matching, every matched box inside [t_k - r, t_k + r]^2).  Hypothetical for r > 0.01;
    for r = 0.01 it needs LOCAL-E1's anchoring convention (open item from S2.1).  E1 profile only.
(d) ChargeTable: see charge23.py (added once S8's charge engine is final).
(e) chain_spec_for: chain directions for Engine23(branch='chainfirst_viol').
"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np

BASE = os.path.dirname(HERE)
WS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
U = 4.675530093604550951634
POS_TOL = 0.35
CELL_EPS = 1e-9
E1_CORE_LABELS = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]

_WORDS = None


def words():
    global _WORDS
    if _WORDS is None:
        _WORDS = json.load(open(os.path.join(BASE, 'results', 'word_specs.json')))
    return _WORDS


def _rot_images(pos, L_anchor, L):
    """4 rotation images about the centre of [0, L]^2 of positions given for side L_anchor (centred embedding)."""
    c = np.asarray(pos, dtype=float) - (L_anchor - L) / 2.0
    ctr = np.array([L / 2, L / 2])
    out = []
    for k in range(4):
        M = np.linalg.matrix_power(np.array([[0.0, -1.0], [1.0, 0.0]]), k)
        out.append(((c - ctr) @ M.T + ctr, M))
    return out


class WordCellClosure:
    def __init__(self, prof, spec, bound):
        self.bound = bound
        self.n = prof.n
        self.class_of = prof.class_of
        L = prof.L
        self.active = L < bound - 1e-12
        roles = spec['roles']
        self.K = len(roles)
        # role class: class of the anchor square with that index (profile order is shared)
        self.role_cls = [int(prof.class_of[r['index']]) for r in roles]
        pos = [r['pos'] for r in roles]
        self.images = []
        for (t, M) in _rot_images(pos, spec['L_anchor'], L):
            links = []
            for l in spec['links']:
                non = [tuple(M @ np.array(m)) for m in l['noncands']]
                links.append((l['A'], l['B'], l['rho'], np.array(non)))
            self.images.append((t, links))
        # adjacency: links by role for incremental checking
        self.fires = 0
        self.calls = 0

    @staticmethod
    def _ub(m, dxl, dxu, dyl, dyu):
        mx, my = m
        return (mx * dxu if mx > 0 else mx * dxl) + (my * dyu if my > 0 else my * dyl)

    def _link_ok(self, lk, sq, lo, hi):
        a, b, rho, non = lk
        i, j = sq[a], sq[b]
        n = self.n
        dxl = lo[j] - hi[i]; dxu = hi[j] - lo[i]
        dyl = lo[n + j] - hi[n + i]; dyu = hi[n + j] - lo[n + i]
        for m in non:
            if self._ub(m, dxl, dxu, dyl, dyu) > rho - CELL_EPS:
                return False
        return True

    def close(self, eng, lo, hi):
        if not self.active:
            return False
        self.calls += 1
        n = self.n
        cx = 0.5 * (lo[:n] + hi[:n]); cy = 0.5 * (lo[n:] + hi[n:])
        for (t, links) in self.images:
            cands = []
            ok = True
            for k in range(self.K):
                c = [i for i in range(n) if self.class_of[i] == self.role_cls[k]
                     and abs(cx[i] - t[k][0]) <= POS_TOL and abs(cy[i] - t[k][1]) <= POS_TOL]
                if not c:
                    ok = False
                    break
                cands.append(c)
            if not ok:
                continue
            # links grouped by the later role (check when both assigned)
            order = sorted(range(self.K), key=lambda k: len(cands[k]))
            pos_in = {k: q for q, k in enumerate(order)}
            by_last = {k: [] for k in range(self.K)}
            for lk in links:
                last = order[max(pos_in[lk[0]], pos_in[lk[1]])]
                by_last[last].append(lk)
            sq = [-1] * self.K
            used = set()

            def bt(q):
                if q == self.K:
                    return True
                k = order[q]
                for i in cands[k]:
                    if i in used:
                        continue
                    sq[k] = i
                    if all(self._link_ok(lk, sq, lo, hi) for lk in by_last[k]):
                        used.add(i)
                        if bt(q + 1):
                            return True
                        used.discard(i)
                    sq[k] = -1
                return False
            if bt(0):
                self.fires += 1
                return True
        return False


class BallClosure:
    """S2.1's (c) (variants.BallClosure), re-implemented on the E1 anchor of profiles23.json (profile order)."""

    def __init__(self, prof, r, profs):
        self.r = r
        a = profs['E1']['anchor']
        lab = a['e1_label_of_index']
        self.core_idx = [lab.index(k) for k in E1_CORE_LABELS]        # anchor indices of the core roles
        pos = np.array([[a['x'][i], a['y'][i]] for i in range(17)])
        self.images = [t for (t, M) in _rot_images(pos, a['L'], prof.L)]
        self.n = prof.n
        self.class_of = prof.class_of
        self.active = prof.L < U
        self.fires = 0

    def close(self, eng, lo, hi):
        if not self.active:
            return False
        n = self.n; r = self.r
        for t in self.images:
            ok = True
            used = set()
            # class-respecting matching; boxes of width <= 2r inside disjoint balls (roles >= 1 apart) -> greedy
            # matching is exact here (each box can lie in at most one role ball of its class)
            for k in self.core_idx:
                tx, ty = t[k]
                c = [i for i in range(n) if self.class_of[i] == self.class_of[k] and i not in used
                     and lo[i] >= tx - r and hi[i] <= tx + r and lo[n + i] >= ty - r and hi[n + i] <= ty + r]
                if not c:
                    ok = False
                    break
                used.add(c[0])
            if ok:
                self.fires += 1
                return True
        return False


def chain_spec_for(name, profs, prof):
    """variant (e) chain directions."""
    p = profs[name]
    ang = p['angles_deg']
    if name == 'cross_pert':
        blk = [i for i in range(17) if abs(abs(ang[i]) - 2.0) < 1e-9]
        return dict(block=blk, u_deg=[0.0, 90.0], tol_deg=3.0, rule='frame ring first (near-axis faces)')
    if name == 'T4':
        raise ValueError('no chain spec for T4')
    if name == 'Burns':
        # chain direction from the S4 word (links L1-L5 separate along u = 50.37 deg in Burns's F2 frame); mapped by
        # the D4 element F2 -> our anchor found in words.py (rot90*refl): u -> 39.63 deg (mod 180).  (The spread
        # heuristic below would pick 129.63 deg for Burns because of the loose 6th tilted square.)
        W = words()['Burns_word_S4']
        blkang = [a for a in ang if abs(a) > 1e-9][0]
        blk = [i for i in range(17) if abs(ang[i] - blkang) < 1e-9]
        pos = {r['f2_label']: r['pos'] for r in W['roles']}
        v = np.array(pos[3]) - np.array(pos[6])          # corner 3 -> 2-stack square 6 along the chain
        best = None
        for cand in (blkang, blkang + 90.0):
            u = np.array([math.cos(math.radians(cand)), math.sin(math.radians(cand))])
            val = abs(float(v @ u))
            if best is None or val > best[1]:
                best = (cand, val)
        return dict(block=blk, u_deg=[best[0] % 180.0], tol_deg=1e-6, block_angle=blkang,
                    rule='Burns: chain direction = block normal along the S4 chain 3|14|1|4|6 (word_specs)',
                    chain_projection=best[1])
    # block class = largest tilted class
    from collections import Counter
    cnt = Counter(round(a, 9) for a in ang if abs(a) > 1e-9)
    ab = max(cnt, key=lambda a: cnt[a])
    blk = [i for i in range(17) if abs(ang[i] - ab) < 1e-9]
    a = p['anchor']
    P = np.array([[a['x'][i], a['y'][i]] for i in blk])
    best = None
    for cand in (ab, ab + 90.0):
        u = np.array([math.cos(math.radians(cand)), math.sin(math.radians(cand))])
        spread = float((P @ u).max() - (P @ u).min())
        if best is None or spread > best[1]:
            best = (cand, spread)
    return dict(block=blk, u_deg=[best[0] % 180.0], tol_deg=1e-6, block_angle=ab,
                rule='chain direction = block normal with the largest spread of block centres (anchor)',
                spread=best[1])


def make_closers(eng, c, profs):
    """variant string: 'a' (none), or any combination of the letters b, c, d, e (e = branching rule, handled in
    est23.build_engine); 'comb' = all cuts applicable to the profile: E1 b+c(r=c['r'] or 0.03)+d+e, Burns b+d+e,
    others d+e."""
    v = c['variant']
    prof = eng.p
    if v == 'comb':
        v = {'E1': 'bcde', 'Burns': 'bde'}.get(c['profile'], 'de')
    descs = []
    if 'b' in v:
        W = words()
        if c['profile'] == 'E1':
            w = W['E1_contact_word']
        elif c['profile'] == 'Burns':
            w = W['Burns_word_S4']
        else:
            raise ValueError('(b) only for E1 and Burns')
        cl = WordCellClosure(prof, w, w['theorem_bound'])
        eng.closers.append(cl)
        descs.append('WordCellClosure %s (%d roles, %d links, bound %.12f, active=%s)' % (
            w['name'], cl.K, len(w['links']), w['theorem_bound'], cl.active))
    if 'c' in v:
        r = float(c.get('r', 0.03))
        assert c['profile'] == 'E1'
        cl = BallClosure(prof, r, profs)
        eng.closers.append(cl)
        descs.append('BallClosure r=%g (hypothetical for r > 0.01)' % r)
    if 'd' in v:
        from charge23 import make_charge_closer
        descs.append(make_charge_closer(eng, c, profs))
    if 'e' in v:
        descs.append('branching chainfirst_viol')
    return '; '.join(descs) if descs else 'none'
