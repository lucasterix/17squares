"""LP-Größe gegen Lösezeit (F/schranke, 03.10.2026).  NUMERISCH, nur Messung.

Baut das LP eines Runden-Zustands (Spalten mit w > 0 plus alle Spalten mit rc < 0.3 unter der gespeicherten Dualen,
wie der Pool einer Runde) zweimal:
  A: alle Zeilen des Zustands (wie am Rundenende),
  B: nur Stützzeilen (mu > 0) und fast bindende Zeilen (Schlupf < SLACK am gespeicherten w).
Je Variante: kaltes Lösen (Simplex wie in der Produktion), dann 3 warme Wiederlösungen nach Wegnahme und Wiederzugabe von
je NADD zufälligen Stützzeilen (simuliert das Hinzufügen verletzter Zeilen).  Ausgabe: Zeilen, Zeiten, M.
usage: source env.sh; python3 tools/lp_speed.py STATE.pkl [SLACK=0.05] [NADD=150]
"""
import os, sys, time, pickle
import numpy as np
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools'))


def main():
    src = sys.argv[1]
    slack = float(sys.argv[2]) if len(sys.argv) > 2 else 0.05
    nadd = int(sys.argv[3]) if len(sys.argv) > 3 else 150
    import tbnb, sysbuild, pool_lp
    from tied_lp import TiedCappedLP
    st = pickle.load(open(src, 'rb'))
    fam = st['meta']['fam']
    tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + fam))
    classes, order, width = st['classes'], st['order'], st['width']
    fcs = [tbnb.fclass(classes[i], width) for i in order]
    pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
    S_all, _, _ = sysbuild.build_system(tbnb.G['S'], pts, rules)
    w = np.asarray(st['vertex']['w']); mu = np.asarray(st['vertex']['mu']); G = np.asarray(st['vertex']['G'])
    P = list(st['placements'])
    # Zeilenwerte am gespeicherten w (Schlupf je Zeile)
    t0 = time.time()
    slk = np.empty(len(P))
    for i, (ci, p, b) in enumerate(P):
        nz, v = S_all.row_sparse(p, b)
        slk[i] = float(np.dot(v, w[nz])) - (1.0 if ci == 0 else G[ci])
    print('Schlupf berechnet (%.0f s): <1e-6 %d, <0.01 %d, <0.05 %d, <0.2 %d, alle %d; mu>0 %d' % (
        time.time() - t0, (slk < 1e-6).sum(), (slk < 0.01).sum(), (slk < 0.05).sum(), (slk < 0.2).sum(), len(P), (mu > 1e-9).sum()), flush=True)
    # Pool: w > 0 und alle Spalten mit rc < 0.3 (wie nach einer Auffrischung)
    keep = sorted(set(np.nonzero(w > 0)[0].tolist()))
    S = pool_lp.reduced_system(S_all, keep)
    print('Spalten im LP: %d (w>0) von %d' % (len(keep), len(w)), flush=True)
    rng = np.random.default_rng(1)
    sup = np.nonzero(mu > 1e-9)[0]
    variants = [('A alle Zeilen', np.arange(len(P)))] if os.environ.get('SKIP_A') != '1' else []
    variants.append(('B Stütze + Schlupf < %g' % slack, np.nonzero((mu > 1e-9) | (slk < slack))[0]))
    for name, rows in variants:
        held = rng.choice(sup, size=min(nadd * 3, len(sup)), replace=False)
        hs = set(held.tolist())
        base = [P[i] for i in rows if i not in hs]
        lp = TiedCappedLP(S, tbnb.LF, fcs, cap=120.0, wmax=2.0)
        lp.add_rows(base)
        c0 = time.process_time(); M = lp.solve(); tc = time.process_time() - c0
        print('%s: %d Zeilen, kalt %.1f s CPU, M %.6f' % (name, len(base), tc, M), flush=True)
        for k in range(3):
            add = [P[i] for i in held[k * nadd:(k + 1) * nadd]]
            lp.add_rows(add)
            c0 = time.process_time(); M = lp.solve(); tw = time.process_time() - c0
            it = lp.h.getInfo().simplex_iteration_count
            print('   warm +%d Zeilen: %.1f s CPU, M %.6f, Simplex-It. gesamt %d' % (len(add), tw, M, it), flush=True)
        del lp


if __name__ == '__main__':
    main()
