"""Knoten-LP mit Strahl-Schatten (F/schranke, 03.10.2026).  NUMERISCH (Separation und Schatten numerisch).

usage: source env.sh; python3 tools/shadow/shadow_node.py --fam FAM --state NODE.pkl [--classes CLS.json] [--out OUT.pkl]
       [--stride 6] [--K 6] [--maxit 80] [--nphi 72] [--check 4000]

Zeilen a'(p)·w = a(p)·w + Σ_{s ∈ CSh(p)} w_s (Punkt-Bahnen; CSh = Strahl-Schatten, siehe SCHRANKEN.md §3a, Disjunktheit
BEWIESEN).  Sites auf den Diagonalen (gleicher Abstand zu zwei Wänden) bekommen keinen Schatten (D4-Äquivarianz der
Strahlrichtung).  Start: Zeilen des Zustands (ggf. auf --classes abgebildet wie sib_batch), dann Schnittebenen:
Separation = Basis-Sweep (Zellen mit a·w < G, je Intervall die K besten; Intervalle mit Schrittweite --stride,
wechselnder Versatz) + Zufallslagen in Wandnähe; ausgewertet wird a'.  Weil a' >= a, sind alle a'-verletzten Lagen
auch a-verletzt.  Konvergenz: ein voller Versatz-Zyklus ohne neue Zeile.  Zum Schluss Stichproben-Prüfung der
Klassenminima von a' (--check Lagen je Klasse, nur Plausibilität, kein Beweis).
Ausgabe: 'SHN it ...', 'SHN ERGEBNIS {...}'.
"""
import os, sys, json, time, math, pickle, argparse
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools')); sys.path.insert(0, os.path.join(SDIR, 'tools', 'shadow'))
import numpy as np


def square_poly(cx, cy, th):
    c, s = math.cos(th) / 2, math.sin(th) / 2
    return np.array([(cx + c - s, cy + s + c), (cx - c - s, cy - s + c), (cx - c + s, cy - s - c), (cx + c + s, cy + s - c)])


