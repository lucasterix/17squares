"""Tied g10 leaf producer (d1-tied-g10): 'excluded_g10' for TIED tbnb nodes.

Claim of a tied node (tbnb.py): some packing of 17 closed unit squares in [0,L]^2, L <= T, scaled to side T, has
n_k distinct squares in class k (sum n_k = 17); a square is in class k iff SOME D4 image of it lies in the piece
P_k = (closed centre box, tan(theta/2) in [k0/6000, min(k1/6000, THI)]).
Leaf argument (target: no packing with L <= U_hi in the node; U_hi = upper end of U's isolating interval):
  (0) drop: the squares of the classes in `drop` are ignored (sub-packing lemma: the kept squares of a packing
      are a packing); the claim restricted to the kept classes follows from the node claim.
  (1) images: every kept square of class k lies in some image g(P_k); identical images are merged, and two images
      with t-intervals [0,b], [-b,0] whose box hull is at most MERGE_TOL wider than the larger box (in x and in y)
      are replaced by (hull, [-b,b]) -- a superset; the merged list COVERS the 8 images (checked exactly).
  (2) WLOG (global D4 and relabelling): anchor slot (first slot of its class) has image 0; image indices are
      non-decreasing along the slots of each class.
  (3) layer 1: pairwise nogoods (n2 two-square oracle, Farkas proofs, checked exactly by n2 check_proof.py).
  (4) every assignment satisfying (2) and containing no nogood is listed as a SURVIVOR; its untied node (one class
      per kept square: the image box, k0/k1 of the tied class, sign set of the image) is closed by one g10 chain
      certificate (target U_hi, L_min = 466001/100000 Kleddamag EXTERN), checked by check_chain.py and
      g10_contain_exact.py (exact containment of the node box, scaled back to side L in [L_min, T], in the chain box).
Output: certificate JSON (deterministic) + content-addressed chain files."""
import os, sys, json, time, math, hashlib, resource
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'vendor', 'b1')); sys.path.insert(0, os.path.join(ROOT, 'vendor', 'n2'))
sys.path.insert(0, os.path.join(ROOT, 'vendor', 'c3', 'g10engine'))
from common import T, THI, NFULL, L_KLED, U_HI
FMT = 'excluded_g10_tied/1'
SQRT2 = math.sqrt(2.0)
MERGE_TOL = F(1, 200)
STRATEGIES = ('sym0', None)      # g10 reference: box centres with axis-near angles at 0 (symmetric window), then plain


def dumps(obj):
    return json.dumps(obj, indent=1, sort_keys=True) + '\n'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon_tied(classes):
    return [dict(name=str(c.get('name', 'c')), n=int(c['n']), box=[str(F(str(v))) for v in c['box']],
                 k0=int(c['k0']), k1=int(c['k1'])) for c in classes]


def binding_sha256(classes):
    return sha(json.dumps(canon_tied(classes), sort_keys=True, separators=(',', ':')).encode())


def piece_iv(c):
    return (F(int(c['k0']), 6000), min(F(int(c['k1']), 6000), THI))


