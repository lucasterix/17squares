"""Frischer Wurzelzustand ohne Produktions-CG (F/schranke, 01.10.2026).  NUMERISCH.

usage: source env.sh; python3 tools/fresh_root.py FAM ID [--width 1/1500] [--rss_gb G]
Klassen aus data/tbnb_<FAM>/events_roots.jsonl (Knotenzeile ID).  Orbitsystem: nur die Basis (3509 Bahnen).
Zeilen: rows/<ID>.pkl der Produktion, falls vorhanden (jede Drehung, jede passende Klasse), plus 120 Zufallszeilen je
Klasse (wie tbnb).  run_capped bis zur Konvergenz (eps_split=None).  Zustand state/<FAM>_<ID>_s0.pkl im Format von
restore_root (cg_orbits = [], new_points = [], rules = []); danach PR-Runden mit rulecg.py.
"""
import os, sys, json, time, pickle, argparse, resource
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools'))
import numpy as np
from rulecg import watchdog


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('fam'); ap.add_argument('id'); ap.add_argument('--width', default='1/1500')
    ap.add_argument('--rss_gb', type=float, default=4.5); ap.add_argument('--tbudget', type=float, default=7200)
    a = ap.parse_args()
    watchdog(a.rss_gb, 'fresh')
    t0 = time.time(); c0 = time.process_time()
    import tbnb
    from tied_lp import TiedCappedLP
    from capped_lp import run_capped
    rundir = os.path.join(SDIR, 'data', 'tbnb_' + a.fam)
    node = res = None
    for line in open(os.path.join(rundir, 'events_roots.jsonl')):
        d = json.loads(line)
        if d['kind'] == 'node' and d['node']['id'] == a.id:
            node = d['node']
        if d['kind'] == 'result' and d['res']['id'] == a.id:
            res = d['res']
    assert node is not None, (a.fam, a.id)
    tbnb.init_worker(rundir)
    classes = node['classes']
    order = sorted(range(len(classes)), key=lambda i: -classes[i]['n'])
    fcs = [tbnb.fclass(classes[i], a.width) for i in order]; need = fcs[0]['n']
    S = tbnb.G['S']
    lp = TiedCappedLP(S, tbnb.LF, fcs, cap=float(os.environ.get('CAP', '120')), wmax=float(os.environ.get('WMAX', '2')))
    batch = []; seen = set(); nwarm = 0
    rp = os.path.join(rundir, 'rows', a.id + '.pkl')
    if os.path.exists(rp):
        fbo = [tbnb.fbox(classes[i]) for i in order]
        for (p0, b0) in pickle.load(open(rp, 'rb')):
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
    rng = np.random.default_rng(len(a.id) + nwarm)
    for j, fc in enumerate(fcs):
        box = fc['box']
        for _ in range(120):
            iv = fc['intervals'][rng.integers(len(fc['intervals']))]; r = iv['rf']
            x0, x1, y0, y1 = max(r, box[0]), min(tbnb.LF - r, box[1]), max(r, box[2]), min(tbnb.LF - r, box[3])
            if x0 <= x1 and y0 <= y1:
                batch.append((j, (rng.uniform(x0, x1), rng.uniform(y0, y1), iv['theta']), iv['b']))
    lp.add_rows(batch)
    status, M, info = run_capped(lp, need, maxit=int(os.environ.get('NODE_MAXIT', '400')), eps_split=None, t_budget=a.tbudget,
                                 verbose=True, every=5, cap_rows=2000, stall_it=8, purge_min=int(os.environ.get('PURGE_MIN', '12000')))
    sol = lp.h.getSolution(); lam = float(abs(sol.row_dual[0]))
    out = dict(fam=a.fam, id=a.id, M_prod=(res or {}).get('M'), prod_status=(res or {}).get('status'), M=M, need=need, gap=M - need,
               status=status, it=info.get('it'), surplus=info.get('surplus'), lam=lam, rows=lp.nrows, warm=nwarm,
               classes=[(c['name'], c['n']) for c in classes], wall=round(time.time() - t0, 1), cpu=round(time.process_time() - c0, 1),
               rss_gb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1e9 if sys.platform == 'darwin' else 1e6), 2))
    st = dict(meta=dict(fam=a.fam, id=a.id, need=need, M_prod=out['M_prod']), classes=classes, order=order, width=a.width,
              fcs=[dict(n=fc['n'], box=fc['box']) for fc in fcs], placements=list(lp.placements),
              vertex=dict(M=M, mu=lp.mu.copy(), w=lp.w.copy(), G=lp.G.copy(), status=lp.status, lam=lam),
              cg_orbits=[], new_points=[], rules=[], nbase=len(S.orbits), hist=[dict(out)])
    pickle.dump(st, open(os.path.join(SDIR, 'state', '%s_%s_s0.pkl' % (a.fam, a.id)), 'wb'))
    print('RESULT ' + json.dumps(out), flush=True)


if __name__ == '__main__':
    main()
