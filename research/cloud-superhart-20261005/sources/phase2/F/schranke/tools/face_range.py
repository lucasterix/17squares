"""Breite der optimalen Dualfläche in Teilungsrichtungen (F/schranke, 03.10.2026).  NUMERISCH, nur lesend.

Das Dual des Knoten-LP ist eine fraktionale Packung mu über den Zeilen (Platzierungen) des Zustands:
  max Masse(Klasse 0)  s.t.  Σ_r a_{r,o} mu_r <= c_o (jede Spalte o),  Masse(Klasse k) = n_k (k >= 1),  mu >= 0.
Für eine Teilung (Klasse i, Richtung x|y|t, Schnitt) ist f(mu) = Masse der Klasse i im unteren Teil die fraktionale
Anzahl des unteren Kindes.  Enthält [min f, max f] über der fast-optimalen Fläche {Masse(0) >= M - eps} eine ganze Zahl
k, so hat Kind k (auf diesen Zeilen) dieselbe Lücke wie der Elternknoten: die Teilung schneidet dort nichts ab.
Ausgabe je Kandidat: [min f, max f] und Abstand zur nächsten ganzen Zahl (> 0: alle Kinder werden geschnitten).
usage: source env.sh; python3 tools/face_range.py STATE.pkl [--eps 1e-4] [--ncut 9] [--only CLASS:DIM:CUT]
"""
import os, sys, math, pickle, argparse, time
import numpy as np
import scipy.sparse as sp
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools'))


