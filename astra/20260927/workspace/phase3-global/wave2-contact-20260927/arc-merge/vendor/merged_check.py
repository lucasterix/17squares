"""
Independent EXACT checker for n2-cegar-arch proof logs (separate code path: no import of
cegar.py; all geometry re-derived in rational arithmetic with fractions.Fraction).

Claim checked: for the header (n, L, k, T0, CW) there is no packing of n closed unit squares
(pairwise disjoint interiors, contact allowed) in [0,L]^2.

Checks:
  (1) tiling: w = (L-1)/k with 2 w^2 < 1 (<= 1 centre per closed tile);
  (2) cube coverage: every n-subset of the k^2 tiles is D4-equivalent to a listed cube
      (D4 acting on tile centres by coordinates, independently of cegar.py's index formulas);
  (3) per cube: the cell tree is a partition cover of {tiles} x [-T0,T0]^n: root = full tiles and
      full intervals; each split has exactly two children obtained by splitting one interval (or
      one box) at an interior rational point; every leaf is closed by a nogood whose D4 image
      contains the leaf (same tiles, boxes and intervals contained);
  (4) per nogood: the inner refutation is valid: container-tightened boxes, pair disjunct covers
      regenerated from the recorded family codes (validity of each code re-proved exactly),
      pruned disjuncts box-infeasible, leaves with Farkas multipliers y >= 0 such that
      max over the box of (sum_r y_r a_r).z < sum_r y_r h_r  (strict), 'E' pairs with every
      disjunct box-infeasible, 'X' squares with empty tightened box.
Exit code 0 iff everything verifies; 1 otherwise; 2 on malformed input.
"""
import sys, json, itertools, math
from fractions import Fraction as F


def cs(t):
    d = 1 + t * t
    return (1 - t * t) / d, (2 * t) / d


def omega_cs(c, s):
    return abs(c) + abs(s)


def rmin(a, b):
    if a <= 0 <= b:
        return F(1, 2)
    return min(omega_cs(*cs(a)), omega_cs(*cs(b))) / 2


def cos_sin_diff(t1, t2):
    """cos, sin of theta(t1) - theta(t2)."""
    c1, s1 = cs(t1); c2, s2 = cs(t2)
    return c1 * c2 + s1 * s2, s1 * c2 - c1 * s2


def hmin(iv_i, iv_j):
    """min over theta_i in iv_i, theta_j in iv_j of (1 + omega(theta_i - theta_j))/2 (exact lower
    bound; equal to the min when no multiple of 90 deg lies in the difference range)."""
    (ai, bi), (aj, bj) = iv_i, iv_j
    if ai <= bj and aj <= bi:
        return F(1)
    vals = []
    for ti in (ai, bi):
        for tj in (aj, bj):
            c, s = cos_sin_diff(ti, tj)
            if c <= 0:
                return F(1)
            vals.append(1 + c + abs(s))
    return min(vals) / 2


def rot(m, x, y):
    for _ in range(m):
        x, y = -y, x
    return x, y


def box_range(nx, ny, off):
    dxmin, dxmax, dymin, dymax = off
    hi = (nx * dxmax if nx > 0 else nx * dxmin) + (ny * dymax if ny > 0 else ny * dymin)
    lo = (nx * dxmin if nx > 0 else nx * dxmax) + (ny * dymin if ny > 0 else ny * dymax)
    return lo, hi


class Fail(Exception):
    pass


def family(a, b, m, H, off, code, CW):
    """regenerate + validate the cover of one normal family; returns list of (nx, ny, h)."""
    if code == 'P':
        if a != b:
            raise Fail('P code on non-point arc')
        c, s = cs(a)
        ex, ey = rot(m, c, s)
        return [(ex, ey, H)]
    if a >= b:
        raise Fail('non-point code on point/empty arc')
    if code == 'C':
        K = max(2, math.ceil((b - a) / CW))
        pts = [rot(m, *cs(a + (b - a) * q / K)) for q in range(K + 1)]
        out = [(pts[0][0], pts[0][1], H), (pts[-1][0], pts[-1][1], H)]
        for q in range(K):
            (c0, s0), (c1, s1) = pts[q], pts[q + 1]
            out.append((c0 + c1, s0 + s1, H * (1 + c0 * c1 + s0 * s1)))
        return out
    if len(code) != 3 or code[0] != 'T':
        raise Fail('bad code %r' % code)
    ia, ib = code[1] == '1', code[2] == '1'
    tm = (a + b) / 2
    cm, sm = cs(tm)
    ca, sa = cs(a); cb, sb = cs(b)
    sda = sa * cm - ca * sm            # sin(theta_a - theta_m) (<= 0)
    sdb = sb * cm - cb * sm            # sin(theta_b - theta_m) (>= 0)
    cda = ca * cm + sa * sm
    cdb = cb * cm + sb * sm
    if not (sda <= 0 <= sdb and cda > 0 and cdb > 0):
        raise Fail('T code: arc not within (-90,90) of its t-midpoint')
    ex, ey = rot(m, cm, sm)
    px, py = -ey, ex
    Plo, Phi = box_range(px, py, off)
    Bmax = max(Phi * sdb, Plo * sda)
    if not Bmax < H:
        raise Fail('T code invalid: Bmax >= H')
    if Plo < 0 and not ia:
        raise Fail('T code: sa-disjunct required')
    if Phi > 0 and not ib:
        raise Fail('T code: sb-disjunct required')
    if not (ia or ib):
        raise Fail('T code: empty')
    out = []
    if ia:
        out.append((ex + sda * px, ey + sda * py, H))
    if ib:
        out.append((ex + sdb * px, ey + sdb * py, H))
    return out


