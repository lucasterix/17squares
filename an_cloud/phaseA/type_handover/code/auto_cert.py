"""auto_cert.py -- end-to-end handover for a bnb2 residual node: find a certificate from the atlas and verify it.

For a node (bnb2 classes at side T) and every tier-1 atlas variant: for each D4 image h of the scaled variant, try to
match its 17 squares into the class slots (centre in box, angle in the chain section with admissible sign; FLOAT search
only, like basin_match.py).  For each certified-type embedding e = (type, g_e, roles) of that variant (le4 proposals),
the certificate is  g = g_e o h^{-1}  (on the node) and labels q -> class slot holding square roles[q].  Every candidate
is then decided by the EXACT primary test (handover.check_node) and replayed by the arb checker.
Usage (self-test): python auto_cert.py [ntrials]  -> random D4 images of residual nodes around typed basins."""
import sys, os, json, math, random, time
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from types_def import make_types
from handover import check_node, T_SIDE, NFULL, THI
from nodes import load_polished, load_embeddings, load_float_variants, norm45, ref_angles
import handover_arb as HA

D4 = [(s, fx, fy) for s in (0, 1) for fx in (0, 1) for fy in (0, 1)]


def act(g, p, L):
    """g=(swap,fx,fy) on a point/square (x, y, theta_rad) in [0,L]^2"""
    x, y, t = p
    s, fx, fy = g
    if s:
        x, y = y, x
    if fx:
        x = L - x
    if fy:
        y = L - y
    if (s + fx + fy) % 2:
        t = -t
    return (x, y, t)


def compose(g1, g2):
    """g1 o g2 as a (swap,fx,fy) triple (identified on generic points)"""
    pts = [(0.1, 0.23, 0.3), (0.71, 0.4, -0.2)]
    for g in D4:
        if all(max(abs(a - b) for a, b in zip(act(g, p, 1.0), act(g1, act(g2, p, 1.0), 1.0))) < 1e-12 for p in pts):
            return g
    raise ValueError


def inverse(g):
    for h in D4:
        if compose(g, h) == (0, 0, 0):
            return h
    raise ValueError


def in_class(c, sq, tol=1e-9):
    x, y, t = sq
    b = [float(F(v)) for v in c['box']]
    if not (b[0] - tol <= x <= b[1] + tol and b[2] - tol <= y <= b[3] + tol):
        return False
    d = norm45(t)
    sg = 1 if d > 1e-6 else (-1 if d < -1e-6 else 0)       # tilt ~0: both signs admissible (search tolerance)
    if sg and sg not in c['signs']:
        return False
    tt = math.tan(math.radians(abs(d)) / 2)
    a0 = c['k0'] / 6000; b1 = min(c['k1'] / 6000, float(THI))
    return a0 - tol <= tt <= b1 + tol


def match(classes, squares, tol=1e-9):
    slots = [ci for ci, c in enumerate(classes) for _ in range(c['n'])]
    if len(slots) < len(squares):
        return None
    adj = [[j for j, ci in enumerate(slots) if in_class(classes[ci], s, tol)] for s in squares]
    mt = [-1] * len(slots)

    def aug(i, seen):
        for j in adj[i]:
            if j in seen:
                continue
            seen.add(j)
            if mt[j] < 0 or aug(mt[j], seen):
                mt[j] = i
                return True
        return False
    for i in range(len(squares)):
        if not aug(i, set()):
            return None
    return {mt[j]: slots[j] for j in range(len(slots)) if mt[j] >= 0}     # square index -> class index


class Atlas:
    def __init__(self):
        U = 4.675530093604551
        self.TY = make_types(load_cells=True)
        pol = load_polished(); flt = load_float_variants()
        self.var = []
        for r in load_embeddings():
            if float(r['level']) - U > 0.01 + 1e-9:
                continue
            idx = r['idx']
            if idx in pol:
                X = [tuple(float(F(v)) for v in row) for row in pol[idx]['X']]; L = float(F(pol[idx]['L']))
            else:
                X = [tuple(row) for row in flt[idx]['P']]; L = flt[idx]['L']
            embs = [e for e in r['emb'] if e.get('ok_r0')]
            self.var.append(dict(idx=idx, level=r['level'], X=X, L=L, embs=embs))

    def certificates(self, classes):
        Tf = float(T_SIDE)
        for v in self.var:
            s = Tf / v['L']
            Xs = [(x * s, y * s, t) for x, y, t in v['X']]
            for h in D4:
                img = [act(h, p, Tf) for p in Xs]
                m = match(classes, img)
                if m is None:
                    continue
                for e in v['embs']:
                    typ = self.TY[e['type']]
                    for dname in _dom_names(e['domain'], typ):
                        ge = tuple(e['g'])
                        g = compose(ge, inverse(h))
                        roles = {int(k): vv for k, vv in e['roles'].items()}
                        labels = {q: m[roles[q]] for q in typ['squares']}
                        ref = ref_angles(typ, v['X'], ge, roles)
                        yield dict(level=v['level'], idx=v['idx'], h=h, cert=dict(type=e['type'], domain=dname, g=list(g), labels=labels, ref=ref))


