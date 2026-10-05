"""Spaltenpool eines Teilbaums für das physische LP (F/schranke, 05.10.2026).  NUMERISCH, nur lesend gegenüber dem Baum.
Sammelt aus den Endzuständen der ausgeschlossenen (und optional geteilten) Nachfahren eines Knotens die aktiven Punkt- und
Regelbahnen (Gewicht > 0), zählt ihre Häufigkeit und schreibt einen künstlichen gebundenen Zustand: Zeilen und Klassen des
Knotens, cg_orbits = die TOP Punktbahnen, rules = die TOP Regeln, Gewichte 1e-6 (alle aktiv; nur Spaltenauswahl).
usage: merge_pool.py TREE.json NODE_ID NODE_STATE.pkl OUT.pkl [--top 600] [--with-split]"""
import sys, json, pickle, argparse
from collections import Counter
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('tree'); ap.add_argument('node'); ap.add_argument('state'); ap.add_argument('out')
ap.add_argument('--top', type=int, default=600); ap.add_argument('--with-split', action='store_true')
ap.add_argument('--pool-from', default=None, help='Nachfahren dieses Knotens als Spaltenquelle (Standard: NODE_ID)')
a = ap.parse_args()
t = json.load(open(a.tree)); n = t['nodes']
src = a.pool_from or a.node
paths = [v['final_state'] for k, v in n.items() if k.startswith(src + '.') and v.get('final_state')
         and (v['status'] == 'excluded' or (a.with_split and v['status'] == 'split'))]
NB = None
pc = Counter(); rc = Counter(); prep = {}; rrep = {}
for p in paths:
    try:
        st = pickle.load(open(p, 'rb'))
    except Exception:
        continue
    w = np.asarray(st['vertex']['w'])
    nb = st.get('nbase')
    pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
    if nb is None:
        nb = len(w) - len(pts) - len(rules)
    NB = nb if NB is None else NB
    for j, orb in enumerate(pts):
        if w[nb + j] > 1e-9:
            key = tuple(sorted((int(x), int(y)) for x, y in orb))
            pc[key] += 1; prep.setdefault(key, orb)
    for r, spec in enumerate(rules):
        if w[nb + len(pts) + r] > 1e-9:
            key = json.dumps([spec.get('kind'), sorted([int(x), int(y)] for x, y in spec['native']), spec.get('k'), spec.get('coeffs'),
                              spec.get('masks')], default=str)
            rc[key] += 1; rrep.setdefault(key, spec)
st = pickle.load(open(a.state, 'rb'))
top_p = [prep[k] for k, _ in pc.most_common(a.top)]
top_r = [rrep[k] for k, _ in rc.most_common(a.top)]
w0 = np.asarray(st['vertex']['w'])
nb0 = st.get('nbase') or (len(w0) - len(st['cg_orbits']) - len(st.get('new_points', [])) - len(st.get('rules', [])))
w = np.concatenate([w0[:nb0], np.full(len(top_p) + len(top_r), 1e-6)])
st2 = dict(st); st2['cg_orbits'] = top_p; st2['new_points'] = []; st2['rules'] = top_r
st2['vertex'] = dict(st['vertex']); st2['vertex']['w'] = w
st2['meta'] = dict(st['meta']); st2['meta']['pool'] = dict(source_states=len(paths), points=len(pc), rules=len(rc), top=a.top)
pickle.dump(st2, open(a.out, 'wb'))
print(json.dumps(dict(states=len(paths), distinct_points=len(pc), distinct_rules=len(rc), kept_points=len(top_p), kept_rules=len(top_r),
                      base_active=int((w0[:nb0] > 1e-9).sum()))))
