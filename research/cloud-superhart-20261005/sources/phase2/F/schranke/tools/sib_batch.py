"""Geschwister im selben LP (F/schranke, 03.10.2026): alle Kinder einer Zählteilung in EINEM LP auswerten.  NUMERISCH.

usage: source env.sh; python3 tools/sib_batch.py --fam FAM --from SRC.pkl --kids KIDS.json [--out DIR] [--norm NAME]
KIDS.json: Liste {"id": NID, "classes": [...]} (Kinder einer gewöhnlichen gebundenen Zählteilung, z. B. Ring- oder
Neigungsteilung: dieselben Teilklassen (Box, Kettenbereich), nur andere Anzahlen).
Idee: Die Zeilen a(p)·w ≥ G_k hängen nur von den Teilklassen ab, nicht von den Anzahlen; die Anzahlen stehen nur im Ziel
(min cost·w − Σ_k n_k G_k).  Also teilen sich alle Geschwister ein Zeilensystem: Zeilen, die die Separation für ein Kind
findet, sind gültige Zeilen für alle.  Die Kinder werden nacheinander gelöst (Zielkoeffizienten wechseln, Basis bleibt),
je Kind run_capped bis zur Konvergenz (wie node_init), danach der Zustand im node_init-Format (nur die Klassen mit n ≥ 1,
deren Zeilen) nach DIR/<FAM>_<NID>_I0.pkl.  Normierung: eine Klasse mit n ≥ 1 in allen Kindern (Standard: die größte).
Gültigkeit unberührt: jedes Kind hat sein eigenes normierungsfreies Blattkriterium und geht durch die exakte Prüfung.
"""
import os, sys, json, time, pickle, argparse, resource
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools'))
import numpy as np


