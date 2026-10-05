"""Teilungsprobe für einen Knoten: welche gebundene Teilung senkt die Lücke der Kinder am stärksten? (F/schranke, 02.10.2026)

usage: source env.sh; python3 tools/split_probe.py --fam FAM --id NID --state STATE.pkl --classes NODE.json
                                                  --cands '[[i,"t"],[i,"x"],...]' [--par 4] [--out DIR]
Je Kandidat (Klasse i, Achse x|y|t) wird der Schnitt wie in tbnb.choose_split_tied gelegt (gewichteter Median der
fraktionalen Packung dieser Klasse, auf das mittlere Viertel des zulässigen Bereichs begrenzt).  Die Kinder erzeugt
node_ops children_split (tbnb.split_children_tied, leere Klassen und Quadrant-Reduktion wie im Baum).  Für jedes
auszuwertende Kind läuft node_init (--warm support, --from STATE) mit Ausgabe nach --out (nicht nach state/: nichts
gerät in Bäume oder Zertifikate).  Ergebnis je Kandidat: Kinderzahl, leere Kinder, Lücken (I0) und CPU; Zeilen
'PROBE {...}' und Datei OUT/probe_<NID>.jsonl.  NUMERISCH (Float-LP).
"""
import os, sys, json, math, time, pickle, argparse, subprocess
from concurrent.futures import ThreadPoolExecutor
SDIR = os.environ['S']; PY = os.environ['PY']
sys.path.insert(0, os.path.join(SDIR, 'code'))


def median_cut(c, pts, dim):
    """zweite Hälfte von tbnb.choose_split_tied für gegebene Klasse und Achse"""
    import tbnb
    from tbnb import legal_range, rational_cut, tilt_index
    tot = sum(m for m, p in pts)
    if dim == 't':
        k0, k1 = c['k0'], c['k1']
        lo = k0 + max(1, int(0.25 * (k1 - k0))); hi = k1 - max(1, int(0.25 * (k1 - k0)))
        cut = (k0 + k1) // 2
        if tot > 1e-9:
            ks = sorted((tilt_index(p[2]), m) for m, p in pts); acc = 0
            for k, m in ks:
                acc += m
                if acc >= tot / 2:
                    cut = k; break
        return int(min(max(cut, lo), hi))
    flo, fhi = legal_range(c, dim)
    target = (flo + fhi) / 2
    if tot > 1e-9:
        vals = sorted(((p[0] if dim == 'x' else p[1]), m) for m, p in pts); acc = 0
        for v, m in vals:
            acc += m
            if acc >= tot / 2:
                target = v; break
    a = flo + (fhi - flo) / 4; b = fhi - (fhi - flo) / 4
    target = min(max(target, a), b)
    return str(rational_cut(c, dim, target, 512))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fam', required=True); ap.add_argument('--id', required=True); ap.add_argument('--state', required=True)
    ap.add_argument('--classes', required=True); ap.add_argument('--cands', required=True)
    ap.add_argument('--par', type=int, default=4); ap.add_argument('--out', default=os.path.join(SDIR, 'tmp', 'sb'))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    import tbnb
    tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + a.fam))
    classes = json.load(open(a.classes))
    st = pickle.load(open(a.state, 'rb'))
    mu = st['vertex']['mu']; order = st['order']
    frac = [[] for _ in st['classes']]
    for r_, (ci, p, b) in enumerate(st['placements']):
        if r_ < len(mu) and mu[r_] > 1e-7:
            frac[order[ci]].append((float(mu[r_]), p))
    # Klassen des Zustands = Klassen des Knotens (gleiche Reihenfolge)
    assert [c['n'] for c in st['classes']] == [c['n'] for c in classes]
    jobs = []
    for ci, cand in enumerate(json.loads(a.cands)):
        i, dim = cand[0], cand[1]
        # fester Schnitt (seit 02.10. 19:45): [i, 't', k] mit Kettenschritt k bzw. [i, 'x'|'y', 'p/q']; sonst Median
        cut = cand[2] if len(cand) > 2 else median_cut(classes[i], frac[i], dim)
        spl = [i, dim, cut]
        cf = os.path.join(a.out, '%s_%s.cls.json' % (a.fam, a.id)); json.dump(classes, open(cf, 'w'))
        r = subprocess.run([PY, 'tools/node_ops.py', 'children_split', '--fam', a.fam, '--id', '%s.p%d' % (a.id, ci), '--classes', cf,
                            '--split', json.dumps(spl)], capture_output=True, text=True, cwd=SDIR)
        ch = json.loads(r.stdout.strip().splitlines()[-1])
        kids = []
        for c in ch['children']:
            x = c
            while x.get('kind') == 'reduce':
                x = x['child']
            kids.append(x)
        jobs.append(dict(cand=ci, split=spl, name=classes[i].get('name'), kids=kids))
    tasks = []
    for j in jobs:
        for x in j['kids']:
            if x['kind'] == 'eval':
                tasks.append((j['cand'], x))

    def run(t):
        cand, x = t
        cf = os.path.join(a.out, '%s_%s.cls.json' % (a.fam, x['id'])); json.dump(x['classes'], open(cf, 'w'))
        log = os.path.join(a.out, 'child_%s_%s_I0.log' % (a.fam, x['id']))
        env = dict(os.environ, NODE_INIT_OUTDIR=a.out)
        t0 = time.time()
        with open(log, 'w') as lf:
            subprocess.run(['nice', '-n', '5', '/usr/bin/time', '-v', PY, 'tools/node_init.py', '--fam', a.fam, '--id', x['id'], '--classes', cf,
                            '--from', a.state, '--warm', 'support', '--rss_gb', '8'], stdout=lf, stderr=subprocess.STDOUT, cwd=SDIR, env=env)
        rec = None
        for line in open(log):
            if line.startswith('RESULT '):
                rec = json.loads(line[7:])
        return cand, x['id'], rec, time.time() - t0

    res = {}
    with ThreadPoolExecutor(a.par) as ex:
        for cand, nid, rec, wall in ex.map(run, tasks):
            res.setdefault(cand, []).append((nid, rec, wall))
    with open(os.path.join(a.out, 'probe_%s.jsonl' % a.id), 'a') as fh:
        for j in jobs:
            rs = res.get(j['cand'], [])
            gaps = [r['gap'] for _, r, _ in rs if r]
            out = dict(cand=j['cand'], cls=j['name'], split=j['split'], children=len(j['kids']),
                       empty=sum(1 for x in j['kids'] if x['kind'] == 'empty'),
                       evaluated=len(rs), excluded=sum(1 for _, r, _ in rs if r and r.get('status') == 'excluded'),
                       gaps=[round(g, 4) for g in gaps], max_gap=round(max(gaps), 4) if gaps else None,
                       mean_gap=round(sum(gaps) / len(gaps), 4) if gaps else None,
                       cpu=round(sum((r or {}).get('cpu', 0) for _, r, _ in rs), 1))
            print('PROBE ' + json.dumps(out), flush=True)
            fh.write(json.dumps(out) + '\n')


if __name__ == '__main__':
    main()
