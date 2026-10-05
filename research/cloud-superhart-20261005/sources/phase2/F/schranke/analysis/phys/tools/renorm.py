"""Umnormierung exakt entarteter Knoten (SAT_FIX) für Regel-CG-Zustände (F/schranke, 01.10.2026).  NUMERISCH.

usage: source env.sh; python3 tools/renorm.py STATE [--tbudget S] [--rss_gb G]
Vorlage (nur gelesen, nicht geändert): F/v4/code/v4rules.py sat_target / is_corner (md5 d634e9a2…) und
F/v4/code/tbnb.py sat_renorm / norm_key / ckey (md5 e8769f34…).
Auslöser (prüft der Aufrufer): Knoten nicht ausgeschlossen und |M - need| < 1e-6.  Grund: sitzt die Normierungsklasse
an ihrer Zählgrenze (Eckstücke bei Eckenzahl 4, Hug-Stücke bei voll belegten Eckzonen), ist ein Zählvektor immer
zulässig, also M <= need unabhängig von den Spalten (degen §1); Lücke und Duale sind blind.
Zielklasse (sat_target): die größte Klasse außerhalb der gesättigten Gruppe {Normierungsklasse order[0]} +
{LP-Positionen j > 0 mit G_j > 1e-3} + {alle Eckstücke, wenn die Eckenzahl 4 ist}.
Zweites LP: dasselbe Spaltensystem (Basis + Punkt- und Regel-Bahnen des Zustands), dieselben Zeilen (alle Platzierungen,
auf die neuen Positionen abgebildet), dieselbe Kette und Kappe; die Zielklasse ist LP-Klasse 0; run_capped bis zur
Konvergenz (eps_split=None, wie alle Regel-CG-LPs).  Übernommen nur bei Status excluded / not_excluded / split;
sonst (Budget, Zeitlimit, Fehler) bleibt der alte Zustand ('used' != 'lp').
Ausgabe: Zeile 'RESULT {...}' mit renorm-Info (Klasse, M, need vorher und nachher); bei 'used' == 'lp' Zustand
state/<FAM>_<NID>_N0.pkl (Format wie rulecg, order = neue Reihenfolge) für weitere PR-Runden.
Gültigkeit unberührt: Ausschluss nur über den True-Check und das normierungsfreie Blattzertifikat (sum n_k Gamma_k >
Budget aus den Gewichten).
"""
import os, sys, json, time, pickle, argparse, resource, hashlib
from fractions import Fraction as F
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools'))
import numpy as np
from rulecg import watchdog


def is_corner(c):
    """wie v4rules.is_corner"""
    return str(c.get('name', '')).startswith('corner')


def sat_target(classes, order, Gv, gtol=1e-3, extra=()):
    """wie v4rules.sat_target; extra = weitere LP-Positionen, die als gesättigt gelten (Ausweichen, Auftrag 02.10.)"""
    corner_sat = sum(c['n'] for c in classes if is_corner(c)) >= 4
    sat = {0} | set(extra)
    for j in range(len(order)):
        if 0 < j < len(Gv) and Gv[j] > gtol:
            sat.add(j)
        if corner_sat and is_corner(classes[order[j]]):
            sat.add(j)
    names = [classes[order[j]].get('name') for j in sorted(sat)]
    cand = [j for j in range(len(order)) if j not in sat and classes[order[j]]['n'] >= 1]
    if not cand:
        return None, None, None, names
    jt = cand[0]
    order2 = [order[jt]] + [order[j] for j in range(len(order)) if j != jt]
    pos2 = {ci: k for k, ci in enumerate(order2)}
    return jt, order2, pos2, names


def ckey(c):
    return json.dumps([[str(F(v)) for v in c['box']], c['k0'], c['k1']])


