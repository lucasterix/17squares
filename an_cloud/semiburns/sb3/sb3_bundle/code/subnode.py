"""subnode.py -- member-centred sub-node (window kid) of a TIED sibling node around an exact census member.

For an exact configuration (side Lm, centres (x,y), orientations (c,s), e3 census) inside a tied node: stretched
centres xi = (x,y) T/Lm; D4 images (tg10 convention) with the canonical tilt t = tan(tau/2), tau in [0, 90) the image
angle mod 90 (e3_verify_conf convention); admissible (square, class, image) triples; a perfect matching squares ->
class slots; per class the window = hull of the matched images +- dpos in x and y, t-cells +- dk, intersected with the
class piece.  The window node is a kid of the sibling under tbnb's tied splits (all n_k squares of class k in the
window); the cuts needed are counted (a cut is interior if it lies strictly inside the class range).
Positions / tilts are exact Fractions; the matching and the windows are exact; nothing here is a proof."""
import json, math
from fractions import Fraction as F

T = F(4675530093604551, 10 ** 15); THI = F(20711, 50000); NFULL = 2486


def canon_tilt(c, s):
    for _ in range(4):
        if c > 0 and s >= 0:
            break
        c, s = -s, c
    return s / (1 + c)


def images(x, y, c, s):
    out = []
    for g in range(8):
        X, Y = x, y
        for _ in range(g % 4):
            X, Y = T - Y, X
        cc, ss = c, s
        if g >= 4:
            X, Y = Y, X; cc, ss = s, c
        out.append((g, X, Y, canon_tilt(cc, ss)))
    return out


def admissible(im, cl):
    x0, x1, y0, y1 = (F(str(v)) for v in cl['box'])
    a, b = F(int(cl['k0']), 6000), min(F(int(cl['k1']), 6000), THI)
    g, X, Y, t = im
    return x0 <= X <= x1 and y0 <= Y <= y1 and a <= t <= b


def match(conf, classes):
    """conf: list of (x, y, c, s) Fractions at side Lm (already stretched to T). Returns slot assignment
    [(class k, square i, image)] or None"""
    slots = [k for k, c in enumerate(classes) for _ in range(int(c['n']))]
    adm = []
    for i, sq in enumerate(conf):
        ims = images(*sq)
        adm.append({k: [im for im in ims if admissible(im, classes[k])] for k in range(len(classes))})
    owner = [None] * len(slots)

    def aug(i, seen):
        for j, k in enumerate(slots):
            if j in seen or not adm[i][k]:
                continue
            seen.add(j)
            if owner[j] is None or aug(owner[j], seen):
                owner[j] = i; return True
        return False
    for i in range(len(conf)):
        if not aug(i, set()):
            return None
    return [(slots[j], owner[j], adm[owner[j]][slots[j]]) for j in range(len(slots))]


def window_node(classes, conf, dpos=F(1, 100), dk=12):
    m = match(conf, classes)
    if m is None:
        return None, None
    per = {}
    for k, i, ims in m:
        per.setdefault(k, []).extend(ims[:1])
    out = []; cuts = 0
    for k, cl in enumerate(classes):
        x0, x1, y0, y1 = (F(str(v)) for v in cl['box'])
        k0, k1 = int(cl['k0']), int(cl['k1'])
        ims = per[k]
        wx0 = max(x0, min(im[1] for im in ims) - dpos); wx1 = min(x1, max(im[1] for im in ims) + dpos)
        wy0 = max(y0, min(im[2] for im in ims) - dpos); wy1 = min(y1, max(im[2] for im in ims) + dpos)
        tlo = min(im[3] for im in ims); thi = max(im[3] for im in ims)
        wk0 = max(k0, math.floor(tlo * 6000) - dk); wk1 = min(k1, math.ceil(thi * 6000) + dk)
        wk1 = max(wk1, wk0 + 1)
        cuts += (wx0 > x0) + (wx1 < x1) + (wy0 > y0) + (wy1 < y1) + (wk0 > k0) + (wk1 < k1)
        out.append(dict(name=cl.get('name', 'c'), n=int(cl['n']), box=[str(wx0), str(wx1), str(wy0), str(wy1)],
                        k0=wk0, k1=wk1, signs=[1]))
    return out, cuts


def load_conf(rec):
    Lm = F(rec['L'])
    return [(F(s[0]) * T / Lm, F(s[1]) * T / Lm, F(s[2]), F(s[3])) for s in rec['squares']]


def point_node(conf, eps=F(1, 10 ** 6), dk=1):
    """untied point node (17 classes, n = 1) around the configuration in its own frame (for the SEMI witness)"""
    out = []
    for (x, y, c, s) in conf:
        tf = float(canon_tilt(c, s))            # tan(tau/2), tau in [0, 90); FLOAT, only to find the witness
        th = 2 * math.atan(tf)
        if th > math.pi / 4:
            th -= math.pi / 2
        tt = math.tan(th / 2); kk = abs(tt) * 6000
        k0 = max(0, math.floor(kk) - dk); k1 = min(NFULL, math.ceil(kk) + dk)
        sg = [-1, 1] if k0 == 0 else ([1] if tt > 0 else [-1])
        out.append(dict(name='m', n=1, box=[str(max(F(0), x - eps)), str(min(T, x + eps)), str(max(F(0), y - eps)),
                                            str(min(T, y + eps))], k0=k0, k1=k1, signs=sg))
    return out


