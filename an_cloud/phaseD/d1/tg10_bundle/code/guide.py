"""Guided tied refinement along a near-packing (shadow): positions first, basin-centred cuts, exact tbnb splits.

Starting from a tbnb node (tied classes), repeatedly choose a split (i, dim, cut) of a class that holds shadow
squares and apply tbnb_certify.split_children_tied (exact; the certifier replays it).  The on-path child is the
one whose counts match the shadow; all other children are siblings (they do not contain the shadow in the tracked
assignment).  Stops when every shadow class has legal position extent <= W around its shadow points and angle
window <= ADEG around its shadow angles (classes listed in `skip` -- e.g. a dropped rattler -- are not localised).
Floats are used only to CHOOSE splits; every split is an exact tbnb split (rational cut / chain index)."""
import sys, os, math, json
from fractions import Fraction as F
from common import T, LF, THI, NFULL, tang, kdeg, fbox, in_piece, img_sq, d4_pt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sbx'))
import tbnb_certify as tc


def r0_of(k0):
    if k0 == 0:
        return 0.5
    a = 2 * math.atan(float(tang(k0)))
    return 0.5 * (math.cos(a) + math.sin(a))


def assign(classes, sqs):
    """matching slot -> (class index, g) with g(sq) in the piece, class capacities n."""
    cand = []
    for s, sq in enumerate(sqs):
        cs = []
        for i, c in enumerate(classes):
            for g in range(8):
                if in_piece(c, img_sq(g, sq)):
                    cs.append((i, g)); break
        cand.append(cs)
    cap = {i: c['n'] for i, c in enumerate(classes)}
    owner = {i: [] for i in cap}           # class -> list of (slot, g)

    def aug(s, seen):
        for i, g in cand[s]:
            if i in seen:
                continue
            seen.add(i)
            if len(owner[i]) < cap[i]:
                owner[i].append((s, g)); return True
            for j, (s2, g2) in enumerate(owner[i]):
                if aug(s2, seen):
                    owner[i][j] = (s, g); return True
        return False
    for s in range(len(sqs)):
        if not aug(s, set()):
            return None
    out = {}
    for i, lst in owner.items():
        for s, g in lst:
            out[s] = (i, g)
    return out


def rgrid(v, grid, mode):
    q = v * grid
    return F(math.floor(q) if mode == 'down' else math.ceil(q), grid)


def choose(classes, asg, sqs, W0, ADEG, skip=(), grid=1024, SEP=0.02, ASEP=None, CSEP=0.02, WC=None):
    """next split or None.  asg: slot -> (class idx, g)."""
    by = {}
    for s, (i, g) in asg.items():
        if s in skip:
            continue
        by.setdefault(i, []).append(s)
    best = None
    for i, S in by.items():
        c = classes[i]
        x0, x1, y0, y1 = (F(str(v)) for v in c['box'])
        r0 = r0_of(c['k0'])
        pts = [img_sq(asg[s][1], sqs[s]) for s in S]
        tg = [target_box(asg[s][1], HULLS[s]) if s in HULLS else None for s in S]
        # corner squares (canonical centre within 4/5 of two walls) get the tighter tolerance WC
        W = W0 if WC is None or not all(min(p[0], LF - p[0]) < 0.8 and min(p[1], LF - p[1]) < 0.8 for p in pts) else WC
        for dim, lo, hi, vals in (('x', x0, x1, sorted(p[0] for p in pts)), ('y', y0, y1, sorted(p[1] for p in pts))):
            llo, lhi = max(float(lo), r0), min(float(hi), LF - r0)
            ext = lhi - llo
            cut = None
            gaps = [(vals[j + 1] - vals[j], j) for j in range(len(vals) - 1)]
            corner = x1 <= 1 and y1 <= 1 and len(S) >= 2
            if gaps and max(gaps)[0] > (CSEP if corner else SEP):
                gp, j = max(gaps)
                cut = F(round((vals[j] + vals[j + 1]) / 2 * 4096), 4096)
            else:
                tlo, thi = vals[0] - W / 2, vals[-1] + W / 2
                if any(t is not None for t in tg):
                    # family-aware: the class box must contain every member's family hull (+ margin) and the
                    # +-W/2 window around the shadow point
                    q = 0 if dim == 'x' else 2
                    tlo = min([tlo] + [t[q] - MARGIN for t in tg if t is not None])
                    thi = max([thi] + [t[q + 1] + MARGIN for t in tg if t is not None])
                if corner:
                    # corner piece: common cuts in x and y (box symmetric under the diagonal reflection, so
                    # the two orientations of a corner square merge into one image in the leaf)
                    tlo = min(tlo, min(min(p[0] for p in pts), min(p[1] for p in pts)) - W / 2)
                    thi = max(thi, max(max(p[0] for p in pts), max(p[1] for p in pts)) + W / 2)
                # the legal centre range starts at r0 (scaled packings at L <= T): trim the nominal box to just
                # below it (the cut-off sibling is 'empty' by the exact envelope test)
                tlo = max(tlo, r0 - 2.0 / grid); thi = min(thi, LF - r0 + 2.0 / grid)
                if float(lo) < tlo - 1e-9:
                    cut = rgrid(tlo, grid, 'down')
                    if not lo < cut < hi:
                        cut = None
                if cut is None and float(hi) > thi + 1e-9:
                    cut = rgrid(thi, grid, 'up')
            if cut is not None and lo < cut < hi:
                sc = max(ext, float(hi - lo) * 0.01)
                if best is None or sc > best[0]:
                    best = (sc, i, dim, str(cut))
    if best is not None:
        return best[1:]
    # angles (after all positions): per slot the interval [theta -+ ADEG/2] united with its family hull (+ margin)
    for i, S in by.items():
        c = classes[i]
        ivs = []
        for s_ in S:
            th = abs(img_sq(asg[s_][1], sqs[s_])[2])
            a, b = th - ADEG / 2, th + ADEG / 2
            if s_ in HULLS:
                tb = target_box(asg[s_][1], HULLS[s_])
                a, b = min(a, tb[4] - MARGIN_DEG), max(b, tb[5] + MARGIN_DEG)
            ivs.append((max(0.0, a), min(45.0, b), th))
        ivs.sort()
        # separation between slots whose intervals are disjoint
        cut = None
        for q in range(len(ivs) - 1):
            if ivs[q][1] < ivs[q + 1][0]:
                km = int(round(math.tan(math.radians((ivs[q][1] + ivs[q + 1][0]) / 2) / 2) * 6000))
                if c['k0'] < km < c['k1']:
                    cut = km; break
        if cut is not None:
            sc = 100.0
            if best is None or sc > best[0]:
                best = (sc, i, 't', cut)
            continue
        tlo, thi = min(v[0] for v in ivs), max(v[1] for v in ivs)
        klo = int(math.floor(math.tan(math.radians(tlo) / 2) * 6000)) if tlo > 0 else 0
        khi = min(NFULL, int(math.ceil(math.tan(math.radians(thi) / 2) * 6000)))
        if c['k0'] < klo < c['k1']:
            sc = kdeg(c['k1']) - kdeg(c['k0'])
            if best is None or sc > best[0]:
                best = (sc, i, 't', klo)
        elif c['k0'] < khi < c['k1']:
            sc = kdeg(c['k1']) - kdeg(c['k0'])
            if best is None or sc > best[0]:
                best = (sc, i, 't', khi)
    return None if best is None else best[1:]


