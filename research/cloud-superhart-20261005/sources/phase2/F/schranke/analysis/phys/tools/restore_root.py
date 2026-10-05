"""Rekonstruktion eines konvergierten Wurzel-LP-Zustands aus Produktionsdateien (F/schranke, 01.10.2026).

usage: source env.sh; python3 tools/restore_root.py FAM ID          (FAM z.B. f10_c0, ID z.B. r.8)

Vorgehen (Plan, Revision Punkt 2):
- Orbitsystem = Basis + Punkt-Orbits aus lib/<ID>.cg.json (tbnb_cg.lib_system, exakt geprüft), Gewichte lib/<ID>.npy.
- Zeilen = rows/<ID>.pkl (alle Stützzeilen der Produktion + 25 % Zufall).  Jede Zeile wird JEDER Klasse (in jeder der
  4 Drehungen) zugeordnet, die sie enthält: gültige Zeilen, können M nur erhöhen, fangen die Randzuordnung ab.
- Ein Simplex-Solve (Vertex-Duale) und ein IPM-Solve ohne Crossover (zentrale Duale) auf denselben Zeilen; kein
  Separationslauf.  Akzeptanz |M - M_prod| <= 1e-4.
- Obere Schranke UB aus den vollen Klassenminima zum Simplex-w (ein Sweep über alle Intervalle).
Schreibt state/<FAM>_<ID>_s0.pkl und gibt eine JSON-Zeile mit den Kennzahlen aus.  Nur Float (NUMERISCH).
"""
import os, sys, json, time, pickle, resource
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code'))
import numpy as np
import highspy


def rss_gb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1e9 if sys.platform == "darwin" else 1e6)   # macOS: Bytes


def load_root(fam, nid):
    rundir = os.path.join(SDIR, 'data', 'tbnb_' + fam)
    node = res = None
    for line in open(os.path.join(rundir, 'events_roots.jsonl')):
        d = json.loads(line)
        if d['kind'] == 'node' and d['node']['id'] == nid:
            node = d['node']
        if d['kind'] == 'result' and d['res']['id'] == nid:
            res = d['res']
    assert node is not None and res is not None, (fam, nid)
    return rundir, node, res


def build_lp(S_sys, classes, order, width, warm):
    """TiedCappedLP mit allen Klassen-/Drehungs-Treffern der Warmzeilen (dedupliziert)."""
    import tbnb
    from tied_lp import TiedCappedLP
    fcs = [tbnb.fclass(classes[i], width) for i in order]
    lp = TiedCappedLP(S_sys, tbnb.LF, fcs, cap=float(os.environ.get('CAP', '120')), wmax=float(os.environ.get('WMAX', '2')))
    fbo = [tbnb.fbox(classes[i]) for i in order]
    seen = set(); batch = []
    for (p0, b) in warm:
        for p in tbnb.rot_points(p0):
            for j, i in enumerate(order):
                if tbnb.contains(classes[i], fbo[j], p):
                    bb, th = tbnb._b_of(fcs[j], p[2])
                    if bb is None:
                        continue
                    key = (j, round(float(p[0]), 12), round(float(p[1]), 12), round(float(th), 12))
                    if key in seen:
                        continue
                    seen.add(key); batch.append((j, (float(p[0]), float(p[1]), float(th)), float(bb)))
    lp.add_rows(batch)
    return lp, fcs


def central_dual(lp):
    """IPM ohne Crossover auf denselben Zeilen; danach Simplex-Optionen zurück."""
    lp.h.setOptionValue('solver', 'ipm'); lp.h.setOptionValue('run_crossover', 'off')
    lp._dirty = True; lp._last_ok = False
    M = lp.solve()
    out = dict(M=M, mu=lp.mu.copy(), w=lp.w.copy(), G=lp.G.copy(), status=lp.status)
    lp.h.setOptionValue('solver', 'choose'); lp.h.setOptionValue('run_crossover', 'on')
    return out


