"""Konvergierter LP-Wert eines Runden-Zustands (F/schranke, 04.10.2026).  NUMERISCH, nur Messung.

Baut das LP des Zustands mit ALLEN seinen Spalten (Basis, Punkt-Bahnen, Regeln) und allen gespeicherten Zeilen und
separiert bis zur Konvergenz (Schrittweiten 16, 4, 1; kein Purge, keine neuen Spalten).  Der Wert ist das konvergierte M
der Spaltenmenge dieses Zustands, also das Maß für den Fortschritt einer Kette (Rundenendwerte nach früher Flach-
Erkennung sind nur untere Schranken).  Ausgabe: M, Iterationen, CPU; mit --stop16 nur bis zum Stillstand in Schrittweite 16.
usage: source env.sh; python3 tools/converge_state.py STATE.pkl [--stop16] [--maxit N]
"""
import os, sys, time, pickle, argparse
import numpy as np
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools'))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('state'); ap.add_argument('--stop16', action='store_true')
    ap.add_argument('--maxit', type=int, default=400)
    a = ap.parse_args()
    for k in ('PURGE_SLACK', 'PURGE_AGE', 'ROUND_FLAT', 'EARLY_OPEN', 'RR_STOP_FILE', 'CHECK_BELOW'):
        os.environ.pop(k, None)
    import tbnb, sysbuild
    from tied_lp import TiedCappedLP
    from capped_lp import run_capped
    c0 = time.process_time(); t0 = time.time()
    st = pickle.load(open(a.state, 'rb'))
    fam = st['meta']['fam']
    tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + fam))
    classes, order, width = st['classes'], st['order'], st['width']
    fcs = [tbnb.fclass(classes[i], width) for i in order]
    need = st['meta'].get('need') or st['hist'][-1].get('need')
    pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
    S, _, _ = sysbuild.build_system(tbnb.G['S'], pts, rules)
    lp = TiedCappedLP(S, tbnb.LF, fcs, cap=120.0, wmax=2.0)
    lp.add_rows(list(st['placements']))
    M0 = lp.solve()
    print('Spalten %d, Zeilen %d, M Start %.6f (Rundenende laut Verlauf: %s)' % (lp.K, lp.nrows, M0, st['hist'][-1].get('M')), flush=True)
    strides = (16,) if a.stop16 else (16, 4, 1)
    status, M, info = run_capped(lp, need, strides=strides, maxit=a.maxit, eps_split=None, verbose=True, every=10,
                                 cap_rows=2000, stall_it=8, purge_min=0)
    print('ERGEBNIS %s: status %s, M %.6f, Lücke %+.5f, It. %s, Zeilen %d, CPU %.0f s, Wand %.0f s' % (
        os.path.basename(a.state), status, M, M - need, info.get('it'), lp.nrows, time.process_time() - c0, time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
