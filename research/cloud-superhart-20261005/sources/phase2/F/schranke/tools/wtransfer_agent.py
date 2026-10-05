"""Gewichte-Übertragung als Nebenprozess der Band-zuerst-Bäume (F/schranke, 03.10.2026).

usage: source BF/env.sh; python3 tools/wtransfer_agent.py [--loop 120] [--max_src 60]
Für jeden Baum in S/state/tree_*.json und jeden ausgeschlossenen Knoten (Quelle: Gewichte w und alle Spalten seines
Endzustands) werden die Float-Minima über alle Klassenstücke (Box, Kettenbereich) der ausstehenden auswertbaren Knoten
berechnet, je Stück und Quelle einmal (tbnb.class_mins_tied_grouped, alle Intervalle, wie true_check), und für jeden
ausstehenden Knoten das normierungsfreie Blattkriterium Σ n_k·min_k > C(w)·(1 + CHECK_SAFETY) geprüft.  Schließt ein w den
Knoten, wird der abgeleitete Zustand (gleiche Gewichte und Spalten, Klassen des Knotens) als S/state/<FAM>_<NID>_I0.pkl
geschrieben: der Baumtreiber übernimmt ihn statt eines eigenen Start-LP (tree_driver.lp_step rechnet nur, wenn kein
I0-Zustand existiert); die exakte Prüfung (auto_cert2/cert_batch, tree_certify: Zertifikatsklassen = Knotenklassen)
entscheidet wie bei jedem Blatt.  Erste Probe 03.10. 00:35: f10_c2 r.3.0.1.7 mit den Gewichten von r.3.0.0.7, Python- und
JS-Prüfer PASS.  Nur lesend auf den Bäumen.  Protokoll logs/wtransfer.log.
"""
import os, sys, json, glob, time, pickle, argparse
import numpy as np
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code'))


def grid_split_pending(classes, spec):
    """würde tree_driver.grid_step diesen Knoten noch teilen? (gleiche Regel, Eckklassen ausgenommen)"""
    import math
    sp = []
    for part in [x for x in (spec or '').split(',') if x]:
        f = part.split(':')
        sp.append(('', [float(f[0])]) if len(f) == 1 else (f[0], [float(v) for v in f[1:]]))
    skip = [x for x in os.environ.get('GRID_SKIP', 'corner').split(',') if x]
    for c in classes:
        nm = str(c.get('name', ''))
        if c['n'] < 1 or any(nm.startswith(x) for x in skip):
            continue
        for pre, degs in sp:
            if pre and not nm.startswith(pre):
                continue
            for d in degs:
                k = int(math.tan(math.radians(d) / 2) * 6000)
                if c['k0'] < k < c['k1']:
                    return True
    return False


def rkey(c):
    return (tuple(str(x) for x in c['box']), int(c['k0']), int(c['k1']))


def log(msg):
    with open(os.path.join(SDIR, 'logs', 'wtransfer.log'), 'a') as fh:
        fh.write('%s %s\n' % (time.strftime('%H:%M:%S'), msg))


