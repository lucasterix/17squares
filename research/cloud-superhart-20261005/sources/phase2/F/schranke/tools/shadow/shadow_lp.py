"""Entscheidungstest Schatten-Schranke (F/schranke, 03.10.2026).  NUMERISCH, nur Erkundung.

usage: source env.sh; python3 tools/shadow/shadow_lp.py --fam FAM --state NODE.pkl [--iters 30] [--nphi 60] [--nsamp 300]
Idee: Schatten(p) = Punkte außerhalb von p, die kein Einheitsquadrat im Behälter überdecken kann, ohne p zu überlappen.
In einer Packung sind sie leer.  Annahme (noch unbewiesen, hier nur getestet): Schatten verschiedener Quadrate einer
Packung sind disjunkt.  Dann gilt je Site s: Σ_i [s ∈ p_i] + [s ∈ Schatten(p_i)] ≤ 1, also dürfen die Platzierungszeilen
die Gewichte der Schatten-Sites mitzählen: a'(p)·w = a(p)·w + Σ_{s ∈ Sch(p)} w_s (nur Punkt-Bahnen).
Ablauf: (1) LP des Knotens aus seinen Zeilen neu lösen (M0, Kontrolle gegen den gespeicherten Wert).  (2) Dieselben
Zeilen mit Schatten (M1).  (3) Schnittebenen mit Stichproben-Separation (Basis-Sweep-Kandidaten + Zufallslagen je Klasse,
Schatten numerisch), getrennt für mit/ohne Schatten (gleiche Separation, fairer Vergleich).  Ausgabe: Zeilen 'SHLP ...'.
"""
import os, sys, json, time, math, pickle, argparse
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools')); sys.path.insert(0, os.path.join(SDIR, 'tools', 'shadow'))
import numpy as np


def square_poly(cx, cy, th):
    c, s = math.cos(th) / 2, math.sin(th) / 2
    return np.array([(cx + c - s, cy + s + c), (cx - c - s, cy - s + c), (cx - c + s, cy - s - c), (cx + c + s, cy + s - c)])


def ray_dir(X, L):
    """feste Strahlrichtung je Site: innere Normale der nächsten Wand (Reihenfolge unten, oben, links, rechts bei Gleichstand)"""
    d = np.stack([X[:, 1], L - X[:, 1], X[:, 0], L - X[:, 0]], axis=1)
    k = np.argmin(d, axis=1)
    D = np.array([(0.0, 1.0), (0.0, -1.0), (1.0, 0.0), (-1.0, 0.0)])
    return D[k]


def ray_entry(P, X, D):
    """Eintrittsparameter t >= 0 des Strahls X + t D in das konvexe Polygon P (inf, wenn verfehlt)"""
    import shadow_area as sa
    Pc = sa.ccw(P); A, b = sa.halfplanes(Pc)
    t0 = np.zeros(len(X)); t1 = np.full(len(X), np.inf)
    for i in range(len(A)):
        num = b[i] - X @ A[i]; den = D @ A[i]
        with np.errstate(divide='ignore', invalid='ignore'):
            t = num / den
        ent = den < -1e-15; ext = den > 1e-15; par = ~(ent | ext)
        t0 = np.where(ent, np.maximum(t0, t), t0)
        t1 = np.where(ext, np.minimum(t1, t), t1)
        t1 = np.where(par & (num < 0), -np.inf, t1)
    return np.where(t0 < t1 - 1e-12, t0, np.inf)