class ShadowRows:
    """Schatten-Sites je Platzierung.  fields: Richtungsfelder (A = innere Wandnormale; B, C, E siehe
    shadow_nb.dir_fields).  Für Feld A zählen die Schatten-Sites zur ursprünglichen Punkt-Bahn, für jedes weitere Feld
    zu einer Kopie der Bahn (gleiche Sites, gleiche Kosten): je (Site, Feld) eine eigene Ungleichung, alle gültig."""
    def __init__(self, S, L, nphi, nseg=6, fields=('A',), field_orb=None):
        from scipy.spatial import cKDTree
        import shadow_nb
        self.nb = shadow_nb; self.S = S; self.L = L; self.nphi = nphi; self.nseg = nseg
        self.tree = cKDTree(S.xy)
        self.fields = list(fields)
        self.df = shadow_nb.dir_fields(S.xy, L)
        # Bahn je (Feld, Site)
        self.orb = {f: {} for f in self.fields}
        for o, ob in enumerate(S.orbits):
            f = ob.get('field', 'A')
            if f not in self.orb:
                continue
            if ob['kind'] == 'pt' or (len(ob['images']) and len(ob['images'][0]) == 1 and not ob.get('masks') and ob.get('k', 1) == 1):
                for im in ob['images']:
                    if len(im) == 1:
                        self.orb[f][int(im[0])] = o
        self.cache = {}; self.secs = 0.0; self.n = 0

    def shadow_sites(self, p):
        """dict Feld -> Tupel der beanspruchten Sites"""
        key = (round(p[0], 10), round(p[1], 10), round(p[2], 10))
        r = self.cache.get(key)
        if r is not None:
            return r
        t0 = time.time()
        cx, cy, th = p
        P = square_poly(cx, cy, th)
        L = self.L
        lo = P.min(axis=0); hi = P.max(axis=0)
        res = {}
        if min(lo[0], lo[1], L - hi[0], L - hi[1]) < 1.0:
            J = np.array(self.tree.query_ball_point((cx, cy), 0.7072 + 1.0), dtype=np.int64)
            if len(J):
                X = self.S.xy[J]
                keep = np.minimum(np.minimum(X[:, 0], X[:, 1]), np.minimum(L - X[:, 0], L - X[:, 1])) < 1.0
                J = J[keep]; X = np.ascontiguousarray(X[keep])
                if len(J):
                    sh = self.nb.shadow_flags(P, X, L, self.nphi)
                    J = J[sh]; X = np.ascontiguousarray(X[sh])
                    for f in self.fields:
                        if len(J) == 0:
                            break
                        D, ok = self.df[f]
                        Df = D[J]; okf = ok[J]
                        t = self.nb.ray_entry(P, X, Df)
                        hit = okf & np.isfinite(t) & (t > 1e-12)
                        idx = np.where(hit)[0]
                        if len(idx) == 0:
                            continue
                        fr = (np.arange(1, self.nseg + 1) / (self.nseg + 1))[None, :, None]
                        Y = (X[idx][:, None, :] + fr * (t[idx][:, None, None] * Df[idx][:, None, :])).reshape(-1, 2)
                        segok = self.nb.shadow_flags(P, np.ascontiguousarray(Y), L, self.nphi).reshape(len(idx), self.nseg).all(axis=1)
                        res[f] = tuple(int(j) for j in J[idx[segok]])
        if len(self.cache) > 400000:
            self.cache.clear()
        self.cache[key] = res
        self.secs += time.time() - t0; self.n += 1
        return res

    def aug(self, p, base):
        nz, v = base
        sh = self.shadow_sites(p)
        if not sh:
            return nz, v
        add = {}
        for f, sites in sh.items():
            mp = self.orb[f]
            for s in sites:
                o = mp.get(s)
                if o is not None:
                    add[o] = add.get(o, 0) + 1
        if not add:
            return nz, v
        d = dict(zip(nz.tolist(), v.tolist()))
        for o, c in add.items():
            d[o] = d.get(o, 0) + c
        k = np.array(sorted(d), dtype=np.int64)
        return k, np.array([float(d[i]) for i in k])