def images(c):
    """merged image list [(box, (lo, hi), sign_set)] in first-g order (g as in check_geo2)."""
    x0, x1, y0, y1 = (F(str(v)) for v in c['box'])
    a, b = piece_iv(c)
    raw = []
    for g in range(8):
        r, f = g % 4, g // 4
        pts = []
        for (x, y) in ((x0, y0), (x1, y1)):
            for _ in range(r):
                x, y = T - y, x
            if f:
                x, y = y, x
            pts.append((x, y))
        box = (min(pts[0][0], pts[1][0]), max(pts[0][0], pts[1][0]), min(pts[0][1], pts[1][1]), max(pts[0][1], pts[1][1]))
        iv = (a, b) if f == 0 else (-b, -a)
        if (box, iv) not in raw:
            raw.append((box, iv))
    out = []; used = set()
    for q, (box, iv) in enumerate(raw):
        if q in used:
            continue
        merged = None
        if a == 0:
            for q2 in range(q + 1, len(raw)):
                if q2 in used or raw[q2][1] != (-iv[1], -iv[0]):
                    continue
                b2 = raw[q2][0]
                hull = (min(box[0], b2[0]), max(box[1], b2[1]), min(box[2], b2[2]), max(box[3], b2[3]))
                # merge the two orientations of an axis-near square only if the hull is (almost) no larger
                # than the images themselves (identical boxes, or corner boxes that are mirror images)
                if (hull[1] - hull[0] <= max(box[1] - box[0], b2[1] - b2[0]) + MERGE_TOL and
                        hull[3] - hull[2] <= max(box[3] - box[2], b2[3] - b2[2]) + MERGE_TOL):
                    merged = (q2, hull); break
        if merged is not None:
            used.add(merged[0])
            out.append((merged[1], (-b, b), (-1, 1)))
        else:
            out.append((box, iv, (1,) if iv[0] >= 0 else (-1,)))
        used.add(q)
    return out


def tight_f(box, iv):
    import cegar
    r = cegar.r_min_f(float(iv[0]), float(iv[1])); L = float(T)
    return (max(float(box[0]), r), min(float(box[1]), L - r), max(float(box[2]), r), min(float(box[3]), L - r))


def maxdist(b1, b2):
    dx = max(abs(b2[1] - b1[0]), abs(b1[1] - b2[0])); dy = max(abs(b2[3] - b1[2]), abs(b1[3] - b2[2]))
    return math.hypot(dx, dy)


def untied_node(classes, kept, slots, asg, imgs, g10_skip=()):
    """one untied class (bnb2 format) per kept slot (slots of classes in g10_skip are left out of the chain)"""
    out = []
    for s, a in zip(slots, asg):
        if s in g10_skip:
            continue
        c = classes[s]
        box, iv, sg = imgs[s][a]
        out.append(dict(name='%s#%d' % (c.get('name', 'c'), a), n=1, box=[str(v) for v in box],
                        k0=int(c['k0']), k1=int(c['k1']), signs=sorted(sg)))
    return out