def rkey(c):
    return (tuple(str(x) for x in c['box']), int(c['k0']), int(c['k1']))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fam', required=True); ap.add_argument('--from', dest='src', required=True); ap.add_argument('--kids', required=True)
    ap.add_argument('--out', default=os.path.join(SDIR, 'tmp', 'sib')); ap.add_argument('--norm', default='')
    ap.add_argument('--warm', choices=('all', 'support'), default='support'); ap.add_argument('--keep', type=float, default=0.1)
    ap.add_argument('--tbudget', type=float, default=7200)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    t0 = time.time(); c0 = time.process_time()
    import tbnb, sysbuild, highspy
    from tied_lp import TiedCappedLP
    from capped_lp import run_capped
    import capped_lp
    capped_lp.EARLY_OPEN_ENABLED = True
    st = pickle.load(open(a.src, 'rb'))
    tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + a.fam))
    kids = json.load(open(a.kids))
    # gemeinsame Teilklassen (Vereinigung über die Kinder, Schlüssel Box+Kettenbereich)
    sub = {}; counts = []
    for kd in kids:
        cnt = {}
        for c in kd['classes']:
            k = rkey(c)
            if k not in sub:
                sub[k] = dict(c)
            cnt[k] = cnt.get(k, 0) + int(c['n'])
        counts.append(cnt)
    keys = list(sub)
    # Normierungsklasse: in allen Kindern vorhanden; nie Ecken, wenn es anders geht; sonst die größte
    common = [k for k in keys if all(cnt.get(k, 0) >= 1 for cnt in counts)]
    assert common, 'keine gemeinsame Klasse'
    def score(k):
        nm = str(sub[k].get('name', ''))
        return (0 if nm.startswith('corner') else 1, min(cnt[k] for cnt in counts))
    nk = [k for k in common if sub[k].get('name') == a.norm] or [max(common, key=score)]
    norm = nk[0]
    order = [norm] + [k for k in keys if k != norm]
    width = st['width']
    classes = [dict(sub[k], n=1) for k in order]
    fcs = [tbnb.fclass(c, width) for c in classes]
    pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
    w0 = np.asarray(st['vertex']['w']); nb = len(tbnb.G['S'].orbits)
    pk = [o for j, o in enumerate(pts) if w0[nb + j] > 1e-9]
    rk = [r for j, r in enumerate(rules) if w0[nb + len(pts) + j] > 1e-9]
    S, rob, reg = sysbuild.build_system(tbnb.G['S'], pk, rk)
    lp = TiedCappedLP(S, tbnb.LF, fcs, cap=float(os.environ.get('CAP', '120')), wmax=float(os.environ.get('WMAX', '2')))
    fbo = [tbnb.fbox(c) for c in classes]
    plc = st['placements']
    if a.warm == 'support':
        mu = np.asarray(st['vertex']['mu']); thr = 1e-6 * max(1.0, float(mu.max()) if len(mu) else 1.0)
        rs = np.random.default_rng(len(plc))
        plc = [plc[r] for r in range(len(plc)) if (r < len(mu) and mu[r] > thr) or rs.random() < a.keep]
    seen = set(); batch = []
    for (ci0, p0, b0) in plc:
        for p in tbnb.rot_points(p0):
            for j, c in enumerate(classes):
                if tbnb.contains(c, fbo[j], p):
                    bb, th = tbnb._b_of(fcs[j], p[2])
                    if bb is None:
                        continue
                    key = (j, round(float(p[0]), 12), round(float(p[1]), 12), round(float(th), 12))
                    if key not in seen:
                        seen.add(key); batch.append((j, (float(p[0]), float(p[1]), float(th)), float(bb)))
    rng = np.random.default_rng(len(batch))
    for j, fc in enumerate(fcs):
        box = fc['box']
        for _ in range(120):
            iv = fc['intervals'][rng.integers(len(fc['intervals']))]; r = iv['rf']
            x0, x1, y0, y1 = max(r, box[0]), min(tbnb.LF - r, box[1]), max(r, box[2]), min(tbnb.LF - r, box[3])
            if x0 <= x1 and y0 <= y1:
                batch.append((j, (rng.uniform(x0, x1), rng.uniform(y0, y1), iv['theta']), iv['b']))
    lp.add_rows(batch)
    print('SIB gemeinsames LP: %d Teilklassen, %d Warmzeilen, Normierung %s (n=%d), Aufbau %.1f s' % (
        len(classes), len(batch), sub[norm].get('name'), counts[0][norm], time.time() - t0), flush=True)
    all_iv = [list(fc['intervals']) for fc in fcs]
    res = []
    # Reihenfolge: Kinder nach dem Zählvektor sortiert (benachbarte Anzahlen nacheinander, warme Basis passt besser)
    for idx in sorted(range(len(kids)), key=lambda i: [counts[i].get(k, 0) for k in order]):
        kd = kids[idx]; cnt = counts[idx]; tk = time.time(); ck = time.process_time()
        need = cnt[norm]
        ns = [cnt.get(k, 0) for k in order]
        B = float(os.environ.get('G_BOUND', '1e4'))
        for j in range(len(classes)):
            classes[j]['n'] = ns[j]; lp.classes[j]['n'] = ns[j]
            # Klassen ohne Quadrate: G auf -B festhalten (keine verletzten Zeilen, keine Separation); ein Intervall für
            # true_check (0 x endliches Minimum)
            lp.classes[j]['ivs'] = all_iv[j] if ns[j] >= 1 else all_iv[j][:1]
            lp.classes[j]['intervals'] = all_iv[j]
            if j >= 1:
                lo, hi = (-B, B) if ns[j] >= 1 else (-B, -B)
                lp.h.changeColBounds(lp.K + j, lo, hi)
        cost = np.array([0.0] + [-float(n) for n in ns[1:]])
        lp.h.changeColsCost(len(classes), np.arange(lp.K, lp.K + len(classes), dtype=np.int32), cost)
        lp._dirty = True; lp._last_ok = False
        if hasattr(lp, 'nmargin'):
            lp.nmargin = 0; lp.set_margin(0.0)
        M_first = lp.solve()
        status, M, info = run_capped(lp, need, maxit=int(os.environ.get('NODE_MAXIT', '400')), eps_split=None, t_budget=a.tbudget,
                                     verbose=False, every=5, cap_rows=2000, stall_it=8, purge_min=int(os.environ.get('PURGE_MIN', '12000')))
        sol = lp.h.getSolution(); lam = float(abs(sol.row_dual[0]))
        # Zustand im node_init-Format: nur Klassen mit n >= 1 (Reihenfolge des Kindes), deren Zeilen
        keep = [j for j in range(len(classes)) if ns[j] >= 1]
        pos = {j: i for i, j in enumerate(keep)}
        kc = [dict(sub[order[j]], n=ns[j]) for j in keep]
        rows = [(pos[ci], p, b) for (ci, p, b) in lp.placements if ci in pos]
        rmask = np.array([ci in pos for (ci, p, b) in lp.placements])
        mu = lp.mu.copy()[:len(lp.placements)][rmask] if len(lp.mu) >= len(lp.placements) else lp.mu.copy()
        Gk = np.array([lp.G[j] for j in keep])
        rec = dict(fam=a.fam, id=kd['id'], parent=kd['id'].rsplit('.', 1)[0], src=os.path.basename(a.src), classes=[(c.get('name'), c['n']) for c in kc],
                   need=need, sib_batch=True, M_first=M_first, status=status, M=M, gap=M - need, it=info.get('it'), rows_end=lp.nrows, lam=lam,
                   cpu=round(time.process_time() - ck, 1), wall=round(time.time() - tk, 1))
        meta = dict(st['meta']); meta.update(id=kd['id'], need=need, parent=rec['parent'])
        new_state = dict(meta=meta, classes=kc, order=list(range(len(kc))), width=width, fcs=[dict(n=c['n'], box=fcs[j]['box']) for c, j in zip(kc, keep)],
                         placements=rows, vertex=dict(M=M, mu=mu, w=lp.w.copy(), G=Gk, status=lp.status, lam=lam),
                         cg_orbits=pk, new_points=[], rules=rk, nbase=st['nbase'], hist=[dict(rec)])
        out = os.path.join(a.out, '%s_%s_I0.pkl' % (a.fam, kd['id']))
        pickle.dump(new_state, open(out + '.tmp', 'wb')); os.replace(out + '.tmp', out)
        rec['state_out'] = out
        print('SIBRES ' + json.dumps(rec), flush=True)
        res.append(rec)
    print('SIB fertig: %d Kinder, CPU %.1f s, Wand %.1f s, Zeilen %d, RSS %.2f GB' % (
        len(res), time.process_time() - c0, time.time() - t0, lp.nrows,
        resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1e9 if sys.platform == 'darwin' else 1e6)), flush=True)


if __name__ == '__main__':
    main()
