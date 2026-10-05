"""Paarklasse an der Wand: gemeinsame Mindestüberdeckung zweier Quadrate derselben Klasse an derselben Wand (F/schranke,
02.10.2026).  NUMERISCH (Gitter-Abschätzung, kein Zertifikat).

usage: source env.sh; python3 tools/pair_bound.py STATE.pkl [--cls mid] [--h 0.02] [--astride 25] [--top 4000]
Idee: Bei n Quadraten einer Wandklasse auf 4 Wänden liegen nach dem Schubfachprinzip mindestens
sum_w C(m_w, 2) >= Paarzahl(n) Paare an derselben Wand (n=5: >= 1).  Zwei Quadrate an derselben Wand können nicht beide
die billigste Lage einnehmen; ihre gemeinsame Mindestüberdeckung Gamma_Paar = min f(p) + f(q) über disjunkte Lagen
(p, q) im kanonischen Wandstreifen (beide im selben Bild) ist >= 2 Gamma.  Mit den Gewichten w des Zustands (Normierung:
Gamma der Normierungsklasse = 1) verbessert jedes garantierte Paar die Schranke um Gamma_Paar - 2 Gamma.
Gitter: Zentren im Klassenstreifen mit Schritt --h, Neigungsintervalle der Kette mit Schritt --astride, Kern b je
Intervall (wie im LP).  Gamma_Paar wird über die --top billigsten Lagen gesucht (je Lage das billigste disjunkte Gegenüber).
"""
import os, sys, math, pickle, argparse, time
import numpy as np
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code'))


def corners(x, y, th):
    c, s = math.cos(th) / 2, math.sin(th) / 2
    return np.array([(x + c - s, y + s + c), (x - c - s, y - s + c), (x - c + s, y - s - c), (x + c + s, y + s - c)])


def disjoint(P, Q):
    """Trennachsen-Test für zwei konvexe Vierecke (Inneres disjunkt; Berührung erlaubt)"""
    for poly in (P, Q):
        for i in range(4):
            e = poly[(i + 1) % 4] - poly[i]
            n = np.array([-e[1], e[0]])
            a = P @ n; b = Q @ n
            if a.max() <= b.min() + 1e-12 or b.max() <= a.min() + 1e-12:
                return True
    return False


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('state'); ap.add_argument('--cls', default='mid')
    ap.add_argument('--h', type=float, default=0.02); ap.add_argument('--astride', type=int, default=25); ap.add_argument('--top', type=int, default=4000)
    a = ap.parse_args()
    t0 = time.time()
    import tbnb, sysbuild
    st = pickle.load(open(a.state, 'rb'))
    meta = st['meta']; fam = meta['fam']
    tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + fam))
    classes, order, width = st['classes'], st['order'], st['width']
    pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
    S, rob, reg = sysbuild.build_system(tbnb.G['S'], pts, rules)
    w = np.asarray(st['vertex']['w']); G = np.asarray(st['vertex']['G'])
    assert len(S.orbits) == len(w)
    ci = [i for i in range(len(classes)) if classes[i].get('name') == a.cls][0]
    j = order.index(ci)
    fc = tbnb.fclass(classes[ci], width)
    gam = 1.0 if j == 0 else float(G[j])
    x0, x1, y0, y1 = fc['box']
    print('Klasse %s n=%d (LP-Position %d, Gamma %.4f), M = %.5f, need %d, Lücke %+.5f' % (
        a.cls, classes[ci]['n'], j, gam, float(st['vertex']['M']), int(classes[order[0]]['n']), float(st['vertex']['M']) - int(classes[order[0]]['n'])))
    L = tbnb.LF
    P = []
    ivs = fc['intervals'][::a.astride]
    for iv in ivs:
        th = float(iv['theta']); b = float(iv['b']); r = float(iv['rf'])
        xs = np.arange(max(x0, r), min(L - r, x1) + 1e-9, a.h); ys = np.arange(max(y0, r), min(L - r, y1) + 1e-9, a.h)
        for x in xs:
            for y in ys:
                nz, v = S.row_sparse((float(x), float(y), th), b)
                P.append((float(np.dot(v, w[nz])), float(x), float(y), th))
    P.sort()
    f = np.array([p[0] for p in P])
    print('Gitterlagen %d (Intervalle %d), billigste f = %.5f (Gamma laut LP %.5f), Median %.4f, %.0f s' % (
        len(P), len(ivs), f[0], gam, float(np.median(f)), time.time() - t0))
    best = (math.inf, None, None)
    top = P[:a.top]
    polys = [corners(x, y, th) for _, x, y, th in top]
    for i in range(len(top)):
        if top[i][0] * 2 >= best[0]:
            break
        for k in range(i + 1, len(top)):
            if top[i][0] + top[k][0] >= best[0]:
                break
            if disjoint(polys[i], polys[k]):
                best = (top[i][0] + top[k][0], top[i], top[k]); break
    pair, p, q = best
    print('Gamma_Paar ≈ %.5f  (2 Gamma = %.5f, Gewinn %.5f)' % (pair, 2 * gam, pair - 2 * gam))
    if p:
        print('  billigstes disjunktes Paar: (%.3f, %.3f, %.1f°) f=%.4f  und  (%.3f, %.3f, %.1f°) f=%.4f' % (
            p[1], p[2], math.degrees(p[3]), p[0], q[1], q[2], math.degrees(q[3]), q[0]))
    gap = float(st['vertex']['M']) - int(classes[order[0]]['n'])
    print('Schranke mit einem garantierten Paar (gleiche Gewichte): Lücke %+.5f -> %+.5f' % (gap, gap - (pair - 2 * gam) / (1.0 if j == 0 else 1.0)))


if __name__ == '__main__':
    main()