class Leaf:
    def __init__(self, classes, drop=(), node_limit=1500, max_surv=64, time_limit=600.0, partial=True, max_local=7, keep=None):
        self.classes = classes; self.drop = sorted(set(drop))
        # keep[k] = number of squares of class k that enter the argument (sub-packing lemma for the rest)
        self.keep = [0 if k in self.drop else int(classes[k]['n']) for k in range(len(classes))]
        if keep is not None:
            self.keep = [int(v) for v in keep]
        assert all(0 <= self.keep[k] <= int(classes[k]['n']) for k in range(len(classes)))
        self.kept = [k for k in range(len(classes)) if self.keep[k] >= 1]
        self.imgs = {k: images(classes[k]) for k in self.kept}
        self.slots = [k for k in self.kept for _ in range(self.keep[k])]
        self.n = len(self.slots)
        self.tb = {k: [tight_f(b, iv) for (b, iv, sg) in self.imgs[k]] for k in self.kept}
        from cegar import Oracle
        self.po = Oracle(T, node_limit=node_limit)
        self.max_surv = max_surv; self.time_limit = time_limit
        self.nogoods = []; self.pair = set()
        self.st = dict(pair_tests=0, conflicts=0, unk=0, dfs_nodes=0, survivors=0)
        self.big_index = {}; self.big_keys = set(); self.partial = partial; self.max_local = max_local

    def layer1(self):
        K = self.kept
        for ii, k in enumerate(K):
            for l in K[ii:]:
                if k == l and self.keep[k] < 2:
                    continue
                for a in range(len(self.imgs[k])):
                    for b in range(len(self.imgs[l])):
                        if k == l and b < a:
                            continue
                        if maxdist(self.tb[k][a], self.tb[l][b]) >= SQRT2:
                            continue
                        self.st['pair_tests'] += 1
                        pa, pb = self.imgs[k][a], self.imgs[l][b]
                        try:
                            res = self.po.solve([pa[0], pb[0]], [pa[1], pb[1]])
                        except RuntimeError:
                            res = ('UNK', None)
                        if res[0] == 'INF':
                            self.st['conflicts'] += 1
                            assert [k, a] <= [l, b]       # proof square 0 = first sorted member
                            self.nogoods.append(dict(members=[[k, a], [l, b]], tree=dict(leaf=res[1], S=[0, 1])))
                            self.pair.add(((k, a), (l, b))); self.pair.add(((l, b), (k, a)))
                        elif res[0] == 'UNK':
                            self.st['unk'] += 1

    def hits_big(self, counts, k, a):
        for need in self.big_index.get((k, a), ()):
            if all(counts.get(m, 0) >= v for m, v in need.items()):
                return True
        return False

    def add_big(self, members, tree):
        members = [list(m) for m in members]
        assert members == sorted(members)
        key = json.dumps(members)
        if key in self.big_keys:
            return
        self.big_keys.add(key)
        self.nogoods.append(dict(members=members, tree=tree))
        need = {}
        for k, a in members:
            need[(k, a)] = need.get((k, a), 0) + 1
        for ka in need:
            self.big_index.setdefault(ka, []).append(need)
        self.st['big'] = self.st.get('big', 0) + 1

    def partial_check(self, asg, s):
        import geo_oracle2 as go2
        from cegar import proof_size
        k = self.slots[s]; a = asg[s]; tbs = self.tb[k][a]
        nb = [(go2.mindist(tbs, self.tb[self.slots[u]][asg[u]]), u) for u in asg if u != s]
        nb = [u for dd, u in sorted(nb) if dd < SQRT2][:self.max_local - 1]
        comp = [s] + nb
        if len(comp) < 3:
            return False
        members = [(self.slots[u], asg[u]) for u in comp]
        self.st['partial_calls'] = self.st.get('partial_calls', 0) + 1
        try:
            res = self.po.solve([self.imgs[m[0]][m[1]][0] for m in members], [self.imgs[m[0]][m[1]][1] for m in members])
        except RuntimeError:
            res = ('UNK', None)
        if res[0] != 'INF':
            return False
        S, pf2 = go2.compress_proof(res[1], len(members))
        # nogood over the support, members sorted canonically, proof squares remapped to that order
        mem = [list(members[q]) for q in S]
        order = sorted(range(len(mem)), key=lambda q: mem[q])
        mp = {q: r for r, q in enumerate(order)}          # support position -> sorted position
        tree = go2.Search.remap_tree(dict(leaf=pf2, S=list(range(len(S)))), mp)
        self.add_big([mem[q] for q in order], tree)
        self.st['partial_inf'] = self.st.get('partial_inf', 0) + 1
        return True

    def enumerate(self):
        n = self.n; slots = self.slots
        sa = max(range(n), key=lambda s: (len(self.imgs[slots[s]]), -self.keep[slots[s]], -slots[s]))
        sa = slots.index(slots[sa])
        self.anchor = sa
        surv = []; asg = {}; counts = {}
        t_end = time.time() + self.time_limit

        def dfs(dom):
            if time.time() > t_end:
                raise TimeoutError
            self.st['dfs_nodes'] += 1
            free = [s for s in range(n) if s not in asg]
            if not free:
                surv.append(tuple(asg[s] for s in range(n)))
                if len(surv) > self.max_surv:
                    raise OverflowError
                return
            s = min(free, key=lambda q: (len(dom[q]), q)); k = slots[s]
            for a in dom[s]:
                if any(slots[t] == k and ((t < s and b > a) or (t > s and b < a)) for t, b in asg.items()):
                    continue
                if (((k, a), (k, a)) in self.pair) and counts.get((k, a), 0) >= 1:
                    continue
                asg[s] = a; counts[(k, a)] = counts.get((k, a), 0) + 1
                dead = self.hits_big(counts, k, a)
                if not dead and self.partial and len(asg) >= 3:
                    dead = self.partial_check(asg, s)
                nd = {}
                if dead:
                    counts[(k, a)] -= 1
                    if not counts[(k, a)]:
                        del counts[(k, a)]
                    del asg[s]
                    continue
                for t in free:
                    if t == s:
                        continue
                    nd[t] = [b for b in dom[t] if ((k, a), (slots[t], b)) not in self.pair]
                    if not nd[t]:
                        dead = True; break
                if not dead:
                    dfs(nd)
                counts[(k, a)] -= 1
                if not counts[(k, a)]:
                    del counts[(k, a)]
                del asg[s]
        dom0 = {s: ([0] if s == sa else list(range(len(self.imgs[slots[s]])))) for s in range(n)}
        dfs(dom0)
        self.st['survivors'] = len(surv)
        return surv

    def g10(self, asg, outdir, tag, rounds=10, max_nodes=150, lmin=L_KLED):
        un = untied_node(self.classes, self.kept, self.slots, asg, {k: self.imgs[k] for k in self.kept})
        return g10_node(un, outdir, tag, rounds, max_nodes, lmin), un