def one_pass(a, memo):
    import tbnb, sysbuild
    safety = float(os.environ.get('CHECK_SAFETY', '5e-4'))
    tried = memo.setdefault('tried', set())
    n_ok = 0
    for p in sorted(glob.glob(os.path.join(SDIR, 'state', 'tree_*.json'))):
        try:
            t = json.load(open(p))
        except ValueError:
            continue
        fam = t['fam']; N = t['nodes']
        spec = (t.get('params') or {}).get('grid') or ''

        def open_nodes():
            return [n for n in N.values() if n['status'] == 'pending' and n.get('kind') == 'eval'
                    and not (n.get('grid') and grid_split_pending(n['classes'], spec))
                    and not os.path.exists(os.path.join(SDIR, 'state', '%s_%s_I0.pkl' % (fam, n['id'])))]
        pend = open_nodes()
        src = [n for n in N.values() if n['status'] == 'excluded' and n.get('final_state') and os.path.exists(n['final_state'])
               and 'wtransfer_from' not in json.dumps(n.get('steps') or [])]
        if not pend or not src:
            continue
        tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + fam))
        regions = {}
        for nd in pend:
            for c in nd['classes']:
                if c['n'] >= 1:
                    regions.setdefault(rkey(c), c)
        for s in sorted(src, key=lambda n: n['id'])[:a.max_src]:
            sp = s['final_state']
            todo_nodes = [nd for nd in pend if (fam, nd['id'], sp) not in tried
                          and not os.path.exists(os.path.join(SDIR, 'state', '%s_%s_I0.pkl' % (fam, nd['id'])))]
            if not todo_nodes:
                continue
            t0 = time.time()
            st = pickle.load(open(sp, 'rb'))
            if (st.get('meta') or {}).get('wtransfer_from'):
                continue                                   # nur echte LP-Zustände als Quelle
            cache = memo.setdefault((fam, sp), {})
            need_k = sorted(set(rkey(c) for nd in todo_nodes for c in nd['classes'] if c['n'] >= 1) - set(cache))
            if need_k:
                pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
                w = np.asarray(st['vertex']['w'], dtype=float)
                S, rob, reg = sysbuild.build_system(tbnb.G['S'], pts, rules)
                if len(w) != len(S.orbits):
                    log('%s Quelle %s: Spaltenzahl passt nicht' % (fam, s['id'])); continue

                class SW: pass
                sw = SW(); sw.S = S; sw.L = tbnb.LF
                W = {o: float(w[o]) for o in range(len(w)) if w[o] > 0}
                cache['C'] = float(S.cost @ w)
                fcs = []
                for k in need_k:
                    c = dict(regions[k]); c['n'] = 1
                    fcs.append(tbnb.fclass(c, st['width']))
                for k, m in zip(need_k, tbnb.class_mins_tied_grouped(fcs, W, 1, sw)):
                    cache[k] = float(m)
            C = cache['C']
            hits = 0
            for nd in todo_nodes:
                tried.add((fam, nd['id'], sp))
                tot = sum(int(c['n']) * cache[rkey(c)] for c in nd['classes'] if c['n'] >= 1)
                if tot > C * (1 + safety):
                    out = os.path.join(SDIR, 'state', '%s_%s_I0.pkl' % (fam, nd['id']))
                    if os.path.exists(out):
                        continue
                    meta = dict(st['meta']); meta.update(id=nd['id'], wtransfer_from=os.path.basename(sp))
                    new = dict(st); new['classes'] = nd['classes']; new['meta'] = meta
                    new['order'] = sorted(range(len(nd['classes'])), key=lambda i: -nd['classes'][i]['n'])
                    new['hist'] = list(st.get('hist') or []) + [dict(status='excluded', wtransfer=os.path.basename(sp), surplus=(tot - C) / C)]
                    tmp = out + '.wt'
                    pickle.dump(new, open(tmp, 'wb')); os.replace(tmp, out)
                    hits += 1; n_ok += 1
                    log('%s %s <- %s: ÜBERNOMMEN, Überschuss %+.6f' % (fam, nd['id'], s['id'], (tot - C) / C))
            log('%s Quelle %s: %d Knoten geprüft, %d übernommen, %d neue Stücke, %.0f s' % (fam, s['id'], len(todo_nodes), hits, len(need_k),
                                                                                    time.time() - t0))
    return n_ok


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--loop', type=float, default=120); ap.add_argument('--max_src', type=int, default=60)
    a = ap.parse_args()
    os.chdir(SDIR)
    memo = {}
    while True:
        n = one_pass(a, memo)
        if a.loop <= 0 or os.path.exists(os.path.join(SDIR, 'STOP_WTRANSFER')):
            break
        if n == 0:
            time.sleep(a.loop)


if __name__ == '__main__':
    main()