def norm_key(c):
    """wie tbnb.norm_key (v4): Schlüssel der Normierungsklasse (Stück und Anzahl)"""
    return hashlib.sha1((ckey(c) + '|%d' % c['n']).encode()).hexdigest()[:16]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('state'); ap.add_argument('--tbudget', type=float, default=7200); ap.add_argument('--rss_gb', type=float, default=4.5)
    ap.add_argument('--target', help='Normierung erzwingen: Klassenname (Probe \'andere Normierung\', 02.10. 18:53); ein Versuch, '
                                     'auch bei nicht entartetem Zustand; sonst sat_target wie bisher')
    a = ap.parse_args()
    watchdog(a.rss_gb, 'renorm')
    t0 = time.time(); c0 = time.process_time()
    import tbnb, sysbuild
    from tied_lp import TiedCappedLP
    from capped_lp import run_capped
    st = pickle.load(open(a.state, 'rb'))
    meta = st['meta']; fam, nid = meta['fam'], meta['id']
    tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + fam))
    classes, order, width = st['classes'], st['order'], st['width']
    M0 = float(st['vertex']['M']); need0 = int(classes[order[0]]['n'])
    Gv = np.asarray(st['vertex'].get('G', []), dtype=float)
    gtol = float(os.environ.get('SAT_GTOL', '1e-3')); tries = int(os.environ.get('SAT_TRIES', '3'))
    info = dict(cls0=classes[order[0]].get('name'), key0=norm_key(classes[order[0]]), M0=M0, need0=need0, attempts=[])
    rec = dict(fam=fam, id=nid, src=os.path.basename(a.state), renorm=info)
    pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
    S, rob, reg = sysbuild.build_system(tbnb.G['S'], pts, rules)
    assert len(S.orbits) == len(st['vertex']['w']), 'Spaltensystem passt nicht zum Zustand'
    extra = []; best = None
    for att in range(tries):
        # Ausweichen (Auftrag 02.10.): ist auch das umnormierte LP exakt entartet, gilt die bisherige Zielklasse als
        # gesättigt, und die nächste ungesättigte Klasse wird Normierung; höchstens SAT_TRIES Versuche
        if a.target:
            if att > 0:
                break
            jts = [j for j in range(len(order)) if classes[order[j]].get('name') == a.target and classes[order[j]]['n'] >= 1 and j > 0]
            if not jts:
                info['attempts'].append(dict(used='none', err='Zielklasse %s nicht verfügbar' % a.target)); break
            jt = jts[0]; order2 = [order[jt]] + [order[j] for j in range(len(order)) if j != jt]
            pos2 = {ci: k for k, ci in enumerate(order2)}; sat_names = ['erzwungen']
        else:
            jt, order2, pos2, sat_names = sat_target(classes, order, Gv, gtol, extra)
        if jt is None:
            info['attempts'].append(dict(used='none', sat=sat_names)); break
        tgt = classes[order[jt]]
        try:
            fcs2 = [tbnb.fclass(classes[i], width) for i in order2]
            lp2 = TiedCappedLP(S, tbnb.LF, fcs2, cap=float(os.environ.get('CAP', '120')), wmax=float(os.environ.get('WMAX', '2')))
            need2 = fcs2[0]['n']
            lp2.add_rows([(pos2[order[ci]], p, b) for (ci, p, b) in st['placements']])
            print('SAT_FIX Versuch %d: entartet unter %s (n=%d), umnormiert auf %s (n=%d), gesättigt %s, Warmzeilen %d' % (
                att + 1, info['cls0'], need0, tgt.get('name'), need2, sat_names, lp2.nrows), flush=True)
            status2, M2, info2 = run_capped(lp2, need2, maxit=int(os.environ.get('NODE_MAXIT', '400')), eps_split=None, t_budget=a.tbudget,
                                            verbose=True, every=5, cap_rows=2000, stall_it=8, purge_min=int(os.environ.get('PURGE_MIN', '12000')))
        except Exception as e:             # nie den Knoten verlieren: altes Verhalten
            info['attempts'].append(dict(cls=tgt.get('name'), used='error', err=repr(e)[:200])); break
        at = dict(cls=tgt.get('name'), idx=order[jt], need=int(tgt['n']), key=norm_key(tgt), sat=sat_names, status=str(status2), M=M2,
                  gap=(M2 - need2) if M2 is not None else None, it=info2.get('it'))
        info['attempts'].append(at)
        if status2 not in ('excluded', 'not_excluded', 'split'):
            break
        best = (jt, order2, tgt, lp2, need2, status2, M2, info2, fcs2)
        if status2 == 'excluded' or abs(M2 - need2) >= float(os.environ.get('SAT_TOL', '1e-6')):
            break                          # informativ (oder ausgeschlossen): übernehmen
        extra.append(jt)                   # jt = LP-Position in der alten Reihenfolge
    if best is None:
        last = info['attempts'][-1] if info['attempts'] else {}
        info.update(used=last.get('used') or ('lp_' + str(last.get('status'))), secs=round(time.time() - t0, 1))
        print('RESULT ' + json.dumps(rec), flush=True)
        return
    jt, order2, tgt, lp2, need2, status2, M2, info2, fcs2 = best
    sat_names = info['attempts'][-1].get('sat')
    info.update(cls=tgt.get('name'), idx=order[jt], need=int(tgt['n']), key=norm_key(tgt), sat=sat_names, rows0=lp2.nrows)
    sol = lp2.h.getSolution(); lam = float(abs(sol.row_dual[0]))
    info.update(used='lp', M=M2, lp_status=status2, it=info2.get('it'), gap=M2 - need2, secs=round(time.time() - t0, 1))
    rec.update(status=status2, M=M2, need=need2, gap=M2 - need2, surplus=info2.get('surplus'), rows_end=lp2.nrows, lam=lam)
    meta2 = dict(meta); meta2.update(need=need2)
    new_state = dict(meta=meta2, classes=classes, order=order2, width=width, fcs=[dict(n=fc['n'], box=fc['box']) for fc in fcs2],
                     placements=list(lp2.placements),
                     vertex=dict(M=M2, mu=lp2.mu.copy(), w=lp2.w.copy(), G=lp2.G.copy(), status=lp2.status, lam=lam),
                     cg_orbits=list(st['cg_orbits']), new_points=list(st.get('new_points', [])), rules=rules, nbase=st['nbase'],
                     hist=list(st.get('hist') or []) + [dict(rec)], renorm=info)
    out = os.path.join(os.environ.get('NODE_INIT_OUTDIR') or os.path.join(SDIR, 'state'), '%s_%s_N0.pkl' % (fam, nid))
    tmp = out + '.tmp'
    pickle.dump(new_state, open(tmp, 'wb'))
    os.replace(tmp, out)
    rec.update(state_out=out, wall=round(time.time() - t0, 1), cpu=round(time.process_time() - c0, 1),
               rss_gb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1e9 if sys.platform == "darwin" else 1e6), 2))
    print('RESULT ' + json.dumps(rec), flush=True)


if __name__ == '__main__':
    main()