def node_box_ref(classes, lmin, ref):
    """g10_leaf_producer.node_box with the reference configuration `ref` [(x, y, theta_rad)] (e.g. a near-packing
    inside the node) instead of the box centres; the enclosure is computed exactly as there (rx, ry rounded up to
    1e-9, angle window by arb outward 1e-8 rad) and re-checked by g10_contain_exact.py."""
    import g10_leaf_producer as gp
    from flint import arb
    if ref is None or ref == 'sym0':
        # box centres; axis-near classes (k0 = 0) get the reference angle 0 and (below) a window symmetric about 0
        ref = []
        for c in classes:
            x0, x1, y0, y1 = (F(str(v)) for v in c['box'])
            lo, hi = gp.float_window(c)
            ref.append((float(x0 * lmin / T + x1) / 2, float(y0 * lmin / T + y1) / 2, 0.0 if int(c['k0']) == 0 else (lo + hi) / 2))
    cfg = gp.assemble.Config('node', [tuple(float(v) for v in p) for p in ref], float(T))
    rx, ry, elo, ehi = [], [], [], []
    for j, c in enumerate(classes):
        x0, x1, y0, y1 = (F(str(v)) for v in c['box'])
        lx, ly = x0 * lmin / T, y0 * lmin / T
        X, Y = cfg.X[j], cfg.Y[j]
        r1 = max(X - lx, x1 - X); r2 = max(Y - ly, y1 - Y)
        rx.append(F(math.ceil(r1 * 10 ** 9), 10 ** 9)); ry.append(F(math.ceil(r2 * 10 ** 9), 10 ** 9))
        phi0 = 2 * (arb(cfg.t[j].numerator) / arb(cfg.t[j].denominator)).atan()
        halfpi = arb.pi() / 2
        emin = emax = None
        for sg, a, b in gp.sign_pieces(c):
            ta = 2 * (arb(a.numerator) / arb(a.denominator)).atan(); tb = 2 * (arb(b.numerator) / arb(b.denominator)).atan()
            lo_, hi_ = (ta, tb) if sg > 0 else (-tb, -ta)
            m = round((float(lo_.mid()) + float(hi_.mid())) / 2 / gp.HALFPI - float(phi0.mid()) / gp.HALFPI)
            e_lo = lo_ - m * halfpi - phi0; e_hi = hi_ - m * halfpi - phi0
            lq = F(math.floor(float(e_lo.lower()) * gp.Q) - 1, gp.Q); uq = F(math.ceil(float(e_hi.upper()) * gp.Q) + 1, gp.Q)
            emin = lq if emin is None else min(emin, lq); emax = uq if emax is None else max(emax, uq)
        if int(c['k0']) == 0:
            wq = max(-emin, emax); emin, emax = -wq, wq
        elo.append(emin); ehi.append(emax)
    return cfg, rx, ry, elo, ehi


