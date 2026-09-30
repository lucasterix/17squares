"""Family-aware guided tied refinement (d1-tied-g10): the shadow is a FAMILY of near-packings (rattlers, sliders,
loose squares).  Each family PIECE assigns every tracked slot a target box in the actual frame (scaled to side T):
the FLOAT family hull of the square (random walk + single-square slack scans) united with a +-W/2 window around the
shadow point (+-WC/2 for corner squares), plus MARGIN.  A split (exact tbnb split) partitions every piece: a slot whose
target interval crosses the cut is sent to both sides (the piece's target is cut there).  Every child that receives
at least one piece is followed; children without pieces are SIBLINGS (family-free; left to the tbnb LP).  A node where
no cut is needed any more is a FAMILY LEAF (tied g10 leaf).  Floats only CHOOSE splits; all splits are exact.
Slots in `skip` are not tracked (their classes are not localised; the leaf leaves them out of the chains)."""
import math, json, itertools
from fractions import Fraction as F
from common import T, LF, THI, NFULL, tang, kdeg, fbox, in_piece, img_sq, d4_pt
import guide
tc = guide.tc


def canon_target(g, box):
    """canonical image (under D4 element g) of an actual-frame target box (x0, x1, y0, y1, t0, t1) (degrees);
    angles returned as the |theta| range in [0, 45]"""
    x0, x1, y0, y1, t0, t1 = box
    p = [d4_pt(g, x, y) for x in (x0, x1) for y in (y0, y1)]
    a, b = (t0, t1) if g < 4 else (-t1, -t0)
    if a >= 0:
        th = (a, b)
    elif b <= 0:
        th = (-b, -a)
    else:
        th = (0.0, max(-a, b))
    return (min(q[0] for q in p), max(q[0] for q in p), min(q[1] for q in p), max(q[1] for q in p), max(0.0, th[0]), min(45.0, th[1]))


def actual_cut(g, dim, cut):
    """the canonical half-plane {canon_dim <= cut} pulled back to the actual frame: (actual_dim, bound, 'le'|'ge')"""
    # canonical point = d4_pt(g, x, y); find which actual coordinate maps to the canonical one and its orientation
    e0 = d4_pt(g, 0.0, 0.0); ex = d4_pt(g, 1.0, 0.0); ey = d4_pt(g, 0.0, 1.0)
    q = 0 if dim == 'x' else 1
    dx, dy = ex[q] - e0[q], ey[q] - e0[q]
    if abs(dx) > 0.5:       # canonical coord = e0[q] + dx * x
        return ('x', (cut - e0[q]) / dx, 'le' if dx > 0 else 'ge')
    return ('y', (cut - e0[q]) / dy, 'le' if dy > 0 else 'ge')


def cut_box(box, adim, bound, side):
    x0, x1, y0, y1, t0, t1 = box
    if adim == 'x':
        x0, x1 = (x0, min(x1, bound)) if side == 'le' else (max(x0, bound), x1)
    else:
        y0, y1 = (y0, min(y1, bound)) if side == 'le' else (max(y0, bound), y1)
    return (x0, x1, y0, y1, t0, t1)


