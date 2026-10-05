"""Vorprüfung von Teilungen auf festen Zeilen (F/schranke, 03.10.2026).  NUMERISCH; ändert nur die WAHL der Teilung.

Für Kandidaten-Teilungen (i, dim, cut) eines Knotenzustands: Kinder = tbnb.split_children_tied (gewöhnlich).  Je
Kandidat werden die Kinder um die fraktionale Anzahl f der Dualpackung (k = floor f, ceil f, dazu ±1) auf den FESTEN
Zeilen des Elternknotens gelöst (Zeilen wie node_init je Drehung jeder passenden Kinderklasse zugeordnet, Spalten = im
Eltern-LP aktive).  Mehr Zeilen erhöhen M nur; liegt ein Kind schon auf festen Zeilen bei der Elternlücke, ist die
Teilung für dieses Kind entartet (sicheres Negativsignal).  Bewertung: schlechtestes geprüftes Kind.
usage: source env.sh; python3 tools/split_probe2.py STATE.pkl [--cands auto|I:DIM:CUT,...] [--ncut 3]
"""
import os, sys, json, time, math, pickle, argparse
import numpy as np
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools'))


def child_rows(tbnb, classes, order, fcs, placements):
    fbo = [tbnb.fbox(classes[i]) for i in order]
    seen = set(); batch = []
    for (ci0, p0, b0) in placements:
        for p in tbnb.rot_points(p0):
            for j, i in enumerate(order):
                if tbnb.contains(classes[i], fbo[j], p):
                    bb, th = tbnb._b_of(fcs[j], p[2])
                    if bb is None:
                        continue
                    key = (j, round(float(p[0]), 12), round(float(p[1]), 12), round(float(th), 12))
                    if key not in seen:
                        seen.add(key); batch.append((j, (float(p[0]), float(p[1]), float(th)), float(bb)))
    return batch


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('state'); ap.add_argument('--cands', default='auto')
    ap.add_argument('--ncut', type=int, default=3); ap.add_argument('--kids', default='near', help="near | all")
    a = ap.parse_args()
    t0 = time.time()
    import tbnb, sysbuild
    from tied_lp import TiedCappedLP
    from fractions import Fraction as F
    st = pickle.load(open(a.state, 'rb'))
    fam = st['meta']['fam']
    tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + fam))
    pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
    w = np.asarray(st['vertex']['w'])
    keep = [o for o in range(len(w)) if w[o] > 0]
    S, _, _ = sysbuild.build_system(tbnb.G['S'], pts, rules, keep=keep)
    classes = st['classes']; order0 = st['order']; width = st['width']
    mu = np.asarray(st['vertex']['mu']); pl = st['placements']
    M0 = float(st['vertex']['M']); need0 = int(st['meta']['need'])
    sup = [pl[r] for r in range(len(pl)) if r < len(mu) and mu[r] > 1e-9 * max(1.0, float(mu.max()))]
    print('Zustand %s: M %.5f, need %d, Lücke %+.5f, Spalten aktiv %d, Stützzeilen %d (%.0f s)' % (
        os.path.basename(a.state), M0, need0, M0 - need0, len(keep), len(sup), time.time() - t0), flush=True)
    # fraktionale Anzahlen je Klasse für Kandidaten
    per = {}
    for r, (ci, p, b) in enumerate(pl):
        if r < len(mu) and mu[r] > 1e-9:
            per.setdefault(order0[ci], []).append((float(mu[r]), p))
    cands = []
    if a.cands == 'auto':
        for i, c in enumerate(classes):
            if c['n'] < 1:
                continue
            frac = per.get(i, [])
            for dim in ('x', 'y', 't'):
                if dim == 't':
                    lo, hi = c['k0'], c['k1']
                    if hi - lo < 4:
                        continue
                    vals = sorted((tbnb.tilt_index(p[2]), m) for m, p in frac)
                else:
                    lo, hi = tbnb.legal_range(c, dim)
                    if hi - lo < 0.02:
                        continue
                    vals = sorted(((p[0] if dim == 'x' else p[1]), m) for m, p in frac)
                tot = sum(m for v, m in vals)
                if tot <= 1e-9:
                    continue
                for q in range(1, a.ncut + 1):
                    target = q / (a.ncut + 1) * tot; acc = 0; cutv = None
                    for v, m in vals:
                        acc += m
                        if acc >= target:
                            cutv = v; break
                    if cutv is None:
                        continue
                    if dim == 't':
                        cut = int(min(max(cutv, lo + 1), hi - 1))
                    else:
                        cut = str(tbnb.rational_cut(c, dim, float(cutv), 512))
                    cands.append((i, dim, cut))
    else:
        for s in a.cands.split(','):
            i, dim, cut = s.split(':')
            cands.append((int(i), dim, int(cut) if dim == 't' else cut))
    cands = list(dict.fromkeys(cands))
    print('Kandidaten: %d' % len(cands), flush=True)
    res = []
    for (i, dim, cut) in cands:
        kids = tbnb.split_children_tied(classes, (i, dim, cut))
        c = classes[i]
        # fraktionale Anzahl im unteren Teil
        f = 0.0
        for m, p in per.get(i, []):
            v = tbnb.tilt_index(p[2]) if dim == 't' else (p[0] if dim == 'x' else p[1])
            cv = cut if dim == 't' else float(F(cut))
            if v < cv:
                f += m
        ks = sorted(set(k for k in (math.floor(f) - 1, math.floor(f), math.ceil(f), math.ceil(f) + 1) if 0 <= k <= c['n'])) \
            if a.kids == 'near' else list(range(c['n'] + 1))
        gaps = {}
        for k in ks:
            ch = kids[k]
            iscorner = [str(x.get('name', '')).startswith('corner') for x in ch]
            avoid = any(iscorner) and any((not z) and x['n'] >= 1 for z, x in zip(iscorner, ch))
            order = sorted(range(len(ch)), key=lambda q: (1 if avoid and iscorner[q] else 0, -ch[q]['n']))
            fcs = [tbnb.fclass(ch[q], width) for q in order]
            need = fcs[0]['n']
            lp = TiedCappedLP(S, tbnb.LF, fcs, cap=float(os.environ.get('CAP', '120')), wmax=float(os.environ.get('WMAX', '2')))
            rows = child_rows(tbnb, ch, order, fcs, sup)
            if not rows:
                gaps[k] = None; continue
            lp.add_rows(rows)
            Mk = lp.solve()
            gaps[k] = Mk - need if lp.status == 'Optimal' else None
        worst = max((g for g in gaps.values() if g is not None), default=None)
        res.append(((M0 - need0) - (worst if worst is not None else 0.0), i, dim, cut, f, gaps))
        print('  %-20s n=%d %s cut %-12s f=%.3f  Kinder (fest): %s  schlechtestes %+.5f  [%.0f s]' % (
            c['name'], c['n'], dim, cut, f, ' '.join('%d:%+.4f' % (k, g) if g is not None else '%d:-' % k for k, g in sorted(gaps.items())),
            worst if worst is not None else float('nan'), time.time() - t0), flush=True)
    res.sort(key=lambda z: -z[0])
    print('Rangfolge (Gewinn des schlechtesten geprüften Kindes auf festen Zeilen):')
    for z in res[:12]:
        print('   %+.5f  Klasse %d %s cut %s  f=%.3f' % (z[0], z[1], z[2], z[3], z[4]))
    print('RESULT ' + json.dumps([dict(gain=z[0], i=z[1], dim=z[2], cut=z[3], f=z[4], gaps={str(k): v for k, v in z[5].items()}) for z in res]))


if __name__ == '__main__':
    main()
