"""Teilungswahl an exakt entarteten Knoten über die Breite der optimalen Dualfläche (F/schranke, 05.10.2026, Übernahme).
NUMERISCH; nur die WAHL einer gewöhnlichen gebundenen Teilung (i, 'x'|'y'|'t', Schnitt), deren Kinder tbnb_certify.replay
exakt prüft.  Gültigkeit unberührt.

Das Dual des Knoten-LP ist eine fraktionale Packung mu über den Zeilen (Platzierungen) des Zustands.  Für eine Teilung von
Klasse i ist f(mu) = Masse der Klasse i im unteren Teil.  Kind k behält auf diesen Zeilen und Spalten den Elternwert genau
dann, wenn eine fast optimale Duale f = k erlaubt (F/degen §9, Satz).  An einem entarteten Knoten (M = need) ist jedes
Kind, das den Elternwert NICHT behält, schon mit den vererbten Spalten unter need: es schließt meist beim Start-LP.
Gewählt wird die Teilung mit den wenigsten 'überlebenden' Kindern (ganze Zahlen k in [min f, max f]); Spalten wie bei der
Vererbung (Gewicht > 0, `tools/face_range.py --active`).  Kandidaten: je Klasse Neigung (Bandgrenzen TILT_CUTS und Mitte),
y und x an FACE_NCUT inneren Punkten, x nicht an der Spiegelachse eines symmetrischen Wandstücks.
Befund 05.10. an f9_c4 r.0.5.3.0 (alle Normierungen entartet): mehrere Teilungen mit genau 1 überlebenden Kind; die
Baumteilung (int.ring Neigung) ließ 5 von 6 Kindern offen.
"""
import os, sys, math, time
import numpy as np
import scipy.sparse as sp


def _tilt_index(th):
    t = math.tan(abs(th) / 2)
    return min(int(t * 6000), 2486)


