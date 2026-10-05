"""Kinder einer Teilung mit dem Gewicht des Elternknotens prüfen (F/schranke, 03.10.2026).  NUMERISCH (Float-Minima).

Für eine Teilung (I, DIM, CUT) eines Knotenzustands: Kinder = tbnb.split_children_tied (gewöhnliche Teilung).  Mit dem
Gewicht w des Elternzustands (gleiche Spalten) ist für jedes Kind das Blattkriterium
    Σ_c n_c Γ_c(w) > C(w)        (Γ_c = Klassenminimum über die Kinder-Klasse c, C = Kosten)
zu prüfen.  Gilt es, ist das Kind mit dem Eltern-w ausgeschlossen (gewöhnliches Regel-Blatt; exakte Prüfung mit dem
vorhandenen Pfad über einen Zustand mit den Kinder-Klassen).  Ausgabe je Kind: Überschuss Σ n Γ − C, relativ zu C.
usage: source env.sh; python3 tools/free_children.py STATE.pkl I DIM CUT [--stride 1]
"""
import os, sys, json, time, pickle, argparse
import numpy as np
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools'))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('state'); ap.add_argument('i', type=int); ap.add_argument('dim')
    ap.add_argument('cut'); ap.add_argument('--stride', type=int, default=1)
    a = ap.parse_args()
    t0 = time.time()
    import tbnb, sysbuild
    st = pickle.load(open(a.state, 'rb'))
    fam = st['meta']['fam']
    tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + fam))
    pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
    w = np.asarray(st['vertex']['w'])
    keep = [o for o in range(len(w)) if w[o] > 0]
    S, _, _ = sysbuild.build_system(tbnb.G['S'], pts, rules, keep=keep)
    wk = w[np.asarray(keep)]
    W = {o: float(wk[o]) for o in range(len(wk))}
    C = float(S.cost @ wk)

    class SW:
        pass
    sw = SW(); sw.S = S; sw.L = tbnb.LF
    cut = int(a.cut) if a.dim == 't' else a.cut
    kids = tbnb.split_children_tied(st['classes'], (a.i, a.dim, cut))
    width = st['width']
    keys = {}
    for ch in kids:
        for c in ch:
            keys.setdefault(tbnb.ckey(c), c)
    ks = list(keys)
    fcs = [tbnb.fclass(keys[k], width) for k in ks]
    gam = tbnb.class_mins_tied_grouped(fcs, W, a.stride, sw)
    G = dict(zip(ks, gam))
    print('Zustand %s: M %.5f, need %s, C(w) %.4f, Klassen %d verschieden (%.0f s)' % (os.path.basename(a.state), st['vertex']['M'],
          st['meta'].get('need'), C, len(ks), time.time() - t0), flush=True)
    for k in ks:
        print('   Γ %-28s %.6f' % (keys[k]['name'], G[k]))
    out = []
    for j, ch in enumerate(kids):
        tot = sum(c['n'] * G[tbnb.ckey(c)] for c in ch)
        sp = tot - C
        out.append(dict(k=j, surplus=sp, rel=sp / C, classes=[(c['name'], c['n']) for c in ch]))
        print('  Kind %d: Σ nΓ − C = %+.5f (relativ %+.2e) %s  %s' % (j, sp, sp / C, 'AUSGESCHLOSSEN mit Eltern-w' if sp > 1e-5 * C else '',
              [(c['name'], c['n']) for c in ch]), flush=True)
    print('RESULT ' + json.dumps(dict(state=os.path.basename(a.state), split=[a.i, a.dim, a.cut], C=C, children=out, sec=round(time.time() - t0, 1))))


if __name__ == '__main__':
    main()