def tilt_index(th):
    t = math.tan(abs(th) / 2)
    return min(int(t * 6000), 2486)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('state'); ap.add_argument('--eps', type=float, default=1e-4)
    ap.add_argument('--ncut', type=int, default=9); ap.add_argument('--only', default=None)
    ap.add_argument('--active', action='store_true', help='nur Spalten mit w > 0 (schneller, Fläche größer)')
    a = ap.parse_args()
    t0 = time.time()
    import tbnb, sysbuild, highspy
    from fractions import Fraction as F
    st = pickle.load(open(a.state, 'rb'))
    fam = st['meta']['fam']
    tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + fam))
    pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
    w = np.asarray(st['vertex']['w']); nb = len(tbnb.G['S'].orbits)
    keep = None
    if a.active:
        keep = [o for o in range(len(w)) if w[o] > 0]
    S, _, _ = sysbuild.build_system(tbnb.G['S'], pts, rules, keep=keep)
    pl = st['placements']; order = st['order']; classes = st['classes']; M = float(st['vertex']['M'])
    R = len(pl); K = len(S.orbits)
    rows_i = []; cols_i = []; vals = []
    for r, (ci, p, b) in enumerate(pl):
        idx, v = S.row_sparse(p, b)
        rows_i.append(np.full(len(idx), r)); cols_i.append(np.asarray(idx)); vals.append(np.asarray(v, float))
    A = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows_i), np.concatenate(cols_i))), shape=(R, K))
    At = A.T.tocsr()                    # Spalten-Bedingungen: K x R
    cls = np.array([order[ci] for ci, p, b in pl]); ci_arr = np.array([ci for ci, p, b in pl])
    print('Zustand %s: M %.5f, Zeilen %d, Spalten %d, Klassen %s (%.0f s)' % (os.path.basename(a.state), M, R, K,
          [(c['name'], c['n']) for c in classes], time.time() - t0), flush=True)
    # Dual-LP aufbauen
    h = highspy.Highs(); h.setOptionValue('output_flag', os.environ.get('FR_VERBOSE', '0') == '1'); h.setOptionValue('threads', 1)
    h.setOptionValue('solver', os.environ.get('FR_SOLVER', 'choose'))
    inf = highspy.kHighsInf
    h.addVars(R, np.zeros(R), np.full(R, inf))
    # Schlupf nu_o >= 0 je Spalte (Dual der Schranke w_o <= wmax), Kosten wmax in der Zielfunktion
    wmax = float(os.environ.get('WMAX', '2'))
    h.addVars(K, np.zeros(K), np.full(K, inf))
    # Spaltenbedingungen  Σ_r a_ro mu_r - nu_o <= c_o
    for o in range(K):
        s0, s1 = At.indptr[o], At.indptr[o + 1]
        if s1 > s0:
            ind = np.concatenate([At.indices[s0:s1].astype(np.int32), np.array([R + o], np.int32)])
            h.addRow(-inf, float(S.cost[o]), s1 - s0 + 1, ind, np.concatenate([At.data[s0:s1], [-1.0]]))
    nfc = len(st['fcs'])
    n_of = [st['fcs'][j]['n'] for j in range(nfc)]
    for j in range(1, nfc):
        idx = np.nonzero(ci_arr == j)[0]
        h.addRow(float(n_of[j]), float(n_of[j]), len(idx), idx.astype(np.int32), np.ones(len(idx)))
    idx0 = np.nonzero(ci_arr == 0)[0]
    nu = np.arange(R, R + K, dtype=np.int32)
    # erst M bestimmen (Kontrolle: Dual-Wert = Zustands-M), dann fast-optimale Fläche
    # Zielfunktion des Duals: Masse(0) - wmax Σ nu  (Kappe c.w <= cap nicht bindend vorausgesetzt, lam = 0)
    h.changeColsCost(len(idx0), idx0.astype(np.int32), -np.ones(len(idx0)))
    h.changeColsCost(K, nu, np.full(K, wmax))
    h.setOptionValue('objective_sense', highspy.ObjSense.kMinimize)
    h.run()
    Md = -h.getInfo().objective_function_value
    print('Dual-LP: M = %.5f (Zustand %.5f), Status %s (%.0f s)' % (Md, M, h.modelStatusToString(h.getModelStatus()), time.time() - t0), flush=True)
    ind = np.concatenate([idx0.astype(np.int32), nu]); cof = np.concatenate([np.ones(len(idx0)), np.full(K, -wmax)])
    h.addRow(Md - a.eps, inf, len(ind), ind, cof)
    h.changeColsCost(len(idx0), idx0.astype(np.int32), np.zeros(len(idx0)))
    h.changeColsCost(K, nu, np.zeros(K))
    # Kandidaten
    cands = []
    if a.only:
        nm, dim, cut = a.only.split(':')
        i = [c['name'] for c in classes].index(nm)
        cands.append((i, dim, float(cut)))
    else:
        for i, c in enumerate(classes):
            for dim in ('x', 'y', 't'):
                if dim == 't':
                    lo, hi = c['k0'], c['k1']
                else:
                    x0, x1, y0, y1 = (float(F(v)) for v in c['box'])
                    lo, hi = (x0, x1) if dim == 'x' else (y0, y1)
                    rf = tbnb.G['full'][c['k0']]['rf']; lo = max(lo, rf); hi = min(hi, tbnb.LF - rf)
                if hi - lo <= 1e-9:
                    continue
                for q in range(1, a.ncut + 1):
                    cands.append((i, dim, lo + (hi - lo) * q / (a.ncut + 1)))
    vals_x = np.array([p[0] for ci, p, b in pl]); vals_y = np.array([p[1] for ci, p, b in pl])
    vals_t = np.array([tilt_index(p[2]) for ci, p, b in pl])
    mu0 = np.asarray(st['vertex']['mu'])
    out = []
    for i, dim, cut in cands:
        v = vals_x if dim == 'x' else vals_y if dim == 'y' else vals_t
        sel = np.nonzero((cls == i) & (v < cut))[0]
        if len(sel) == 0:
            continue
        rng = []
        for sgn in (1.0, -1.0):
            h.changeColsCost(len(sel), sel.astype(np.int32), np.full(len(sel), sgn))
            h.run()
            val = h.getInfo().objective_function_value * sgn
            rng.append(val)
            h.changeColsCost(len(sel), sel.astype(np.int32), np.zeros(len(sel)))
        fmin, fmax = rng
        vert = float(mu0[sel[sel < len(mu0)]].sum())
        k0 = math.floor(fmin + 1e-9); k1 = math.ceil(fmax - 1e-9)
        contains_int = any(fmin - 1e-6 <= k <= fmax + 1e-6 for k in range(k0, k1 + 1))
        dist = 0.0 if contains_int else min(fmin - math.floor(fmin), math.ceil(fmax) - fmax)
        out.append((dist, fmax - fmin, classes[i]['name'], classes[i]['n'], dim, cut, fmin, fmax, vert))
        print('  %-18s n=%d %s cut %8.3f  f in [%.3f, %.3f]  Ecke %.3f  %s' % (classes[i]['name'], classes[i]['n'], dim, cut, fmin, fmax, vert,
              'alle Kinder geschnitten (Abstand %.3f)' % dist if dist > 0 else 'enthält ganze Zahl'), flush=True)
    out.sort(key=lambda z: (-z[0], z[1]))
    print('beste Kandidaten (alle Kinder geschnitten):')
    for z in out[:10]:
        if z[0] > 0:
            print('   Abstand %.3f Breite %.3f  %s n=%d %s cut %.3f  [%.3f, %.3f]' % z[:8])
    print('Zeit %.0f s' % (time.time() - t0))


if __name__ == '__main__':
    main()