def g10_node(un, outdir, tag, rounds=10, max_nodes=150, lmin=L_KLED, ref=None):
    import g10_leaf_producer as gp
    kept = list(range(len(un)))
    bad = [i for i in kept if not gp.admissible(un[i])]
    if bad:
        return dict(ok=False, error='inadmissible %s' % bad)
    fn = os.path.join(outdir, 'chain_%s.json' % tag)
    if ref is None:
        return gp.chain(un, kept, lmin, rounds, max_nodes, fn)
    cfg, rx, ry, elo, ehi = node_box_ref(un, lmin, None if ref == 'sym0' else ref)
    if any(b - a > F(3, 2) - F(1, 10 ** 6) for a, b in zip(elo, ehi)):
        # e3 fix: check_chain.py rejects B0 angle ranges > 3/2 rad; the symmetric sym0 window of a k0 = 0 class with
        # a wide chain (e.g. a free slider, [0, 45 deg] -> [-45, 45]) would exceed it -> not admissible here
        return dict(ok=False, error='sym0 angle range > 3/2 rad')
    c0 = resource.getrusage(resource.RUSAGE_SELF).ru_utime
    w = [max(abs(a), abs(b)) for a, b in zip(elo, ehi)]
    res = gp.tighten.chain_certify(cfg, rx, w, U_HI, rounds=rounds, max_nodes=max_nodes, log=False, elo=elo, ehi=ehi, rx=rx, ry=ry)
    out = dict(ok=bool(res['ok']), rounds=res['rounds'], n=len(un), cpu=round(resource.getrusage(resource.RUSAGE_SELF).ru_utime - c0, 2),
               last_bound=(res['hist'] or [{}])[-1].get('bound') if res.get('hist') else None, ref=True)
    if res['ok']:
        json.dump(res['cert'], open(fn, 'w')); out['chain_file'] = fn
    return out


def split_node(un, j, dim, cut):
    a = [dict(c, box=list(c['box'])) for c in un]; b = [dict(c, box=list(c['box'])) for c in un]
    q = 0 if dim == 'x' else 2
    a[j]['box'][q + 1] = str(cut); b[j]['box'][q] = str(cut)
    return a, b


def piece_tree(un, outdir, tag, depth, rounds, max_nodes, store, log=None):
    """g10 chain on the node, else bisect the widest box (x or y) and recurse; returns tree or None"""
    for ref in STRATEGIES:
        try:
            r = g10_node(un, outdir, tag, rounds, max_nodes, ref=ref)
        except RuntimeError as e:          # e.g. HiGHS model status inside the g10 engine: treat as 'not closed'
            r = dict(ok=False, error=repr(e)[:120])
        if r.get('ok'):
            return store(r)
    if depth <= 0:
        if log:
            log(json.dumps(dict(piece_fail=tag, bound=r.get('last_bound'))))
        return None
    best = None
    for j, c in enumerate(un):
        x0, x1, y0, y1 = (F(v) for v in c['box'])
        for dim, lo, hi in (('x', x0, x1), ('y', y0, y1)):
            if best is None or hi - lo > best[0]:
                best = (hi - lo, j, dim, lo, hi)
    w, j, dim, lo, hi = best
    cut = (lo + hi) / 2
    a, b = split_node(un, j, dim, cut)
    ta = piece_tree(a, outdir, tag + 'a', depth - 1, rounds, max_nodes, store, log)
    if ta is None:
        return None
    tb = piece_tree(b, outdir, tag + 'b', depth - 1, rounds, max_nodes, store, log)
    if tb is None:
        return None
    return dict(split=[j, dim, str(cut)], kids=[ta, tb])