def window_pocket(classes, conf, pocket_sq, dpos=F(2, 100), dk=25, angles=True, positions=True):
    """narrow only the classes that hold a pocket square (member indices pocket_sq); returns (node, cuts, kids)"""
    m = match(conf, classes)
    if m is None:
        return None, None, None
    per = {}; pk = set()
    for k, i, ims in m:
        per.setdefault(k, []).extend(ims[:1])
        if i in pocket_sq:
            pk.add(k)
    out = []; cuts = 0; kids = 0
    for k, cl in enumerate(classes):
        if k not in pk:
            out.append(dict(cl)); continue
        x0, x1, y0, y1 = (F(str(v)) for v in cl['box'])
        k0, k1 = int(cl['k0']), int(cl['k1']); n = int(cl['n'])
        ims = per[k]
        wx0, wx1, wy0, wy1, wk0, wk1 = x0, x1, y0, y1, k0, k1
        if positions:
            wx0 = max(x0, min(im[1] for im in ims) - dpos); wx1 = min(x1, max(im[1] for im in ims) + dpos)
            wy0 = max(y0, min(im[2] for im in ims) - dpos); wy1 = min(y1, max(im[2] for im in ims) + dpos)
        if angles:
            tlo = min(im[3] for im in ims); thi = max(im[3] for im in ims)
            wk0 = max(k0, math.floor(tlo * 6000) - dk); wk1 = min(k1, math.ceil(thi * 6000) + dk)
        for c_ in ((wx0 > x0) + (wx1 < x1), (wy0 > y0) + (wy1 < y1), (wk0 > k0) + (wk1 < k1)):
            cuts += c_
            kids += math.comb(n + c_, c_) - 1          # complement kids of this tied split (all-inside kid excluded)
        out.append(dict(name=cl.get('name', 'c'), n=n, box=[str(wx0), str(wx1), str(wy0), str(wy1)], k0=wk0, k1=wk1, signs=[1]))
    return out, cuts, kids


def window_sep(classes, conf, pocket_sq, dpos=F(2, 100), dk=25, which='all', angles=True, drop_rest=False,
               dpos_free=None, dk_free=None):
    """separated window kid: every selected square (which='all': all 17; 'pocket': the member's pocket squares) gets
    its own class (n = 1) = its matched image +- dpos (x, y) and +- dk t-cells, intersected with its class piece;
    windows of the same class that overlap (box and t) are merged into one hull class with n = count; the unselected
    squares of a class stay in a remainder class with the full class piece (a superset of every split kid).
    drop_rest: remainder squares are dropped (keep 0; sub-packing lemma).  Returns (classes, keep, cuts)."""
    m = match(conf, classes)
    if m is None:
        return None, None, None, None
    wins = {}; rem = {k: int(c['n']) for k, c in enumerate(classes)}; cuts = 0
    for k, i, ims in m:
        if which != 'all' and i not in pocket_sq:
            continue
        cl = classes[k]
        x0, x1, y0, y1 = (F(str(v)) for v in cl['box'])
        k0, k1 = int(cl['k0']), int(cl['k1'])
        im = ims[0]
        dp, dkk, ang = dpos, dk, angles
        if i not in pocket_sq:                     # free square (only with which='all')
            dp = dpos if dpos_free is None else dpos_free
            ang = angles if dk_free is None else (dk_free > 0)
            dkk = dk if dk_free is None else dk_free
        w = [max(x0, im[1] - dp), min(x1, im[1] + dp), max(y0, im[2] - dp), min(y1, im[2] + dp),
             max(k0, math.floor(im[3] * 6000) - dkk) if ang else k0, min(k1, math.ceil(im[3] * 6000) + dkk) if ang else k1, 1,
             i in pocket_sq]
        w[5] = max(w[5], w[4] + 1)
        wins.setdefault(k, []).append(w); rem[k] -= 1
    out = []; keep = []; core = []
    for k, cl in enumerate(classes):
        x0, x1, y0, y1 = (F(str(v)) for v in cl['box'])
        k0, k1 = int(cl['k0']), int(cl['k1'])
        ws = wins.get(k, [])
        merged = True
        while merged:
            merged = False
            for a in range(len(ws)):
                for b in range(a + 1, len(ws)):
                    p, q = ws[a], ws[b]
                    if p[0] <= q[1] and q[0] <= p[1] and p[2] <= q[3] and q[2] <= p[3] and p[4] <= q[5] and q[4] <= p[5]:
                        ws[a] = [min(p[0], q[0]), max(p[1], q[1]), min(p[2], q[2]), max(p[3], q[3]), min(p[4], q[4]),
                                 max(p[5], q[5]), p[6] + q[6], p[7] or q[7]]
                        del ws[b]; merged = True; break
                if merged:
                    break
        for w in ws:
            cuts += (w[0] > x0) + (w[1] < x1) + (w[2] > y0) + (w[3] < y1) + (w[4] > k0) + (w[5] < k1)
            if w[7]:
                core.append(len(out))
            out.append(dict(name=cl.get('name', 'c') + '.w', n=w[6], box=[str(v) for v in w[:4]], k0=w[4], k1=w[5], signs=[1]))
            keep.append(w[6])
        if rem[k] > 0:
            out.append(dict(cl)); out[-1]['n'] = rem[k]; keep.append(0 if drop_rest else rem[k])
    return out, keep, cuts, core
