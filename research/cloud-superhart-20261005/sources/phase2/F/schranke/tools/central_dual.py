"""Zentrale Duale eines Runden-Zustands (F/schranke, 03.10.2026).  NUMERISCH.

Löst das LP des Zustands (alle Zeilen, alle Spalten) einmal mit HiGHS-IPM ohne Crossover; die Duale einer
Innere-Punkte-Lösung liegt nahe der analytischen Mitte der optimalen Dualfläche (größere Stütze als die Ecke).
Schreibt eine Kopie des Zustands mit st['central'] = dict(mu=..., M=...), für `rulecg.py --dual central`.
usage: source env.sh; python3 tools/central_dual.py STATE.pkl OUT.pkl
"""
import os, sys, time, pickle
import numpy as np
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools'))


def main():
    src, out = sys.argv[1], sys.argv[2]
    t0 = time.time(); c0 = time.process_time()
    import tbnb, sysbuild
    from tied_lp import TiedCappedLP
    st = pickle.load(open(src, 'rb'))
    fam = st['meta']['fam']
    tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + fam))
    classes, order, width = st['classes'], st['order'], st['width']
    fcs = [tbnb.fclass(classes[i], width) for i in order]
    pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
    S, _, _ = sysbuild.build_system(tbnb.G['S'], pts, rules)
    lp = TiedCappedLP(S, tbnb.LF, fcs, cap=float(os.environ.get('CAP', '120')), wmax=float(os.environ.get('WMAX', '2')))
    lp.add_rows(list(st['placements']))
    lp.h.setOptionValue('solver', 'ipm'); lp.h.setOptionValue('run_crossover', 'off')
    lp.h.setOptionValue('time_limit', 1e9)
    lp.h.run()
    sol = lp.h.getSolution()
    mu = np.abs(np.array(sol.row_dual))[1:]
    M = lp.h.getInfo().objective_function_value
    print('IPM: Status %s, M %.6f (Ecke %.6f), Stütze zentral %d / Ecke %d, %.0f s' % (
        lp.h.modelStatusToString(lp.h.getModelStatus()), M, st['vertex']['M'], int((mu > 1e-7 * mu.max()).sum()),
        int((np.asarray(st['vertex']['mu']) > 1e-9).sum()), time.time() - t0), flush=True)
    assert len(mu) == len(st['placements'])
    st2 = dict(st); st2['central'] = dict(mu=mu, M=M, lam=float(abs(sol.row_dual[0])))
    pickle.dump(st2, open(out, 'wb'))
    print('geschrieben %s, CPU %.0f s' % (out, time.process_time() - c0))


if __name__ == '__main__':
    main()
