"""FLOAT: for each DEGEN near miss (runs/near_miss_summary.json) re-find embeddings of its best type with cells >= -1e-3,
evaluate the polished 60-digit data (arb, radius 0) and report, per link with |margin| < 1e-6, which condition is
degenerate: transverse (|m.D| = rho: the pair also touches across the link = corner/vertex-vertex contact) or candidate
(n.D = -rho).  Output runs/degen_axes.json."""
import sys, json, math
from fractions import Fraction as Fr
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact/code')
from lib import *
import member_arb as P
from flint import arb
T = make_types(); A = load_atlas()
S = json.load(open(ME + '/runs/near_miss_summary.json'))['records']
pol = {}
for line in open(ME + '/data/polished_0_235.jsonl'):
    d = json.loads(line); pol[d['key']] = d
key_of = {v['ids'][0]: (i, v) for i, v in enumerate(A)}
out = []
for s in S:
    if s['category'] != 'DEGEN':
        continue
    idx, v = key_of[s['id0']]
    t = T[s['type']]
    dom = [d for d in t['domains'] if d['name'].startswith(s['domain'][:30])][0]
    X = [tuple(Fr(q) for q in row) for row in pol[v['key']]['X']]; L = Fr(pol[v['key']]['L'])
    best = None
    for g in D4:
        Pg = d4_float(v['P'], v['L'], g)
        for roles in embed_search(t, Pg, win=1.0, celltol=1e-3):
            sl, ph = slacks_f(t, Pg, roles, dom)
            if sl['T1'] <= 0 or sl['T2'] <= 0 or sl['T3'] <= 0:
                continue
            m = sl['T4']
            if best is None or m > best[0]:
                best = (m, g, roles, ph)
    if best is None:
        out.append(dict(level=s['level'], found=False)); continue
    m, g, roles, phf = best
    Xg = P.exact_g(X, L, g)
    kq = {q: int(round((phf[q] - math.degrees(float(Xg[roles[q]][2]))) / 90.0)) for q in t['squares']}
    # per link, per axis margins (arb at radius 0)
    PI = arb.pi()
    ph = {q: P.A(Xg[roles[q]][2]) + kq[q] * PI / 2 for q in t['squares']}
    Z = {q: (P.A(Xg[roles[q]][0]), P.A(Xg[roles[q]][1])) for q in t['squares']}
    deg = []
    for nm, (A_, B, N, TT) in t['links'].items():
        Dx, Dy = Z[B][0] - Z[A_][0], Z[B][1] - Z[A_][1]
        dd = ph[A_] - ph[B]
        rho = (1 + abs(dd.cos()) + abs(dd.sin())) / 2
        for (q, k) in TT:
            a = ph[q] + k * PI / 2
            val = rho - abs(a.cos() * Dx + a.sin() * Dy)
            if abs(float(val.mid())) < 1e-6:
                deg.append((nm, 'T', q, k, float(val.mid())))
        for (q, k, sg) in N:
            a = ph[q] + k * PI / 2
            val = sg * (a.cos() * Dx + a.sin() * Dy) + rho
            if abs(float(val.mid())) < 1e-6:
                deg.append((nm, 'N', q, k, float(val.mid())))
    out.append(dict(level=s['level'], id0=s['id0'], type=s['type'], g=list(g), degenerate=deg, min_margin_float=m))
    print(s['level'], s['type'], 'degenerate:', [(d[0], d[1], '%.1e' % d[4]) for d in deg], flush=True)
json.dump(out, open(ME + '/runs/degen_axes.json', 'w'), indent=1)