MAPPING = [('S4.2 Thm5.1', ['S4.2 Thm5.1']), ('S4.2 Cor5.2', ['S4.2 Cor5.2']), ('h-word w=0.15', ['h-word w=0.15 [10,50.5]']),
           ('h-word w=0.1, phi4(Burns) in [10,50.5]', ['h-word w=0.1 [10,50.5]']), ('h-word w=0.1, phi4(Burns) in [57,80]', ['h-word w=0.1 [57,80]']),
           ('g4b Thm A:', ['g4b Thm A']), ('g4b Thm A-ext', ['g4b Thm A-ext']), ('g4b Thm A-far', ['g4b Thm A-far/bis']),
           ('g4b Thm B:', ['g4b Thm B']), ('g4b Thm B-bis', ['g4b Thm B-bis']), ('g4b Thm B-far', ['g4b Thm B-far/bis']), ('S1.6', ['S1.6 W* (cells)'])]


def _dom_names(le4name, typ):
    for k, v in MAPPING:
        if le4name.startswith(k):
            return [d for d in v if d in typ['domains']]
    return []


def handover(atlas, classes, first_only=True):
    """try all candidate certificates; returns list of (candidate, primary_ok, arb_ok)"""
    out = []
    seen = set()
    for cand in atlas.certificates(classes):
        key = json.dumps([cand['cert']['type'], cand['cert']['domain'], cand['cert']['g'], sorted(cand['cert']['labels'].items())])
        if key in seen:
            continue
        seen.add(key)
        r = check_node(atlas.TY, cand['cert'], classes)
        a = None
        if r['ok']:
            a, _ = HA.check(atlas.TY, cand['cert'], classes)
        out.append((cand, r['ok'], a))
        if r['ok'] and a and first_only:
            break
    return out


if __name__ == '__main__':
    t0 = time.process_time()
    HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    random.seed(4711)
    atlas = Atlas()
    ntr = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    from residual_sim import rand_box, rand_class
    Tf = float(T_SIDE)
    tests = [(6, 'Burns'), (66, 'M2'), (95, '4.683028'), (76, 'Cantrell'), (84, '4.681980'), (63, 'L3'), (89, 'X000/C425'),
             (0, 'E1'), (92, 'B012'), (88, 'X000/local_w0_284')]
    rows = []
    for idx, nm in tests:
        v = next((v for v in atlas.var if v['idx'] == idx), None)
        if v is None:
            continue
        for trial in range(ntr):
            for rp, rd in ((F(1, 50), F(1, 50)), (F(1, 50), F(1, 20)), (F(1, 50), F(1))):
                h = random.choice(D4)                       # the B&B's own normalisation of the node
                s = Tf / v['L']
                img = [act(h, (x * s, y * s, t), Tf) for x, y, t in v['X']]
                cls = []
                for i, (x, y, t) in enumerate(img):
                    bx = rand_box(F(x), rp); by = rand_box(F(y), rp)
                    k0, k1, sg = rand_class(norm45(t), rd)
                    cls.append(dict(name='q%d' % i, n=1, box=[str(bx[0]), str(bx[1]), str(by[0]), str(by[1])], k0=k0, k1=k1, signs=sg))
                res = handover(atlas, cls)
                ok = [(c['cert']['type'], c['cert']['domain'], c['level']) for c, p, a in res if p and a]
                rows.append(dict(basin=nm, idx=idx, h=list(h), res_pos=str(rp), res_deg=str(rd), n_candidates=len(res),
                                 n_primary_ok=sum(1 for _, p, _ in res if p), n_both_ok=sum(1 for _, p, a in res if p and a),
                                 accepted_by=ok[:1]))
                print(nm, 'h', h, 'res', rp, float(rd), 'candidates', len(res), 'accepted', ok[:1], flush=True)
    json.dump(dict(rows=rows, cpu_s=time.process_time() - t0), open(HERE + '/runs/auto_cert.json', 'w'), indent=1)
    print('cpu %.1f s' % (time.process_time() - t0))