class Fam:
    def __init__(self, sqs, hulls, W, WC, ADEG, MARGIN=0.01, MARGIN_DEG=0.5, skip=(), WMAX=0.2, WMAXC=0.06):
        self.sqs = sqs; self.W = W; self.WC = WC; self.ADEG = ADEG; self.M = MARGIN; self.MD = MARGIN_DEG
        self.WMAX = WMAX; self.WMAXC = WMAXC
        self.skip = set(skip)
        self.base = {}
        for s, (x, y, th) in enumerate(sqs):
            if s in self.skip:
                h = hulls.get(s, (x, x, y, y, th, th))
                self.base[s] = self.clip((min(h[0], x), max(h[1], x), min(h[2], y), max(h[3], y), min(h[4], th), max(h[5], th)))
                continue
            corner = min(x, LF - x) < 0.8 and min(y, LF - y) < 0.8
            w = (WC if corner else W) / 2 - MARGIN
            b = [x - w, x + w, y - w, y + w, th - ADEG / 2 + MARGIN_DEG, th + ADEG / 2 - MARGIN_DEG]
            if s in hulls:
                h = hulls[s]
                b = [min(b[0], h[0]), max(b[1], h[1]), min(b[2], h[2]), max(b[3], h[3]), min(b[4], h[4]), max(b[5], h[5])]
            self.base[s] = self.clip(tuple(b))

    @staticmethod
    def clip(b):
        """clip a target box to the legal centre range (scaled packings at L <= T have centres >= r0 from the walls;
        the family itself lives at L > T and pokes out by ~2e-4): [r0 - 1/1024, T - r0 + 1/1024]"""
        x0, x1, y0, y1, t0, t1 = b
        ts = [math.radians(t) for t in (t0, t1)] + ([0.0] if t0 <= 0 <= t1 else [])
        r0 = min(0.5 * (abs(math.cos(t)) + abs(math.sin(t))) for t in ts)
        lo, hi = r0 - 1 / 1024, LF - r0 + 1 / 1024
        return (max(x0, lo), min(x1, hi), max(y0, lo), min(y1, hi), t0, t1)

    def piece0(self, asg):
        return {s: (asg[s][0], asg[s][1], self.base[s]) for s in self.base}

    def targets(self, pieces, i):
        """per piece: list of canonical target boxes (with margins) of the slots in class i"""
        out = []
        for pc in pieces:
            tl = []
            for s, (ci, g, box) in pc.items():
                if ci == i:
                    t = canon_target(g, box)
                    tl.append((t[0] - self.M, t[1] + self.M, t[2] - self.M, t[3] + self.M, max(0.0, t[4] - self.MD), min(45.0, t[5] + self.MD), s in self.skip))
            out.append(tl)
        return out

    def choose(self, classes, pieces, grid=1024):
        best = None
        for i, c in enumerate(classes):
            tls = self.targets(pieces, i)
            allt = [t for tl in tls for t in tl]
            if not allt or all(t[6] for t in allt):
                continue          # no tracked slot (only skipped ones): never localised
            x0, x1, y0, y1 = (F(str(v)) for v in c['box'])
            r0 = guide.r0_of(c['k0'])
            corner = x1 <= 1 and y1 <= 1 and max(len(tl) for tl in tls) >= 2
            trkt = [t for t in allt if not t[6]]        # skipped slots are passengers: they never choose cuts
            for dim, lo, hi, q in (('x', x0, x1, 0), ('y', y0, y1, 2)):
                ivs = sorted((t[q], t[q + 1]) for t in trkt)
                if corner:
                    ivs = sorted([(t[0], t[1]) for t in trkt] + [(t[2], t[3]) for t in trkt])
                # separation: a gap in the union of target intervals
                cut = None; mx = ivs[0][1]
                for a, b in ivs[1:]:
                    if a > mx + 1e-9:
                        cut = F(round((mx + a) / 2 * 4096), 4096); break
                    mx = max(mx, b)
                if cut is None:
                    trk = sorted((t[q], t[q + 1]) for t in allt if not t[6])
                    if corner:
                        trk = sorted([(t[0], t[1]) for t in allt if not t[6]] + [(t[2], t[3]) for t in allt if not t[6]])
                    tlo = max(min(v[0] for v in trk), r0 - 2.0 / grid); thi = min(max(v[1] for v in trk), LF - r0 + 2.0 / grid)
                    if float(lo) < tlo - 1e-9:
                        cut = guide.rgrid(tlo, grid, 'down')
                        if not lo < cut < hi:
                            cut = None
                    if cut is None and float(hi) > thi + 1e-9:
                        cut = guide.rgrid(thi, grid, 'up')
                    wmax = self.WMAXC if corner or (x1 <= 1 and y1 <= 1) else self.WMAX
                    if cut is None and thi - tlo > wmax:
                        # forced split inside the family (keeps leaf boxes g10-sized); pieces go to both children
                        cut = F(round((tlo + thi) / 2 * 4096), 4096)
                if cut is not None and lo < cut < hi:
                    ext = min(float(hi), LF - r0) - max(float(lo), r0)
                    sc = max(ext, float(hi - lo) * 0.01)
                    if best is None or sc > best[0]:
                        best = (sc, i, dim, str(cut))
        if best is not None:
            return best[1:]
        for i, c in enumerate(classes):
            allt = [t for tl in self.targets(pieces, i) for t in tl if not t[6]]
            if not allt:
                continue          # only skipped slots: never cut
            ivs = sorted((t[4], t[5]) for t in allt)
            cut = None; mx = ivs[0][1]
            for a, b in ivs[1:]:
                if a > mx:
                    km = int(round(math.tan(math.radians((mx + a) / 2) / 2) * 6000))
                    if c['k0'] < km < c['k1']:
                        cut = km
                    break
                mx = max(mx, b)
            if cut is None:
                tlo, thi = ivs[0][0], max(v[1] for v in ivs)
                klo = int(math.floor(math.tan(math.radians(tlo) / 2) * 6000)) if tlo > 0 else 0
                khi = min(NFULL, int(math.ceil(math.tan(math.radians(thi) / 2) * 6000)))
                if c['k0'] < klo < c['k1']:
                    cut = klo
                elif c['k0'] < khi < c['k1']:
                    cut = khi
            if cut is not None:
                sc = kdeg(c['k1']) - kdeg(c['k0'])
                if best is None or sc > best[0]:
                    best = (sc, i, 't', cut)
        return None if best is None else best[1:]

    def split_pieces(self, classes, pieces, spl, kids):
        """distribute the family pieces over the children: dict child index -> list of pieces"""
        i, dim, cut = spl
        n = classes[i]['n']
        out = {}
        for pc in pieces:
            S = sorted(s for s, v in pc.items() if v[0] == i)
            others = {s: ((v[0] if v[0] < i else v[0] - 1), v[1], v[2]) for s, v in pc.items() if v[0] != i}
            if dim == 'q':
                ch = kids[0]; qi = len(ch) - 1
                new = dict(others)
                for s in S:
                    g0, box = pc[s][1], pc[s][2]
                    # rotation image of the slot's shadow point in the quadrant (targets follow the same g)
                    ok = [g for g in range(8) if in_piece(ch[qi], img_sq(g, self.sqs[s]))]
                    assert ok, 'quadrant image missing'
                    new[s] = (qi, ok[0], box)
                out.setdefault(0, []).append(new)
                continue
            opts = []
            for s in S:
                g, box = pc[s][1], pc[s][2]
                t = canon_target(g, box)
                if dim in ('x', 'y'):
                    q = 0 if dim == 'x' else 2
                    cf = float(F(cut))
                    a, b = t[q], t[q + 1]
                    adim, bound, side = actual_cut(g, dim, cf)
                    o = []
                    if a <= cf:
                        o.append(('A', cut_box(box, adim, bound, side)))
                    if b >= cf:
                        o.append(('B', cut_box(box, adim, bound, 'ge' if side == 'le' else 'le')))
                else:
                    kc = cut
                    ta = math.tan(math.radians(t[4]) / 2) * 6000; tb = math.tan(math.radians(t[5]) / 2) * 6000
                    o = []
                    if ta <= kc:
                        o.append(('A', box))
                    if tb >= kc:
                        o.append(('B', box))
                opts.append(o)
            for combo in itertools.product(*opts):
                k = sum(1 for side, _ in combo if side == 'A')
                ch = kids[k]
                base = len(ch) - (1 if k else 0) - (1 if n - k else 0)
                new = dict(others)
                for s, (side, box) in zip(S, combo):
                    new[s] = ((base if side == 'A' else base + (1 if k else 0)), pc[s][1], box)
                out.setdefault(k, []).append(new)
        return out


