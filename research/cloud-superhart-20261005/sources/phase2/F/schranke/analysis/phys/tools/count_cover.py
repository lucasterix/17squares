"""Zählprofil-Abdeckung: wie viele Band-Zählvektoren eines Knotens schließt ein Gewichtsvektor w? (F/schranke, 02.10.2026)

usage: source env.sh; python3 tools/count_cover.py --fam FAM --classes NODE.json --states A.pkl[,B.pkl...] [--cuts 11.8,36]
                                                  [--safety 1e-5] [--top 15] [--profile PROF.json]
Bänder: Neigungsgrenzen --cuts (Grad, Kettenschritt k = floor(tan(θ/2)·6000)).  Für jeden Zustand (Gewichte w des LP)
werden die Minima m[k][b] = min a(p)·w über die Band-Teilklasse (Klasse k ∩ Band b) berechnet (tbnb.class_min_tied, alle
Intervalle, wie true_check) und C = cost·w.  Ein Zählvektor n (n[k][b] Quadrate der Klasse k im Band b, Σ_b n[k][b] = n_k)
ist von w abgedeckt, wenn Σ n[k][b]·m[k][b] > C·(1 + safety) (Rand absolut ausgegeben, ~ −Lücke): das ist das normierungsfreie Blattkriterium für das Kind mit
genau diesen Band-Teilklassen (Kette gewöhnlicher gebundener Neigungsteilungen).  Ausgabe: Zahl der Zählvektoren, abgedeckt
je w und zusammen, die am knappsten nicht abgedeckten.  NUMERISCH (Float-Minima; Blätter danach exakt zu zertifizieren).
"""
import os, sys, json, math, pickle, argparse, itertools, time
import numpy as np
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code'))


def comps(n, m):
    """alle Zerlegungen von n in m nichtnegative Teile"""
    if m == 1:
        yield (n,); return
    for i in range(n + 1):
        for r in comps(n - i, m - 1):
            yield (i,) + r


def minima(fam, st, classes, edges):
    import tbnb, sysbuild
    pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
    S, rob, reg = sysbuild.build_system(tbnb.G['S'], pts, rules)
    w = np.asarray(st['vertex']['w'], dtype=float)
    assert len(w) == len(S.orbits), (len(w), len(S.orbits))

    class SW: pass
    sw = SW(); sw.S = S; sw.L = tbnb.LF
    W = {o: float(w[o]) for o in range(len(w)) if w[o] > 0}
    C = float(S.cost @ w)
    fcs = []; pos = []
    for k, c in enumerate(classes):
        for b in range(len(edges) - 1):
            k0 = max(int(c['k0']), edges[b]); k1 = min(int(c['k1']), edges[b + 1])
            if k0 >= k1:
                continue
            sub = dict(c); sub['k0'] = k0; sub['k1'] = k1; sub['n'] = 1
            fcs.append(tbnb.fclass(sub, st['width'])); pos.append((k, b))
    ms = tbnb.class_mins_tied_grouped(fcs, W, 1, sw)
    m = [[None] * (len(edges) - 1) for _ in classes]
    for (k, b), v in zip(pos, ms):
        m[k][b] = float(v)
    return C, m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fam', required=True); ap.add_argument('--classes', required=True); ap.add_argument('--states', required=True)
    ap.add_argument('--cuts', default='11.8,36'); ap.add_argument('--safety', type=float, default=1e-5); ap.add_argument('--top', type=int, default=15)
    ap.add_argument('--profile', help='Klassenliste eines Profilkinds (profile_child): sein Zählvektor wird markiert')
    a = ap.parse_args()
    import tbnb
    tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + a.fam))
    classes = json.load(open(a.classes))
    cuts = [int(math.tan(math.radians(float(d)) / 2) * 6000) for d in a.cuts.split(',') if d]
    edges = [0] + cuts + [2486]
    nb = len(edges) - 1
    res = []
    for sp in a.states.split(','):
        t0 = time.time()
        st = pickle.load(open(sp, 'rb'))
        C, m = minima(a.fam, st, classes, edges)
        res.append((os.path.basename(sp), C, m))
        print('MIN %s C=%.6f  %s  (%.0f s)' % (os.path.basename(sp), C, '  '.join(
            '%s:%s' % (c.get('name'), '/'.join('-' if v is None else '%.4f' % v for v in row)) for c, row in zip(classes, m)), time.time() - t0), flush=True)
    # Zählvektoren je Klasse (nur Bänder, die die Klasse schneidet)
    per = []
    for k, c in enumerate(classes):
        bands = [b for b in range(nb) if res[0][2][k][b] is not None]
        cl = []
        for comp in comps(int(c['n']), len(bands)):
            full = [0] * nb
            for b, x in zip(bands, comp):
                full[b] = x
            cl.append(tuple(full))
        per.append(cl)
    V = 1
    for cl in per:
        V *= len(cl)
    print('Zählvektoren: %d (%s)' % (V, ' x '.join(str(len(cl)) for cl in per)), flush=True)
    # Summen je w: Σ_k s_k, s_k = Σ_b n[k][b] m[k][b]; Rand (Σ − C)/C
    marg = []
    for name, C, m in res:
        tot = np.zeros(1)
        for k, cl in enumerate(per):
            s = np.array([sum(x * (m[k][b] or 0.0) for b, x in enumerate(v)) for v in cl])
            tot = (tot[:, None] + s[None, :]).ravel()
        marg.append(tot - C * (1 + a.safety))          # absolut (Einheiten ~ Lücke, Normierungsklasse ~ 1)
    marg = np.array(marg)
    best = marg.max(axis=0)
    for (name, C, m), mg in zip(res, marg):
        print('w %-40s deckt %8d von %d (%.1f%%)' % (name, int((mg > 0).sum()), V, 100.0 * (mg > 0).mean()))
    print('zusammen: %d von %d (%.1f%%) abgedeckt' % (int((best > 0).sum()), V, 100.0 * (best > 0).mean()), flush=True)

    def vec(idx):
        out = []
        for cl in reversed(per):
            idx, r = divmod(idx, len(cl)); out.append(cl[r])
        return list(reversed(out))

    unc = np.nonzero(best <= 0)[0]
    if len(unc):
        o = unc[np.argsort(best[unc])]
        print('am schlechtesten abgedeckt:')
        for i in o[:a.top]:
            print('  %+.4f  %s' % (best[i], '  '.join('%s:%s' % (c.get('name'), '/'.join(map(str, v))) for c, v in zip(classes, vec(int(i))))))
        print('knapp nicht abgedeckt:')
        for i in o[::-1][:a.top]:
            print('  %+.4f  %s' % (best[i], '  '.join('%s:%s' % (c.get('name'), '/'.join(map(str, v))) for c, v in zip(classes, vec(int(i))))))
    if a.profile:
        pc = json.load(open(a.profile))
        want = []
        for c in classes:
            v = [0] * nb
            for y in pc:
                if str(y.get('name', '')).split('.b')[0] == c.get('name') or y.get('name') == c.get('name'):
                    for b in range(nb):
                        if edges[b] <= int(y['k0']) < edges[b + 1]:
                            v[b] += int(y['n'])
            want.append(tuple(v))
        idx = 0
        for cl, v in zip(per, want):
            idx = idx * len(cl) + cl.index(v)
        print('Profil-Zählvektor %s: Rand je w %s' % (want, ['%+.4f' % x for x in marg[:, idx]]))
    print('RESULT ' + json.dumps(dict(V=V, covered=int((best > 0).sum()), per_w=[int((mg > 0).sum()) for mg in marg])), flush=True)


if __name__ == '__main__':
    main()