HULLS = {}           # slot -> (x0, x1, y0, y1, th0, th1): FLOAT family hull at side T (actual frame), degrees
MARGIN = 0.01; MARGIN_DEG = 0.5


def target_box(g, h):
    """canonical image (under the slot's fixed D4 element g) of a family hull; angles as |theta| range"""
    x0, x1, y0, y1, t0, t1 = h
    p = [d4_pt(g, x, y) for x in (x0, x1) for y in (y0, y1)]
    a = sorted([t0, t1]) if g < 4 else sorted([-t1, -t0])
    lo, hi = a
    if lo >= 0:
        th = (lo, hi)
    elif hi <= 0:
        th = (-hi, -lo)
    else:
        th = (0.0, max(-lo, hi))
    return (min(q[0] for q in p), max(q[0] for q in p), min(q[1] for q in p), max(q[1] for q in p), th[0], th[1])


def follow(classes, asg, sqs, spl):
    """children of the split and the on-path child index + new assignment"""
    i, dim, cut = spl
    kids = tc.split_children_tied(classes, (i, dim, cut))
    S = [s for s, (j, g) in asg.items() if j == i]
    others = {s: (j if j < i else j - 1, g) for s, (j, g) in asg.items() if j != i}
    if dim == 'q':
        ch = kids[0]; qi = len(ch) - 1
        new = dict(others)
        for s in S:
            ok = [g for g in range(8) if in_piece(ch[qi], img_sq(g, sqs[s]))]
            assert ok, 'quadrant image missing'
            new[s] = (qi, ok[0])
        return kids, 0, new
    inA = []
    for s in S:
        p = img_sq(asg[s][1], sqs[s])
        if dim == 'x':
            a = p[0] <= float(F(cut))
        elif dim == 'y':
            a = p[1] <= float(F(cut))
        else:
            a = math.tan(math.radians(abs(p[2])) / 2) * 6000 <= cut
        inA.append(a)
    k = sum(inA); n = classes[i]['n']
    ch = kids[k]
    base = len(ch) - (1 if k else 0) - (1 if n - k else 0)
    new = dict(others)
    for s, a in zip(S, inA):
        new[s] = ((base if a else base + (1 if k else 0)), asg[s][1])
    for s, (j, g) in new.items():
        assert in_piece(ch[j], img_sq(g, sqs[s])), ('lost shadow square', s, spl)
    return kids, k, new


def is_sym_square(c):
    x0, x1, y0, y1 = (F(str(v)) for v in c['box'])
    return x0 == y0 and x1 == y1 and x0 + x1 == T and x0 < x1


def run(root_id, classes, sqs, W, ADEG, skip=(), max_depth=400, quad=True, WC=None):
    """returns path = list of dict(id, classes, split, kids) and the final (localised) node"""
    asg = assign(classes, sqs)
    assert asg is not None, 'shadow not in node'
    path = []
    nid = root_id
    for depth in range(max_depth):
        spl = None
        if quad:
            for i, c in enumerate(classes):
                if c['n'] >= 1 and is_sym_square(c):
                    spl = (i, 'q', None); break
        if spl is None:
            spl = choose(classes, asg, sqs, W, ADEG, skip, WC=WC)
        if spl is None:
            return path, dict(id=nid, classes=classes, asg=asg)
        kids, k, asg = follow(classes, asg, sqs, spl)
        path.append(dict(id=nid, classes=classes, split=list(spl), kids=kids, onpath=k))
        nid = '%s.%d' % (nid, k)
        classes = kids[k]
    raise RuntimeError('max depth')