class ShadowRows:
    """Schatten-Sites je Platzierung (gecacht), Abbildung auf Punkt-Bahnen.
    ray=True: nur Strahl-Schatten CSh(p) = Sites s in Sch(p), deren Strahl (feste Richtung je Site, innere Normale der
    nächsten Wand) p trifft und deren ganze Strecke bis p in Sch(p) liegt (hier an nseg Zwischenpunkten geprüft).
    Für CSh ist die Disjunktheit bewiesen: liegt s in CSh(p) und CSh(p'), trifft der Strahl von s zuerst eines der
    beiden Quadrate, etwa p'; dessen Inneres liegt dann auf der Strecke von s nach p, also in Sch(p) -- Widerspruch,
    weil p' selbst ein Einheitsquadrat ist, das p nicht überlappt."""
    def __init__(self, S, L, nphi, ray=False, nseg=6):
        from scipy.spatial import cKDTree
        import shadow_area as sa
        sa.L = L
        self.ray = ray; self.nseg = nseg
        import shadow_nb
        self.nb = shadow_nb
        self.sa = sa; self.S = S; self.L = L; self.nphi = nphi
        self.tree = cKDTree(S.xy)
        self.pt_orb = {}
        for o, ob in enumerate(S.orbits):
            if ob['kind'] == 'pt' or (len(ob['images']) and len(ob['images'][0]) == 1 and not ob.get('masks') and ob.get('k', 1) == 1):
                for im in ob['images']:
                    if len(im) == 1:
                        self.pt_orb[int(im[0])] = o
        self.cache = {}
        self.secs = 0.0; self.n = 0

    def shadow_sites(self, p):
        key = (round(p[0], 9), round(p[1], 9), round(p[2], 9))
        if key in self.cache:
            return self.cache[key]
        t0 = time.time()
        cx, cy, th = p
        P = square_poly(cx, cy, th)
        L = self.L
        # Schatten nur nahe einer Wand: Kandidaten = Sites im Abstand < 1 von p und < 1 von einer Wand
        lo = P.min(axis=0); hi = P.max(axis=0)
        if min(lo[0], lo[1], L - hi[0], L - hi[1]) >= 1.0:
            self.cache[key] = (); return ()
        J = np.array(self.tree.query_ball_point((cx, cy), 0.7072 + 1.0), dtype=np.int64)
        if len(J) == 0:
            self.cache[key] = (); return ()
        X = self.S.xy[J]
        near_wall = np.minimum(np.minimum(X[:, 0], X[:, 1]), np.minimum(L - X[:, 0], L - X[:, 1])) < 1.0
        J = J[near_wall]; X = X[near_wall]
        if len(J) == 0:
            self.cache[key] = (); return ()
        if self.ray:
            m = self.nb.cshadow_mask(P, np.ascontiguousarray(X), L, self.nphi, self.nseg)
        else:
            m = self.nb.shadow_flags(P, np.ascontiguousarray(X), L, self.nphi)
        res = tuple(int(j) for j in J[m])
        self.cache[key] = res
        self.secs += time.time() - t0; self.n += 1
        return res

    def aug_row(self, p, b, base):
        nz, v = base
        sites = self.shadow_sites(p)
        if not sites:
            return nz, v
        add = {}
        for s in sites:
            o = self.pt_orb.get(s)
            if o is not None:
                add[o] = add.get(o, 0) + 1
        if not add:
            return nz, v
        d = dict(zip(nz.tolist(), v.tolist()))
        for o, c in add.items():
            d[o] = d.get(o, 0) + c
        k = np.array(sorted(d), dtype=np.int64)
        return k, np.array([float(d[i]) for i in k])


def build(a, st, shadow):
    import tbnb, sysbuild
    from tied_lp import TiedCappedLP
    pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
    S, rob, reg = sysbuild.build_system(tbnb.G['S'], pts, rules)
    classes = [st['classes'][i] for i in st['order']]
    fcs = [tbnb.fclass(c, st['width']) for c in classes]
    if shadow is not None:
        base_rs = S.row_sparse
        shr = shadow(S)
        S.row_sparse = lambda p, b, _base=base_rs, _shr=shr: _shr.aug_row(p, b, _base(p, b))
        S._shr = shr
    lp = TiedCappedLP(S, tbnb.LF, fcs, cap=float(os.environ.get('CAP', '120')), wmax=float(os.environ.get('WMAX', '2')))
    return S, lp, classes, fcs