def upper_bound(lp, fcs, sw):
    """UB = (c.w - sum_{k>=1} n_k Gamma_k) / Gamma_0 mit den vollen Klassenminima Gamma_k zum aktuellen w (Float)."""
    import tbnb
    W = {o: float(lp.w[o]) for o in range(lp.K) if lp.w[o] > 0}
    gam = [tbnb.class_min_tied(fc, W, 1, sw) for fc in fcs]
    cw = float(lp.S.cost @ lp.w)
    ub = (cw - sum(fc['n'] * g for fc, g in zip(fcs[1:], gam[1:]))) / gam[0] if gam[0] > 0 else float('inf')
    return ub, gam, cw


def main():
    fam, nid = sys.argv[1], sys.argv[2]
    t0 = time.time(); c0 = time.process_time()
    import tbnb, tbnb_cg
    rundir, node, res = load_root(fam, nid)
    tbnb.init_worker(rundir)
    classes = node['classes']
    order = sorted(range(len(classes)), key=lambda i: -classes[i]['n'])
    width = res['width']
    npy = os.path.join(rundir, 'lib', nid + '.npy'); w_prod = np.load(npy)
    ext = tbnb_cg.lib_system(tbnb.G, npy, w_prod)
    assert ext is not None, 'cg-Datei ungültig'
    S_ext, sw, _ = ext
    doc = json.load(open(npy[:-4] + '.cg.json'))
    warm = pickle.load(open(os.path.join(rundir, 'rows', nid + '.pkl'), 'rb'))
    lp, fcs = build_lp(S_ext, classes, order, width, warm)
    t_build = time.time() - t0
    M = lp.solve()
    sol = lp.h.getSolution()
    lam = float(abs(sol.row_dual[0]))
    n_wmax = int((lp.w >= lp.wmax * (1 - 1e-3)).sum())
    binding = bool(lp.binding())
    st_vertex = dict(M=M, mu=lp.mu.copy(), w=lp.w.copy(), G=lp.G.copy(), status=lp.status, lam=lam)
    t_simplex = time.time() - t0 - t_build
    ub, gam, cw = upper_bound(lp, fcs, sw)
    cen = central_dual(lp) if os.environ.get('RESTORE_CENTRAL', '1') == '1' else dict(M=None, mu=None, w=None, G=None, status='skipped')
    t_all = time.time() - t0
    mass = {}
    for (ci, p, b), m in zip(lp.placements, st_vertex['mu']):
        mass[ci] = mass.get(ci, 0.0) + float(m)
    out = dict(fam=fam, id=nid, M_prod=res['M'], M=M, dM=M - res['M'], need=fcs[0]['n'], gap=M - fcs[0]['n'],
               M_ipm=cen['M'], ipm_status=cen['status'], UB=ub, Gamma=[round(g, 6) for g in gam], cw=cw,
               lam=lam, n_wmax=n_wmax, binding=binding, rows=lp.nrows, warm=len(warm),
               support_vertex=int((st_vertex['mu'] > 1e-9).sum()), support_central=(int((cen['mu'] > 1e-9).sum()) if cen['mu'] is not None else None),
               class_mass={str(k): round(v, 6) for k, v in sorted(mass.items())},
               n_extra=len(doc['orbits']), t_build=round(t_build, 1), t_simplex=round(t_simplex, 1),
               wall=round(t_all, 1), cpu=round(time.process_time() - c0, 1), rss_gb=round(rss_gb(), 2))
    state = dict(meta=out, classes=classes, order=order, width=width, fcs=[dict(n=fc['n'], box=fc['box']) for fc in fcs],
                 placements=list(lp.placements), vertex=st_vertex, central=cen, cg_orbits=doc['orbits'],
                 nbase=doc['nbase'], cost=np.asarray(lp.S.cost))
    pickle.dump(state, open(os.path.join(SDIR, 'state', '%s_%s_s0.pkl' % (fam, nid)), 'wb'))
    print('RESULT ' + json.dumps(out), flush=True)


if __name__ == '__main__':
    main()