class Checker:
    def __init__(self, hdr):
        self.n = hdr['n']
        self.L = F(hdr['L'])
        self.k = hdr['k']
        self.T0 = F(hdr['T0'])
        self.CW = F(hdr['CW'])
        self.w = (self.L - 1) / self.k
        if not 2 * self.w * self.w < 1:
            raise Fail('tile diagonal >= 1')
        if not self.T0 * self.T0 + 2 * self.T0 - 1 > 0:   # T0 > sqrt2 - 1  <=> T0^2 + 2 T0 - 1 > 0
            raise Fail('T0 does not cover 45 deg')
        self.edges = [F(1, 2) + i * self.w for i in range(self.k + 1)]
        self.stats = dict(leaves=0, E=0, X=0, B=0, pruned=0, min_margin=None, pairs_regen=0)

    # ---------- tiles and D4 (coordinate based)
    def tile_box(self, t):
        i, j = t % self.k, t // self.k
        e = self.edges
        return (e[i], e[i + 1], e[j], e[j + 1])

    def d4_point(self, g, x, y):
        L = self.L
        # g = (r, f): rotate by r quarter turns about the centre, then reflect in the diagonal if f
        r, f = g % 4, g // 4
        for _ in range(r):
            x, y = L - y, x
        if f:
            x, y = y, x
        return x, y

    def tile_of_point(self, x, y):
        i = int((x - F(1, 2)) / self.w)
        j = int((y - F(1, 2)) / self.w)
        return j * self.k + i

    def d4_tile(self, g, t):
        b = self.tile_box(t)
        cx, cy = (b[0] + b[1]) / 2, (b[2] + b[3]) / 2
        x, y = self.d4_point(g, cx, cy)
        return self.tile_of_point(x, y)

    def d4_box(self, g, box):
        xs = []
        for (x, y) in ((box[0], box[2]), (box[1], box[3])):
            xs.append(self.d4_point(g, x, y))
        (x1, y1), (x2, y2) = xs
        return (min(x1, x2), max(x1, x2), min(y1, y2), max(y1, y2))

    @staticmethod
    def d4_iv(g, a, b):
        # rotation keeps theta mod 90; the diagonal reflection maps theta -> 90 - theta = -theta mod 90
        return (a, b) if g // 4 == 0 else (-b, -a)

    # ---------- inner proof
    def tight_boxes(self, members):
        out = []
        for (tile, box, iv) in members:
            r = rmin(*iv)
            out.append((max(box[0], r), min(box[1], self.L - r), max(box[2], r), min(box[3], self.L - r)))
        return out

    def pair_list(self, i, j, members, tb, codes):
        ivi, ivj = members[i][2], members[j][2]
        (a1,b1),(a2,b2)=sorted((ivi,ivj))
        arcs=[(a1,max(b1,b2))] if a2<=b1 else [(a1,b1),(a2,b2)]
        if len(codes) != 4*len(arcs):
            raise Fail('wrong merged family code count')
        H = hmin(ivi, ivj)
        off = (tb[j][0] - tb[i][1], tb[j][1] - tb[i][0], tb[j][2] - tb[i][3], tb[j][3] - tb[i][2])
        out = []
        q = 0
        for m in range(4):
            for (a, b) in arcs:
                out.extend(family(a, b, m, H, off, codes[q], self.CW))
                q += 1
        self.stats['pairs_regen'] += 1
        return out, off

    def verify_proof(self, pf, members):
        n = len(members)
        tb = self.tight_boxes(members)
        pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
        lo = [None] * (2 * n); hi = [None] * (2 * n)
        for s in range(n):
            lo[s], hi[s], lo[n + s], hi[n + s] = tb[s][0], tb[s][1], tb[s][2], tb[s][3]
        self._verify(pf, members, tb, pairs, lo, hi, [])

    def _verify(self, pf, members, tb, pairs, lo, hi, rows):
        n = len(members)
        tag = pf[0]
        if tag == 'X':
            s = pf[1]
            if not (tb[s][0] > tb[s][1] or tb[s][2] > tb[s][3]):
                raise Fail('X leaf: box not empty')
            self.stats['X'] += 1
            return
        if tag == 'E':
            i, j = pairs[pf[1]]
            D, off = self.pair_list(i, j, members, tb, pf[2])
            for (nx, ny, h) in D:
                if not box_range(nx, ny, off)[1] < h:
                    raise Fail('E leaf: disjunct box-feasible')
            self.stats['E'] += 1
            return
        if tag == 'L':
            y = [F(v) for v in pf[1]]
            if len(y) != len(rows):
                raise Fail('L leaf: %d multipliers for %d rows' % (len(y), len(rows)))
            if any(v < 0 for v in y):
                raise Fail('negative multiplier')
            c = [F(0)] * (2 * n)
            rhs = F(0)
            for yr, (i, j, nx, ny, h) in zip(y, rows):
                if yr == 0:
                    continue
                c[i] -= yr * nx; c[n + i] -= yr * ny
                c[j] += yr * nx; c[n + j] += yr * ny
                rhs += yr * h
            mx = sum((cv * hi[v] if cv > 0 else cv * lo[v]) for v, cv in enumerate(c) if cv != 0)
            if not mx < rhs:
                raise Fail('Farkas certificate fails (max %s >= rhs %s)' % (float(mx), float(rhs)))
            marg = rhs - mx
            if self.stats['min_margin'] is None or marg < self.stats['min_margin']:
                self.stats['min_margin'] = marg
            self.stats['leaves'] += 1
            return
        if tag == 'B':
            i, j = pairs[pf[1]]
            D, off = self.pair_list(i, j, members, tb, pf[2])
            kids = {}
            for k, sub in pf[3]:
                if k in kids or not (0 <= k < len(D)):
                    raise Fail('bad child index')
                kids[k] = sub
            for k, (nx, ny, h) in enumerate(D):
                if k in kids:
                    self._verify(kids[k], members, tb, pairs, lo, hi, rows + [(i, j, nx, ny, h)])
                else:
                    if not box_range(nx, ny, off)[1] < h:
                        raise Fail('missing child for box-feasible disjunct')
                    self.stats['pruned'] += 1
            self.stats['B'] += 1
            return
        raise Fail('unknown proof tag %r' % tag)