def save(a, st, classes, lp, M, hist, rec):
    out = dict(meta=dict(st['meta'], shadow=not a.plain, nphi=a.nphi, fields=a.fields), classes=classes, order=list(range(len(classes))),
               width=st['width'], placements=list(lp.placements), vertex=dict(M=M, w=lp.w.copy(), G=lp.G.copy(), mu=lp.mu.copy()),
               cg_orbits=st['cg_orbits'], new_points=st.get('new_points', []), rules=st.get('rules', []), nbase=st.get('nbase'), hist=hist, rec=rec)
    pickle.dump(out, open(a.out + '.tmp', 'wb')); os.replace(a.out + '.tmp', a.out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fam', required=True); ap.add_argument('--state', required=True); ap.add_argument('--classes')
    ap.add_argument('--out'); ap.add_argument('--stride', type=int, default=6); ap.add_argument('--K', type=int, default=6)
    ap.add_argument('--maxit', type=int, default=80); ap.add_argument('--nphi', type=int, default=72)
    ap.add_argument('--nwall', type=int, default=300); ap.add_argument('--check', type=int, default=4000)
    ap.add_argument('--maxadd', type=int, default=150); ap.add_argument('--plain', action='store_true', help='Kontrolle ohne Schatten')
    ap.add_argument('--fields', default='A', help='Richtungsfelder, z. B. A oder A,B,C,E')
    ap.add_argument('--flat', type=float, default=5e-4, help='Ende, wenn M über einen Zyklus um weniger steigt')
    ap.add_argument('--keep', type=float, default=1.0, help='<1: nur Stützzeilen des Zustands plus dieser Anteil der übrigen')
    a = ap.parse_args()
    t0 = time.time(); c0 = time.process_time()
    import tbnb, sysbuild
    from tied_lp import TiedCappedLP
    from interval_class_lp import IntervalClassLP
    tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + a.fam))
    st = pickle.load(open(a.state, 'rb'))
    pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
    S, rob, reg = sysbuild.build_system(tbnb.G['S'], pts, rules)
    LF = tbnb.LF
    fields = [f for f in a.fields.split(',') if f]
    if len(fields) > 1 and not a.plain:
        # Kopien der wandnahen Punkt-Bahnen je weiterem Feld (gleiche Sites und Kosten)
        from kopt import OrbitSystem
        X = S.xy
        dw = np.minimum(np.minimum(X[:, 0], X[:, 1]), np.minimum(LF - X[:, 0], LF - X[:, 1]))
        extra = []
        for f in fields[1:]:
            for ob in S.orbits:
                if ob['kind'] == 'pt' and min(dw[im[0]] for im in ob['images']) < 1.0:
                    e = dict(ob); e['field'] = f; extra.append(e)
        S = OrbitSystem(S.xy, list(S.orbits) + extra)
        print('SHN Felder %s: %d zusätzliche Bahnen' % (fields, len(extra)), flush=True)
    if a.classes:
        cls = json.load(open(a.classes))
        avoid = any(not str(c.get('name', '')).startswith('corner') for c in cls if c['n'] >= 1)
        order = sorted(range(len(cls)), key=lambda i: (1 if avoid and str(cls[i].get('name', '')).startswith('corner') else 0, -cls[i]['n']))
        classes = [cls[i] for i in order if cls[i]['n'] >= 1]
    else:
        classes = [st['classes'][i] for i in st['order']]
    fcs = [tbnb.fclass(c, st['width']) for c in classes]
    need = classes[0]['n']
    shr = None
    if not a.plain:
        shr = ShadowRows(S, LF, a.nphi, fields=fields)
        base_rs = S.row_sparse
        S.row_sparse = lambda p, b, _b=base_rs, _s=shr: _s.aug(p, _b(p, b))
    lp = TiedCappedLP(S, LF, fcs, cap=float(os.environ.get('CAP', '120')), wmax=float(os.environ.get('WMAX', '2')))
    # Startzeilen: Zustandszeilen auf die Klassen abbilden (wie sib_batch: rot_points, contains, _b_of)
    fbo = [tbnb.fbox(c) for c in classes]
    seen = set(); batch = []
    plc = st['placements']
    if a.keep < 1.0:
        mu0 = np.asarray(st['vertex']['mu']); thr0 = 1e-6 * max(1.0, float(mu0.max()) if len(mu0) else 1.0)
        rs = np.random.default_rng(len(plc))
        plc = [plc[r] for r in range(len(plc)) if (r < len(mu0) and mu0[r] > thr0) or rs.random() < a.keep]
    for (ci0, p0, b0) in plc:
        for p in tbnb.rot_points(p0):
            for j, c in enumerate(classes):
                if tbnb.contains(c, fbo[j], p):
                    bb, th = tbnb._b_of(fcs[j], p[2])
                    if bb is None:
                        continue
                    key = (j, round(float(p[0]), 12), round(float(p[1]), 12), round(float(th), 12))
                    if key not in seen:
                        seen.add(key); batch.append((j, (float(p[0]), float(p[1]), float(th)), float(bb)))
    lp.add_rows(batch)
    M = lp.solve()
    print('SHN Start: %d Klassen %s, need %d, Zeilen %d, M_first %.5f Lücke %+.5f (%.0f s)' % (
        len(classes), [(c.get('name'), c['n']) for c in classes], need, lp.nrows, M, M - need, time.time() - t0), flush=True)
    M_first = M

    class SW: pass
    sw = SW(); sw.S = S; sw.L = LF
    rng = np.random.default_rng(11)
    clean = 0; it = 0; hist = []
    while it < a.maxit:
        off = it % a.stride
        W = {o: float(lp.w[o]) for o in range(lp.K) if lp.w[o] > 0}
        added = 0; tsep = time.time()
        for j, fc in enumerate(fcs):
            thr = 1.0 if j == 0 else float(lp.G[j])
            cand = []
            for iv in fc['intervals'][off::a.stride]:
                for v, p in IntervalClassLP.sweep_iv(sw, iv, fc['box'], W, thr - 1e-7, a.K):
                    cand.append((p, iv['b']))
            # Zufallslagen in Wandnähe (Schatten verschieben die Minima dorthin)
            box = fc['box']; ivs = fc['intervals']
            for _ in range(a.nwall if shr is not None else 0):
                iv = ivs[rng.integers(len(ivs))]; r = iv['rf']
                x0, x1, y0, y1 = max(r, box[0]), min(LF - r, box[1]), max(r, box[2]), min(LF - r, box[3])
                if x0 <= x1 and y0 <= y1:
                    cand.append(((rng.uniform(x0, x1), rng.uniform(y0, y1), iv['theta']), iv['b']))
            vals = []
            for (p, b) in cand:
                nz, v = S.row_sparse(p, b)
                val = float(np.dot(lp.w[nz], v)) if len(nz) else 0.0
                if val < thr - 1e-7:
                    vals.append((val - thr, p, b))
            vals.sort(key=lambda t: t[0])
            new = [(j, p, b) for (d, p, b) in vals[:a.maxadd]]
            if new:
                lp.add_rows(new); added += len(new)
        M = lp.solve()
        hist.append(dict(it=it, M=M, added=added))
        print('SHN it %d off %d M %.5f Lücke %+.5f neu %d Zeilen %d Sep %.0f s, Schatten %d Lagen %.0f s' % (
            it, off, M, M - need, added, lp.nrows, time.time() - tsep, shr.n if shr else 0, shr.secs if shr else 0), flush=True)
        it += 1
        clean = clean + 1 if added == 0 else 0
        if clean >= a.stride:
            break
        if it % a.stride == 0:
            if a.out:
                save(a, st, classes, lp, M, hist, None)
            if len(hist) > a.stride and hist[-1]['M'] - hist[-1 - a.stride]['M'] < a.flat:
                print('SHN Zyklus-Zuwachs %.2e < %.1e: Ende' % (hist[-1]['M'] - hist[-1 - a.stride]['M'], a.flat), flush=True)
                break
    # Plausibilitätsprüfung der Klassenminima von a' (Stichproben, kein Beweis)
    W = {o: float(lp.w[o]) for o in range(lp.K) if lp.w[o] > 0}
    C = float(S.cost @ lp.w)
    mins = []
    for j, fc in enumerate(fcs):
        best = math.inf; box = fc['box']; ivs = fc['intervals']
        cand = []
        for iv in ivs[::max(1, len(ivs) // 300)]:
            for v, p in IntervalClassLP.sweep_iv(sw, iv, box, W, 1e300, 2):
                cand.append((p, iv['b']))
        for _ in range(a.check):
            iv = ivs[rng.integers(len(ivs))]; r = iv['rf']
            x0, x1, y0, y1 = max(r, box[0]), min(LF - r, box[1]), max(r, box[2]), min(LF - r, box[3])
            if x0 <= x1 and y0 <= y1:
                cand.append(((rng.uniform(x0, x1), rng.uniform(y0, y1), iv['theta']), iv['b']))
        for (p, b) in cand:
            nz, v = S.row_sparse(p, b)
            val = float(np.dot(lp.w[nz], v)) if len(nz) else 0.0
            best = min(best, val)
        mins.append(best)
    tot = sum(c['n'] * m for c, m in zip(classes, mins))
    rec = dict(state=os.path.basename(a.state), plain=bool(a.plain), classes=[(c.get('name'), c['n']) for c in classes], need=need,
               M_first=M_first, M=M, gap=M - need, it=it, rows=lp.nrows, C=C, sample_mins=[round(m, 5) for m in mins],
               sample_surplus=(tot - C) / C, cpu=round(time.process_time() - c0, 1), wall=round(time.time() - t0, 1),
               shadow_n=shr.n if shr else 0, shadow_secs=round(shr.secs, 1) if shr else 0)
    if a.out:
        save(a, st, classes, lp, M, hist, rec)
        rec['out'] = a.out
    print('SHN ERGEBNIS ' + json.dumps(rec), flush=True)


if __name__ == '__main__':
    main()
