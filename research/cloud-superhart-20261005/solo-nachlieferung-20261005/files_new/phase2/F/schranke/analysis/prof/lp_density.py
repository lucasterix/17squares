"""Dichte der Platzierungszeilen eines Rundenzustands (F/schranke, 05.10.2026).  NUMERISCH, nur lesend.
usage: lp_density.py STATE.pkl"""
import os, sys, pickle
import numpy as np
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools'))
import tbnb, sysbuild
st = pickle.load(open(sys.argv[1], 'rb'))
tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + st['meta']['fam']))
pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
w = np.asarray(st['vertex']['w'])
pos = np.nonzero(w > 0)[0].tolist(); rest = [i for i in range(len(w)) if w[i] <= 0]
rest = np.random.default_rng(1).permutation(rest)[:max(0, 3000 - len(pos))].tolist()
S, _, _ = sysbuild.build_system(tbnb.G['S'], pts, rules, keep=sorted(set(pos) | set(rest)))
nn = []; kinds = {}
for ci, p, b in st['placements']:
    idx, v = S.row_sparse(p, b)
    nn.append(len(idx))
nn = np.array(nn)
K = len(S.orbits)
print('Spalten %d, Zeilen %d, nnz %d, Dichte %.3f, je Zeile: Median %d, Mittel %.0f, max %d' % (K, len(nn), nn.sum(), nn.sum() / (K * len(nn)), np.median(nn), nn.mean(), nn.max()))
cnt = np.zeros(K, int)
for ci, p, b in st['placements'][:400]:
    idx, v = S.row_sparse(p, b); cnt[idx] += 1
kind = [S.orbits[o]['kind'] if isinstance(S.orbits[o], dict) else '?' for o in range(K)]
from collections import Counter
print('Spaltenarten', Counter(kind).most_common(6))
for kd in set(kind):
    sel = [o for o in range(K) if kind[o] == kd]
    print('  %-6s Spalten %5d, mittlere Treffer je Zeile (von 400 Zeilen) %.1f' % (kd, len(sel), cnt[sel].sum() / 400))
