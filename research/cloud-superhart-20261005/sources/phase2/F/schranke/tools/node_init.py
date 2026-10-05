"""Knoten eines Regel-CG-Baums mit Vererbung initialisieren (I0) (F/schranke, 01.10.2026).  NUMERISCH.

usage: source env.sh; python3 tools/node_init.py --fam FAM --id NID --classes NODE.json --from STATE [--all] [--tbudget S]
                                                 [--rss_gb G]
Wie child_init.py, aber mit ausdrücklich übergebenen Knotenklassen (JSON-Liste der Klassen-Dicts, wie in events.jsonl)
statt einer Teilung des Elternzustands.  STATE ist der letzte Zustand eines Vorfahren (Elternknoten; bei einer
Quadrant-Reduktion 'q' ohne eigenes LP der nächste Vorfahr mit LP).  Daraus kommen:
  - die vererbten Punkt- und Regel-Bahnen (Standard nur aktive, Gewicht > 1e-9, wie INHERIT_ACTIVE; --all alle),
  - die Warmzeilen: alle Platzierungen des Vorfahren, je Drehung jeder passenden Knotenklasse zugeordnet (gültige
    Zeilen; Zeilen sind Ungleichungen des Packungsmodells und gelten für jede Klasse, die die Lage enthält).
Dazu 120 Zufallszeilen je Klasse (wie tbnb).  run_capped bis zur Konvergenz (eps_split=None).
Ergebnis: Zeile 'RESULT {...}' und Zustand state/<FAM>_<NID>_I0.pkl (Format wie child_init/rulecg).
"""
import os, sys, json, time, pickle, argparse, resource
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools'))
import numpy as np
from rulecg import watchdog


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fam', required=True); ap.add_argument('--id', required=True)
    ap.add_argument('--classes', required=True); ap.add_argument('--from', dest='src', required=True)
    ap.add_argument('--all', action='store_true'); ap.add_argument('--tbudget', type=float, default=7200)
    ap.add_argument('--rss_gb', type=float, default=4.5)
    ap.add_argument('--warm', choices=('all', 'support'), default='all',
                    help="Warmzeilen: alle Platzierungen des Vorfahren (Standard) oder nur seine Stützzeilen (Dual > 1e-6·max) "
                         "plus --keep zufällige übrige (seit 02.10. 14:55; Anlass f9_c2 r.3.5: 26 868 Warmzeilen, jedes LP am "
                         "1 200-s-Limit, 4 Iterationen in 2:55 h)")
    ap.add_argument('--keep', type=float, default=0.1)
    a = ap.parse_args()
    if os.environ.get('NODE_INIT_ALL') == '1':      # Probe 03.10.: alle Bahnen der Quelle übernehmen (Geschwister als Warmstart)
        a.all = True
    watchdog(a.rss_gb, 'node')
    t0 = time.time(); c0 = time.process_time()
    import tbnb, sysbuild
    from tied_lp import TiedCappedLP
    from capped_lp import run_capped
    import capped_lp
    capped_lp.EARLY_OPEN_ENABLED = True           # EARLY_OPEN (env) nur im Start-LP eines Knotens
    st = pickle.load(open(a.src, 'rb'))
    meta = st['meta']
    assert meta['fam'] == a.fam, (meta['fam'], a.fam)
    rundir = os.path.join(SDIR, 'data', 'tbnb_' + a.fam)
    tbnb.init_worker(rundir)
    classes = json.load(open(a.classes))
    cid = a.id
    # Normierung: größte Klasse; bei Gleichstand nie die Eckklasse, wenn alle 4 Ecken besetzt sind (sonst ist M = need
    # immer, der Knoten entartet und braucht SAT_FIX; seit 02.10. 19:51, Befund der Band-Probe).  Gültigkeit unberührt:
    # das Blattzertifikat ist normierungsfrei.
    # seit 02.10. 23:35: nie auf eine Eckklasse normieren, solange es eine andere Klasse gibt (auch bei 3 Ecken: in
    # f9_c3 r.1 waren 76 von 224 Knoten unter 'corner' entartet, f10_c3 r.2 73 von 409; jede Entartung kostet ein zweites LP)
    iscorner = [str(c.get('name', '')).startswith('corner') for c in classes]
    avoid = any(iscorner) and any((not x) and c['n'] >= 1 for x, c in zip(iscorner, classes))
    order = sorted(range(len(classes)), key=lambda i: (1 if avoid and iscorner[i] else 0, -classes[i]['n']))
    width = st['width']
    fcs = [tbnb.fclass(classes[i], width) for i in order]; need = fcs[0]['n']
    pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
    w = np.asarray(st['vertex']['w']); nb = len(tbnb.G['S'].orbits)
    assert len(w) == nb + len(pts) + len(rules)
    if a.all:
        pk = pts; rk = rules
    else:
        pk = [o for j, o in enumerate(pts) if w[nb + j] > 1e-9]
        rk = [r for j, r in enumerate(rules) if w[nb + len(pts) + j] > 1e-9]
    S, rob, reg = sysbuild.build_system(tbnb.G['S'], pk, rk)
    # NODE_PRUNE_BASE (03.10. 02:55, Versuch): nur die in der Quelle aktiven Basis-Bahnen als Spalten (an der Wurzel 277 von
    # 3 509 aktiv); das LP ist eine Einschränkung (M höchstens größer, jedes w bleibt gültig).  Gespeichert wird w wieder im
    # vollen Spaltenlayout (Nullen für die weggelassenen Basis-Bahnen), so dass rulecg, Export und Prüfung unverändert bleiben.
    keep_cols = None
    pool = os.environ.get('NODE_POOL', '0') == '1'
    if pool:
        # Spaltenpool (03.10., tools/pool_lp.py): LP nur mit den in der Quelle aktiven Spalten, fehlende mit rc < 0 werden nach
        # dem ersten Lösen und am Ende nachgeladen; w wird im vollen Layout gespeichert (Export/Prüfer unverändert)
        import pool_lp
        jp = [j for j, o in enumerate(pts) if a.all or w[nb + j] > 1e-9]
        jr = [j for j, r in enumerate(rules) if a.all or w[nb + len(pts) + j] > 1e-9]
        wsrc = np.concatenate([w[:nb], w[nb + np.asarray(jp, dtype=np.int64)] if jp else np.zeros(0),
                               w[nb + len(pts) + np.asarray(jr, dtype=np.int64)] if jr else np.zeros(0)])
        assert len(wsrc) == len(S.orbits)
        S_full = S
        keep_pool = [o for o in range(len(S_full.orbits)) if wsrc[o] > 1e-9]
        S = pool_lp.reduced_system(S_full, keep_pool)
    if os.environ.get('NODE_PRUNE_BASE') == '1' and not pool:
        from kopt import OrbitSystem
        actb = [o for o in range(nb) if w[o] > 1e-9]
        keep_cols = actb + list(range(nb, len(S.orbits)))
        S_full = S
        S = OrbitSystem(S_full.xy, [S_full.orbits[o] for o in keep_cols])
    # SHADOW_LIB (03.10. ≈ 06:45, NUMERISCH): Strahl-Schatten aus der Box-Bibliothek in Zeilen, Sweep und Float-Prüfung
    # (tools/shadow/shadow_sys.py; Gültigkeit SCHRANKEN.md §3a).  Solche Zustände tragen meta['shadow_lib'] und sind ohne
    # Schatten-Prüfer NICHT exakt prüfbar.
    shadow_lib = os.environ.get('SHADOW_LIB') or st['meta'].get('shadow_lib')
    if shadow_lib:
        sys.path.insert(0, os.path.join(SDIR, 'tools', 'shadow'))
        if os.environ.get('SHADOW_KIND', 'corner') == 'corner':
            from shadow_sys2 import install as _sh_install
        else:
            from shadow_sys import install as _sh_install
        _sh_install(S, tbnb.LF, shadow_lib)
    lp = TiedCappedLP(S, tbnb.LF, fcs, cap=float(os.environ.get('CAP', '120')), wmax=float(os.environ.get('WMAX', '2')))
    fbo = [tbnb.fbox(classes[i]) for i in order]
    seen = set(); batch = []
    plc = st['placements']
    if a.warm == 'support':
        mu = np.asarray(st['vertex']['mu']); thr = 1e-6 * max(1.0, float(mu.max()) if len(mu) else 1.0)
        rs = np.random.default_rng(len(plc))
        plc = [plc[r] for r in range(len(plc)) if (r < len(mu) and mu[r] > thr) or rs.random() < a.keep]
    for (ci0, p0, b0) in plc:
        for p in tbnb.rot_points(p0):
            for j, i in enumerate(order):
                if tbnb.contains(classes[i], fbo[j], p):
                    bb, th = tbnb._b_of(fcs[j], p[2])
                    if bb is None:
                        continue
                    key = (j, round(float(p[0]), 12), round(float(p[1]), 12), round(float(th), 12))
                    if key not in seen:
                        seen.add(key); batch.append((j, (float(p[0]), float(p[1]), float(th)), float(bb)))
    nwarm = len(batch)
    rng = np.random.default_rng(len(cid) + nwarm)
    for j, fc in enumerate(fcs):
        box = fc['box']
        for _ in range(120):
            iv = fc['intervals'][rng.integers(len(fc['intervals']))]; r = iv['rf']
            x0, x1, y0, y1 = max(r, box[0]), min(tbnb.LF - r, box[1]), max(r, box[2]), min(tbnb.LF - r, box[3])
            if x0 <= x1 and y0 <= y1:
                batch.append((j, (rng.uniform(x0, x1), rng.uniform(y0, y1), iv['theta']), iv['b']))
    lp.add_rows(batch)
    M_first = lp.solve()
    pool_info = {}
    if pool:
        mk = lambda S_: TiedCappedLP(S_, tbnb.LF, fcs, cap=float(os.environ.get('CAP', '120')), wmax=float(os.environ.get('WMAX', '2')))
        n0 = len(keep_pool)
        lp, S, keep_pool, added = pool_lp.close_pool(mk, S_full, keep_pool, lp, passes=int(os.environ.get('NODE_POOL_PASSES', '3')))
        if added:
            M_first = lp.solve()
        pool_info.update(pool_start=n0, pool_added=added, pool_of=len(S_full.orbits))
    # NODE_STRIDES (03.10. 00:10): Schrittweiten der Separation (Standard 16,4,1 wie run_capped); Versuch: feinere Schrittweite
    # = mehr Separation je LP-Lösung, weniger Iterationen im langen Schwanz
    strides = tuple(int(x) for x in os.environ.get('NODE_STRIDES', '16,4,1').split(','))
    status, M, info = run_capped(lp, need, strides=strides, maxit=int(os.environ.get('NODE_MAXIT', '400')), eps_split=None, t_budget=a.tbudget,
                                 verbose=True, every=5, cap_rows=2000, stall_it=8, purge_min=int(os.environ.get('PURGE_MIN', '12000')))
    if pool:
        restarts = []
        while status != 'excluded' and len(restarts) < int(os.environ.get('NODE_POOL_RESTARTS', '1')) and not info.get('early_open'):
            neg, rmin = pool_lp.missing(lp, S_full, keep_pool)
            if len(neg) == 0 or rmin > -float(os.environ.get('NODE_POOL_RC_MIN', '0.02')):
                break
            keep_pool = sorted(set(keep_pool) | set(int(i) for i in neg))
            rows_now = list(lp.placements); t_left = a.tbudget - (time.time() - t0)
            print('  Pool: %d Spalten nachgeladen (rc min %.4f), Neustart mit %d Zeilen' % (len(neg), rmin, len(rows_now)), flush=True)
            del lp
            lp, S, M_re = pool_lp.rebuild(mk, S_full, keep_pool, rows_now)
            restarts.append(dict(added=int(len(neg)), M_before=float(M), M_restart=float(M_re)))
            if t_left <= 60:
                status, M = 'budget', M_re
                break
            status, M, info2 = run_capped(lp, need, strides=strides, maxit=int(os.environ.get('NODE_MAXIT', '400')), eps_split=None, t_budget=t_left,
                                          verbose=True, every=5, cap_rows=2000, stall_it=8, purge_min=int(os.environ.get('PURGE_MIN', '12000')))
            info = dict(info2, it=(info.get('it') or 0) + (info2.get('it') or 0))
        pool_info.update(pool_restarts=restarts, pool_cols_end=len(keep_pool))
    sol = lp.h.getSolution(); lam = float(abs(sol.row_dual[0]))
    rec = dict(fam=a.fam, id=cid, parent=cid.rsplit('.', 1)[0], src=os.path.basename(a.src),
               classes=[(c['name'], c['n']) for c in classes], need=need, inherited_points=len(pk), inherited_rules=len(rk),
               warm_rows=nwarm, warm_mode=a.warm, M_first=M_first, status=status, M=M, gap=M - need, it=info.get('it'), surplus=info.get('surplus'),
               rows_end=lp.nrows, lam=lam)
    # UB (nur Anzeige in ui_export): volle Minima aller Klassen, kostete im Profil 03.10. 02:05 rund ein Viertel eines kurzen
    # Start-LP (26 von 105 s); seit 02:10 nur mit NODE_UB=1
    if os.environ.get('NODE_UB', '0') == '1':
        try:
            class SW: pass
            sw = SW(); sw.S = S; sw.L = tbnb.LF
            W = {o: float(lp.w[o]) for o in range(lp.K) if lp.w[o] > 0}
            gam = [tbnb.class_min_tied(fc, W, 1, sw) for fc in fcs]
            cw = float(lp.S.cost @ lp.w)
            rec['UB'] = (cw - sum(fc['n'] * g for fc, g in zip(fcs[1:], gam[1:]))) / gam[0] if gam[0] > 0 else None
        except Exception as e:
            rec['UB_error'] = repr(e)
    rec.update(pool_info)
    def full_w(wr):
        if pool:
            return pool_lp.full_w(S, wr)
        if keep_cols is None:
            return wr.copy()
        wf = np.zeros(len(S_full.orbits)); wf[np.asarray(keep_cols)] = wr
        return wf
    if keep_cols is not None:
        rec['pruned_base'] = dict(kept=len(keep_cols) - (len(S_full.orbits) - nb), of=nb)
    meta2 = dict(meta); meta2.update(id=cid, need=need, parent=cid.rsplit('.', 1)[0])
    if shadow_lib:
        meta2['shadow_lib'] = shadow_lib
    new_state = dict(meta=meta2, classes=classes, order=order, width=width, fcs=[dict(n=fc['n'], box=fc['box']) for fc in fcs],
                     placements=list(lp.placements),
                     vertex=dict(M=M, mu=lp.mu.copy(), w=full_w(lp.w), G=lp.G.copy(), status=lp.status, lam=lam),
                     cg_orbits=pk, new_points=[], rules=rk, nbase=st['nbase'], hist=[dict(rec)])
    out = os.path.join(os.environ.get('NODE_INIT_OUTDIR') or os.path.join(SDIR, 'state'), '%s_%s_I0.pkl' % (a.fam, cid))
    tmp = out + '.tmp'
    pickle.dump(new_state, open(tmp, 'wb'))
    os.replace(tmp, out)
    rec.update(state_out=out, wall=round(time.time() - t0, 1), cpu=round(time.process_time() - c0, 1),
               rss_gb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1e9 if sys.platform == "darwin" else 1e6), 2))
    print('RESULT ' + json.dumps(rec), flush=True)


if __name__ == '__main__':
    main()