def sample_candidates(lp, fcs, classes, nsamp, rng, S_eval):
    """Kandidaten je Klasse: Basis-Sweep (beste K je Intervall unter thr) + Zufallslagen"""
    import tbnb
    from interval_class_lp import IntervalClassLP
    W = {o: float(lp.w[o]) for o in range(lp.K) if lp.w[o] > 0}
    out = []
    for j, fc in enumerate(fcs):
        if classes[j]['n'] < 1:
            continue
        thr = 1.0 if j == 0 else float(lp.G[j])
        cand = []
        ivs = fc['intervals']
        step = max(1, len(ivs) // 40)
        for iv in ivs[::step]:
            for v, p in IntervalClassLP.sweep_iv(tbnb.G['sw'] if S_eval is None else S_eval, iv, fc['box'], W, thr + 0.5, 3):
                cand.append((p, iv['b']))
        box = fc['box']
        for _ in range(nsamp):
            iv = ivs[rng.integers(len(ivs))]; r = iv['rf']
            x0, x1, y0, y1 = max(r, box[0]), min(tbnb.LF - r, box[1]), max(r, box[2]), min(tbnb.LF - r, box[3])
            if x0 <= x1 and y0 <= y1:
                cand.append(((rng.uniform(x0, x1), rng.uniform(y0, y1), iv['theta']), iv['b']))
        out.append((j, thr, cand))
    return out


def loop(lp, S, fcs, classes, need, iters, nsamp, seed, tag):
    rng = np.random.default_rng(seed)

    class SW: pass
    sw = SW(); sw.S = S; sw.L = __import__('tbnb').LF
    hist = []
    for it in range(iters):
        M = lp.solve()
        added = 0
        for j, thr, cand in sample_candidates(lp, fcs, classes, nsamp, rng, sw):
            vals = []
            for (p, b) in cand:
                nz, v = S.row_sparse(p, b)
                val = float(np.dot(lp.w[nz], v)) if len(nz) else 0.0
                vals.append((val - thr, p, b))
            vals.sort(key=lambda t: t[0])
            new = [(j, p, b) for (d, p, b) in vals[:60] if d < -1e-6]
            if new:
                lp.add_rows(new); added += len(new)
        hist.append((it, M, added))
        print('SHLP %s it %d M %.5f gap %+.5f neu %d Zeilen %d' % (tag, it, M, M - need, added, lp.nrows), flush=True)
        if added == 0:
            break
    return lp.solve(), hist


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fam', required=True); ap.add_argument('--state', required=True)
    ap.add_argument('--iters', type=int, default=30); ap.add_argument('--nphi', type=int, default=60); ap.add_argument('--nsamp', type=int, default=300)
    ap.add_argument('--only', choices=('both', 'shadow', 'plain'), default='both')
    ap.add_argument('--ray', action='store_true', help='nur Strahl-Schatten CSh (Disjunktheit bewiesen)')
    a = ap.parse_args()
    import tbnb
    import capped_lp
    tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + a.fam))
    st = pickle.load(open(a.state, 'rb'))
    need = int(st['meta']['need'])
    print('SHLP Zustand %s: M gespeichert %.5f, need %d, Zeilen %d' % (os.path.basename(a.state), st['vertex']['M'], need, len(st['placements'])), flush=True)
    res = {}
    for tag in (('plain', 'shadow') if a.only == 'both' else (a.only,)):
        t0 = time.time(); c0 = time.process_time()
        shadow = None if tag == 'plain' else (lambda S: ShadowRows(S, tbnb.LF, a.nphi, ray=a.ray))
        S, lp, classes, fcs = build(a, st, shadow)
        lp.add_rows([tuple(r) for r in st['placements']])
        M_first = lp.solve()
        print('SHLP %s M_first %.5f gap %+.5f (Aufbau+Lösung %.0f s)' % (tag, M_first, M_first - need, time.time() - t0), flush=True)
        M, hist = loop(lp, S, fcs, classes, need, a.iters, a.nsamp, 7, tag)
        shr = getattr(S, '_shr', None)
        res[tag] = dict(M_first=M_first, M=M, gap=M - need, it=len(hist), rows=lp.nrows, cpu=round(time.process_time() - c0, 1),
                        shadow_secs=round(shr.secs, 1) if shr else 0, shadow_n=shr.n if shr else 0)
        print('SHLP ERGEBNIS %s %s' % (tag, json.dumps(res[tag])), flush=True)
    print('SHLP fertig ' + json.dumps(res), flush=True)


if __name__ == '__main__':
    main()
