"""Fraktionale Kapazität eines Knotenzustands (F/schranke, 05.10.2026).  NUMERISCH, nur lesend.
Duales LP (fraktionale Packung über den Zeilen des Zustands, Spalten = alle Bahnen des Zustands, Kappe und wmax wie in den
Runden):  max Σ_k g_k m_k  s.t.  Σ_r a_ro mu_r - nu_o - lam c_o <= c_o,  m_k = Σ_{r in k} mu_r,  Zielabzug wmax Σ nu + cap lam.
Varianten: (a) g = 1 für alle Klassen (Gesamtkapazität), (b) je Klasse k: max m_k bei m_j <= n_j (j != k) statt '=',
(c) max m_k bei m_j = n_j.  Liegt (a) genau bei 17, ist der Knoten eine Kapazitätsgrenze des LP (Fläche durch n).
usage: capacity_probe.py STATE.pkl"""
import os, sys, math, pickle, time
import numpy as np
import scipy.sparse as sp
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools'))
import tbnb, sysbuild, highspy
st = pickle.load(open(sys.argv[1], 'rb'))
tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + st['meta']['fam']))
pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
S, _, _ = sysbuild.build_system(tbnb.G['S'], pts, rules)
pl = st['placements']; order = st['order']; classes = st['classes']
R = len(pl); K = len(S.orbits)
ri, cj, vv = [], [], []
for r, (ci, p, b) in enumerate(pl):
    idx, v = S.row_sparse(p, b)
    ri.append(np.full(len(idx), r)); cj.append(np.asarray(idx)); vv.append(np.asarray(v, float))
A = sp.csr_matrix((np.concatenate(vv), (np.concatenate(ri), np.concatenate(cj))), shape=(R, K)); At = A.T.tocsr()
ci_arr = np.array([ci for ci, p, b in pl]); nf = len(st['fcs']); n_of = [st['fcs'][j]['n'] for j in range(nf)]
names = [classes[order[j]]['name'] for j in range(nf)]
cap = float(os.environ.get('CAP', '120')); wmax = float(os.environ.get('WMAX', '2'))
inf = highspy.kHighsInf


def build():
    h = highspy.Highs(); h.setOptionValue('output_flag', False); h.setOptionValue('threads', 1)
    h.addVars(R, np.zeros(R), np.full(R, inf))            # mu
    h.addVars(K, np.zeros(K), np.full(K, inf))            # nu
    h.addVars(1, np.zeros(1), np.full(1, inf))            # lam
    for o in range(K):
        s0, s1 = At.indptr[o], At.indptr[o + 1]
        ind = np.concatenate([At.indices[s0:s1].astype(np.int32), np.array([R + o, R + K], np.int32)])
        h.addRow(-inf, float(S.cost[o]), len(ind), ind, np.concatenate([At.data[s0:s1], [-1.0, -float(S.cost[o])]]))
    cls_rows = []
    for j in range(nf):
        idx = np.nonzero(ci_arr == j)[0].astype(np.int32)
        h.addRow(0.0, inf, len(idx), idx, np.ones(len(idx)))
        cls_rows.append(K + j)
    h.changeColsCost(K, np.arange(R, R + K, dtype=np.int32), np.full(K, wmax))
    h.changeColsCost(1, np.array([R + K], np.int32), np.array([cap]))
    return h, cls_rows


def solve(h, gains):
    cost = np.zeros(R)
    for j in range(nf):
        cost[ci_arr == j] = -gains[j]
    h.changeColsCost(R, np.arange(R, dtype=np.int32), cost)
    h.run()
    sol = h.getSolution(); x = np.array(sol.col_value)
    m = [float(x[:R][ci_arr == j].sum()) for j in range(nf)]
    return -h.getInfo().objective_function_value, m, h.modelStatusToString(h.getModelStatus())


t0 = time.time()
h, cls_rows = build()
print('Zustand %s: Zeilen %d, Spalten %d, Klassen %s (%.0f s)' % (os.path.basename(sys.argv[1]), R, K, list(zip(names, n_of)), time.time() - t0), flush=True)
val, m, s = solve(h, [1.0] * nf)
print('(a) max Σ m_k = %.6f  (Σ n_k = %d)  m = %s  %s  (%.0f s)' % (val, sum(n_of), [round(v, 4) for v in m], s, time.time() - t0), flush=True)
for k in range(nf):
    for mode in ('<=', '='):
        for j in range(nf):
            if j == k:
                h.changeRowBounds(cls_rows[j], 0.0, inf)
            else:
                h.changeRowBounds(cls_rows[j], 0.0 if mode == '<=' else float(n_of[j]), float(n_of[j]))
        g = [0.0] * nf; g[k] = 1.0
        val, m, s = solve(h, g)
        print('(%s) max m[%s] bei m_j %s n_j: %.6f (n = %d)  m = %s  %s' % ('b' if mode == '<=' else 'c', names[k], mode, val, n_of[k],
              [round(v, 4) for v in m], s), flush=True)
    for j in range(nf):
        h.changeRowBounds(cls_rows[j], 0.0, inf)
print('Zeit %.0f s' % (time.time() - t0))