def build(root_id, classes, sqs, fam, max_nodes=2000, quad=True):
    """returns (events-like list of dict(id, classes, split, kids, fam_children), leaves, siblings)"""
    asg = guide.assign(classes, sqs)
    assert asg is not None, 'shadow not in node'
    stack = [(root_id, classes, [fam.piece0(asg)])]
    splits = []; leaves = []; sibs = []
    while stack:
        nid, cl, pieces = stack.pop()
        if len(splits) > max_nodes:
            raise RuntimeError('too many family nodes')
        spl = None
        if quad:
            for i, c in enumerate(cl):
                if c['n'] >= 1 and guide.is_sym_square(c):
                    spl = (i, 'q', None); break
        if spl is None:
            spl = fam.choose(cl, pieces)
        if spl is None:
            leaves.append(dict(id=nid, classes=cl, pieces=pieces))
            continue
        kids = tc.split_children_tied(cl, tuple(spl))
        dist = fam.split_pieces(cl, pieces, spl, kids)
        splits.append(dict(id=nid, classes=cl, split=list(spl), kids=kids, fam_children=sorted(dist)))
        for j, ch in enumerate(kids):
            cid = '%s.%d' % (nid, j)
            if j in dist:
                stack.append((cid, ch, dist[j]))
            else:
                sibs.append(dict(id=cid, classes=ch))
    return splits, leaves, sibs