def parse_members(m):
    return [(t, tuple(F(v) for v in b), (F(iv[0]), F(iv[1]))) for (t, b, iv) in m]


def parse_cell(x):
    return [(tuple(F(v) for v in b), (F(iv[0]), F(iv[1]))) for (b, iv) in x]


def main(path):
    import gzip
    fh = gzip.open(path, 'rt') if path.endswith('.gz') else open(path)
    recs = [json.loads(l) for l in fh]
    hdr = recs[0]
    if hdr.get('t') != 'hdr':
        print('malformed: no header'); return 2
    C = Checker(hdr)
    n = C.n
    if recs[-1].get('t') != 'end' or recs[-1].get('status') != 'CLOSED':
        print('FAIL: log does not end with status CLOSED'); return 1
    cubes = {}
    ngs = {}
    cells = {}
    for r in recs[1:-1]:
        t = r['t']
        if t == 'cube':
            cubes[r['id']] = r['tiles']
        elif t == 'ng':
            ngs[r['id']] = (parse_members(r['m']), r['pf'])
        elif t == 'cell':
            cells.setdefault(r['c'], {})[r['id']] = r
        elif t == 'found':
            print('FAIL: found record in an UNSAT log'); return 1
        else:
            print('malformed record', t); return 2
    fails = []
    # (2) coverage mod D4
    K2 = C.k * C.k
    listed = set()
    for cid, tiles in cubes.items():
        if len(tiles) != n or len(set(tiles)) != n:
            fails.append('cube %d malformed' % cid)
        listed.add(frozenset(tiles))
    orbit_missing = 0
    nsub = 0
    for sub in itertools.combinations(range(K2), n):
        nsub += 1
        ok = False
        for g in range(8):
            if frozenset(C.d4_tile(g, t) for t in sub) in listed:
                ok = True
                break
        if not ok:
            orbit_missing += 1
    if orbit_missing:
        fails.append('%d tile subsets not covered mod D4' % orbit_missing)
    # (4) nogoods
    ng_ok = {}
    for nid, (mem, pf) in ngs.items():
        try:
            C.verify_proof(pf, mem)
            ng_ok[nid] = True
        except Fail as e:
            ng_ok[nid] = False
            fails.append('nogood %d: %s' % (nid, e))
    # (3) cell trees
    ncells = 0
    for cid, tiles in cubes.items():
        cs_ = cells.get(cid, {})
        ncells += len(cs_)
        kids = {}
        roots = []
        for idx, r in cs_.items():
            if r['p'] == -1:
                roots.append(idx)
            else:
                kids.setdefault(r['p'], []).append(idx)
        if len(roots) != 1:
            fails.append('cube %d: %d roots' % (cid, len(roots))); continue
        root = cs_[roots[0]]
        rc = parse_cell(root['x'])
        for s, t in enumerate(tiles):
            if rc[s][0] != C.tile_box(t) or rc[s][1] != (-C.T0, C.T0):
                fails.append('cube %d: root cell is not full' % cid)
                break
        stack = [roots[0]]
        seen = 0
        while stack:
            idx = stack.pop()
            seen += 1
            r = cs_[idx]
            cell = parse_cell(r['x'])
            st = r['st']
            ch = kids.get(idx, [])
            if st in ('sa', 'sb'):
                if len(ch) != 2:
                    fails.append('cube %d cell %d: %d children' % (cid, idx, len(ch))); continue
                s = r['sq']; mid = F(r['mid'])
                exp = []
                if st == 'sa':
                    a, b = cell[s][1]
                    if not a < mid < b:
                        fails.append('cube %d cell %d: bad angle split' % (cid, idx)); continue
                    for (u, v) in ((a, mid), (mid, b)):
                        c2 = list(cell); c2[s] = (cell[s][0], (u, v)); exp.append(c2)
                else:
                    bx = cell[s][0]; ax = r['ax']
                    lo_, hi_ = (bx[0], bx[1]) if ax == 0 else (bx[2], bx[3])
                    if not lo_ < mid < hi_:
                        fails.append('cube %d cell %d: bad box split' % (cid, idx)); continue
                    for (u, v) in ((lo_, mid), (mid, hi_)):
                        nb = (u, v, bx[2], bx[3]) if ax == 0 else (bx[0], bx[1], u, v)
                        c2 = list(cell); c2[s] = (nb, cell[s][1]); exp.append(c2)
                got = [parse_cell(cs_[c]['x']) for c in ch]
                if sorted(map(repr, got)) != sorted(map(repr, exp)):
                    fails.append('cube %d cell %d: children do not match split' % (cid, idx)); continue
                stack.extend(ch)
            elif st == 'ng':
                if ch:
                    fails.append('cube %d cell %d: closed cell has children' % (cid, idx))
                nid = r['ng']; g = r['g']
                if nid not in ngs or not ng_ok.get(nid):
                    fails.append('cube %d cell %d: nogood %s missing/invalid' % (cid, idx, nid)); continue
                cmap = {tiles[s]: cell[s] for s in range(n)}
                ok = True
                for (t, b, iv) in ngs[nid][0]:
                    t2 = C.d4_tile(g, t)
                    b2 = C.d4_box(g, b)
                    iv2 = C.d4_iv(g, *iv)
                    if t2 not in cmap:
                        ok = False; break
                    cb, civ = cmap[t2]
                    if not (iv2[0] <= civ[0] and civ[1] <= iv2[1] and b2[0] <= cb[0] and cb[1] <= b2[1]
                            and b2[2] <= cb[2] and cb[3] <= b2[3]):
                        ok = False; break
                if not ok:
                    fails.append('cube %d cell %d: nogood %d (g=%d) does not contain the cell' % (cid, idx, nid, g))
            else:
                fails.append('cube %d cell %d: open status %s' % (cid, idx, st))
        if seen != len(cs_):
            fails.append('cube %d: %d cells unreachable' % (cid, len(cs_) - seen))
    res = dict(file=path, n=n, L=str(C.L), Lf=float(C.L), k=C.k, subsets=nsub, cubes=len(cubes),
               orbit_missing=orbit_missing, cells=ncells, nogoods=len(ngs),
               nogoods_ok=sum(ng_ok.values()), fails=len(fails), **{k: v for k, v in C.stats.items() if k != 'min_margin'},
               min_margin=(float(C.stats['min_margin']) if C.stats['min_margin'] is not None else None))
    print(json.dumps(res))
    for f in fails[:10]:
        print('FAIL:', f)
    return 0 if not fails else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