def produce(nid, classes, outdir, drop=(), max_surv=64, rounds=10, max_nodes=150, log=print, keep=None, split_depth=4,
            g10_skip=()):
    """returns (ok, record, certificate text or None)"""
    c0 = resource.getrusage(resource.RUSAGE_SELF).ru_utime; t0 = time.time()
    lf = Leaf(classes, drop, max_surv=max_surv, keep=keep)
    lf.layer1()
    rec = dict(node_id=nid, keep=lf.keep, nkept=lf.n)
    try:
        surv = lf.enumerate()
    except OverflowError:
        rec.update(ok=False, reason='too many survivors > %d' % max_surv, st=lf.st,
                   cpu=resource.getrusage(resource.RUSAGE_SELF).ru_utime - c0)
        return False, rec, None
    except TimeoutError:
        rec.update(ok=False, reason='enumeration timeout', st=lf.st)
        return False, rec, None
    os.makedirs(os.path.join(outdir, 'chains'), exist_ok=True)
    tmpd = os.path.join(outdir, 'tmp'); os.makedirs(tmpd, exist_ok=True)
    sv = []; cache = {}
    ok = True
    def store(r):
        raw = open(r['chain_file'], 'rb').read(); h = sha(raw)
        dest = os.path.join(outdir, 'chains', '%s.json' % h[:32])
        if not os.path.exists(dest):
            open(dest, 'wb').write(raw)
        os.remove(r['chain_file'])
        return dict(chain='chains/%s.json' % h[:32], chain_sha256=h)
    npieces = 0; cache = {}
    g10_skip = sorted(set(int(k) for k in g10_skip))
    assert all(k in lf.kept for k in g10_skip)
    for j, asg in enumerate(surv):
        un = untied_node(classes, lf.kept, lf.slots, asg, lf.imgs, g10_skip)
        ck = json.dumps(un, sort_keys=True)
        if ck in cache:
            tree = cache[ck]
        else:
            tree = piece_tree(un, tmpd, '%s_%d' % (hashlib.sha1(nid.encode()).hexdigest()[:10], j), split_depth, rounds,
                              max_nodes, store, log)
            cache[ck] = tree
        if tree is None:
            ok = False
            log(json.dumps(dict(survivor=j, asg=list(asg), fail='g10 (with pieces up to depth %d)' % split_depth)))
            rec.update(fail_survivor=j, fail_asg=list(asg))
            break
        if 'split' in tree:
            npieces += 1
        sv.append(dict(asg=list(asg), untied=un, tree=tree))
    rec['split_survivors'] = npieces; rec['distinct_g10_nodes'] = len(cache)
    cpu = resource.getrusage(resource.RUSAGE_SELF).ru_utime - c0
    rec.update(ok=ok, st=lf.st, nsurv=len(surv), cpu=round(cpu, 2), wall=round(time.time() - t0, 2))
    if not ok:
        return False, rec, None
    cert = {'d1_leaf': FMT, 'node_id': nid, 'binding_sha256': binding_sha256(classes), 'classes': canon_tied(classes),
            'keep': lf.keep, 'g10_skip': g10_skip, 'L_min': str(L_KLED), 'target': str(U_HI), 'anchor_slot': lf.anchor,
            'images': {str(k): [[[str(v) for v in b], [str(iv[0]), str(iv[1])], list(sg)] for (b, iv, sg) in lf.imgs[k]]
                       for k in lf.kept},
            'nogoods': [dict(members=g['members'], tree=g['tree']) for g in lf.nogoods],
            'survivors': [dict(asg=s['asg'], untied=s['untied'], tree=s['tree']) for s in sv]}
    txt = dumps(cert)
    return True, rec, txt