def face_split(st, tbnb, sysbuild, eps=1e-4, ncut=None, log=None, tlimit=None, need=None):
    """Rückgabe (best, table): best = (i, dim, cut) mit cut als Bruch-String bzw. int (t) oder None.
    need gegeben und Dual-M > need (knapp über der Grenze, 05.10. 17:45): Wertmodus.  Je Kandidat und Kind k der Kindwert
    M_k = max Masse(0) bei 'Masse der Klasse i unten = k' (Elternzeilen, aktive Spalten); überlebend sind die Kinder mit
    M_k >= need - CHECK_BELOW.  Kandidaten an der Normierungsklasse entfallen dort."""
    import highspy
    from fractions import Fraction as F
    t0 = time.time()
    ncut = ncut or int(os.environ.get('FACE_NCUT', '4'))
    tlimit = tlimit or float(os.environ.get('FACE_TLIM', '900'))
    pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
    w = np.asarray(st['vertex']['w'])
    keep = [o for o in range(len(w)) if w[o] > 0]
    S, _, _ = sysbuild.build_system(tbnb.G['S'], pts, rules, keep=keep)
    pl = st['placements']; order = st['order']; classes = st['classes']; M = float(st['vertex']['M'])
    R = len(pl); K = len(S.orbits)
    ri, cj, vv = [], [], []
    for r, (ci, p, b) in enumerate(pl):
        idx, v = S.row_sparse(p, b)
        ri.append(np.full(len(idx), r)); cj.append(np.asarray(idx)); vv.append(np.asarray(v, float))
    A = sp.csr_matrix((np.concatenate(vv), (np.concatenate(ri), np.concatenate(cj))), shape=(R, K)); At = A.T.tocsr()
    cls = np.array([order[ci] for ci, p, b in pl]); ci_arr = np.array([ci for ci, p, b in pl])
    h = highspy.Highs(); h.setOptionValue('output_flag', False); h.setOptionValue('threads', 1)
    inf = highspy.kHighsInf; wmax = float(os.environ.get('WMAX', '2'))
    h.addVars(R, np.zeros(R), np.full(R, inf)); h.addVars(K, np.zeros(K), np.full(K, inf))
    for o in range(K):
        s0, s1 = At.indptr[o], At.indptr[o + 1]
        if s1 > s0:
            ind = np.concatenate([At.indices[s0:s1].astype(np.int32), np.array([R + o], np.int32)])
            h.addRow(-inf, float(S.cost[o]), s1 - s0 + 1, ind, np.concatenate([At.data[s0:s1], [-1.0]]))
    nfc = len(st['fcs']); n_of = [st['fcs'][j]['n'] for j in range(nfc)]
    for j in range(1, nfc):
        idx = np.nonzero(ci_arr == j)[0]
        h.addRow(float(n_of[j]), float(n_of[j]), len(idx), idx.astype(np.int32), np.ones(len(idx)))
    idx0 = np.nonzero(ci_arr == 0)[0]; nu = np.arange(R, R + K, dtype=np.int32)
    h.changeColsCost(len(idx0), idx0.astype(np.int32), -np.ones(len(idx0))); h.changeColsCost(K, nu, np.full(K, wmax))
    h.run()
    Md = -h.getInfo().objective_function_value
    value_mode = need is not None and Md > need + float(os.environ.get('FACE_DEGTOL', '1e-6'))
    thr = need - float(os.environ.get('CHECK_BELOW', '0.0005')) if value_mode else None
    if not value_mode:
        ind = np.concatenate([idx0.astype(np.int32), nu]); cof = np.concatenate([np.ones(len(idx0)), np.full(K, -wmax)])
        h.addRow(Md - eps, inf, len(ind), ind, cof)
        h.changeColsCost(len(idx0), idx0.astype(np.int32), np.zeros(len(idx0))); h.changeColsCost(K, nu, np.zeros(K))
    if log:
        log('face_split: Zeilen %d, aktive Spalten %d, Dual-M %.6f (Zustand %.6f), %s, %.0f s' % (R, K, Md, M,
            'Wertmodus (Schwelle %.4f)' % thr if value_mode else 'Flächenmodus', time.time() - t0))
    if not value_mode and abs(Md - M) > float(os.environ.get('FACE_MTOL', '1e-4')):
        # Dual ohne Kappenzeile passt nicht zum Zustand (Kappe bindend?): keine Aussage, alte Regel
        if log:
            log('face_split: Dual-M weicht ab, keine Wahl')
        return None, []
    T = float(tbnb.T)
    cuts_t = [_tilt_index(math.radians(float(d))) for d in os.environ.get('TILT_CUTS', '11.8,20,28,36,41').split(',')]
    cands = []
    for i, c in enumerate(classes):
        if c['n'] < 1 or (value_mode and i == order[0]):
            continue
        ks = sorted(set([k for k in cuts_t if c['k0'] + 2 < k < c['k1'] - 2] + ([(c['k0'] + c['k1']) // 2] if c['k1'] - c['k0'] >= 6 else [])))
        for k in ks:
            cands.append((i, 't', int(k)))
        x0, x1, y0, y1 = (float(F(v)) for v in c['box'])
        for dim in ('x', 'y'):
            lo, hi = tbnb.legal_range(c, dim)
            if hi - lo <= 0.02:
                continue
            sym = abs((x0 + x1 if dim == 'x' else y0 + y1) - T) < 1e-3
            for q in range(1, ncut + 1):
                v = lo + (hi - lo) * q / (ncut + 1)
                if sym and abs(v - T / 2) < 0.05:
                    continue
                cut = tbnb.rational_cut(c, dim, v, 1024)
                cands.append((i, dim, str(cut)))
    vx = np.array([p[0] for ci, p, b in pl]); vy = np.array([p[1] for ci, p, b in pl]); vt = np.array([_tilt_index(p[2]) for ci, p, b in pl])
    table = []
    for i, dim, cut in cands:
        if time.time() - t0 > tlimit:
            break
        v = vx if dim == 'x' else vy if dim == 'y' else vt
        cv = float(F(cut)) if dim != 't' else cut
        sel = np.nonzero((cls == i) & (v < cv))[0]
        n = classes[i]['n']
        if value_mode:
            vals = []
            if len(sel) == 0:
                vals = [Md] + [-inf] * n
            else:
                h.addRow(0.0, 0.0, len(sel), sel.astype(np.int32), np.ones(len(sel))); rid = h.getNumRow() - 1
                for k in range(n + 1):
                    h.changeRowBounds(rid, float(k), float(k)); h.run()
                    ok_ = h.getModelStatus() == highspy.HighsModelStatus.kOptimal
                    vals.append(-h.getInfo().objective_function_value if ok_ else -inf)
                h.deleteRows(1, np.array([rid], np.int32))
            surv = [k for k in range(n + 1) if vals[k] >= thr]
            table.append(dict(i=i, name=classes[i]['name'], n=n, dim=dim, cut=cut, vals=[round(v, 4) if v > -inf else None for v in vals], surv=surv))
            continue
        if len(sel) == 0:
            fmin = fmax = 0.0
        else:
            rng = []
            for sgn in (1.0, -1.0):
                h.changeColsCost(len(sel), sel.astype(np.int32), np.full(len(sel), sgn))
                h.run()
                rng.append(h.getInfo().objective_function_value * sgn)
                h.changeColsCost(len(sel), sel.astype(np.int32), np.zeros(len(sel)))
            fmin, fmax = rng
        surv = [k for k in range(n + 1) if fmin - 1e-6 <= k <= fmax + 1e-6]
        table.append(dict(i=i, name=classes[i]['name'], n=n, dim=dim, cut=cut, fmin=round(fmin, 4), fmax=round(fmax, 4), surv=surv))
    if not table:
        return None, table
    # 05.10. 18:10: Leer-Schälungen meiden.  Liegt die untere Masse über der ganzen Fläche fast fest (max f - min f < FACE_WMIN),
    # schneidet die Teilung nur Bereiche ohne Duale ab: das überlebende Kind behält die ganze Fläche, kein Fortschritt (lange
    # Ketten wie im alten Ast bis Tiefe 47).  Gewählt wird daher: alle Kinder geschnitten (0 Überlebende), sonst unter den
    # Teilungen DURCH die Stütze (Breite >= FACE_WMIN) die mit den wenigsten Überlebenden, dann größte Breite, dann t vor y vor x.
    pri = {'t': 0, 'y': 1, 'x': 2}
    wmin = float(os.environ.get('FACE_WMIN', '0.05'))
    for r in table:
        r['width'] = round((r['fmax'] - r['fmin']) if 'fmax' in r else 1.0, 4)
    zero = [r for r in table if not r['surv']]
    cand2 = zero or [r for r in table if r['width'] >= wmin]
    if not cand2:
        if log:
            log('face_split: %d Kandidaten in %.0f s; keine Teilung durch die Stütze, alte Regel' % (len(table), time.time() - t0))
        return None, table
    best = min(cand2, key=lambda r: (len(r['surv']), -r['width'], pri[r['dim']]))
    if log:
        log('face_split: %d Kandidaten in %.0f s; beste %s %s %s: überlebend %s von %d' % (len(table), time.time() - t0, best['name'], best['dim'],
            best['cut'], best['surv'], best['n'] + 1))
    if len(best['surv']) >= best['n'] + 1:
        return None, table
    return (best['i'], best['dim'], best['cut']), table
