"""Probe 'andere Normierung' für gestockte Knoten (F/schranke, 02.10.2026).  NUMERISCH.

usage: source env.sh; python3 tools/norm_probe.py FAM NID [NID ...] [--par 3] [--out tmp/np]
Ansatz 2 gegen die Mischung der Wandquadrate: Das LP beschränkt bisher die Anzahl der Normierungsklasse (meist mid).
Dieselben Spalten und Zeilen (letzter Zustand des Knotens) werden mit jeder anderen Klasse als Normierung gelöst
(tools/renorm.py --target, Ausgabe nach --out, nicht nach state/).  Ein Ausschluss unter irgendeiner Normierung ist
gültig: das Blattzertifikat ist normierungsfrei (Summe n_k Gamma_k > Budget aus den Gewichten), wie bei SAT_FIX.
Eckklassen werden übersprungen, wenn die Eckenzahl 4 ist (immer gesättigt).  Ergebnis je Knoten und Klasse: Zeile
'NORM {...}' mit Lücke (M - n der Zielklasse) und Status.
"""
import os, sys, json, glob, subprocess, argparse, pickle
from concurrent.futures import ThreadPoolExecutor
SDIR = os.environ['S']; PY = os.environ['PY']


def last_state(fam, nid):
    t = None
    for p in glob.glob(os.path.join(SDIR, 'state', 'tree_%s_r.*.json' % fam)):
        d = json.load(open(p))
        if nid in d['nodes']:
            t = d; break
    if t is None:
        return None
    for s in reversed(t['nodes'][nid].get('steps') or []):
        p = os.path.join(SDIR, 'state', '%s_%s_%s.pkl' % (fam, nid, s['tag']))
        if os.path.exists(p):
            return p
    return None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('fam'); ap.add_argument('nids', nargs='+')
    ap.add_argument('--par', type=int, default=3); ap.add_argument('--out', default=os.path.join(SDIR, 'tmp', 'np'))
    a = ap.parse_args()
    jobs = []
    for nid in a.nids:
        sp = last_state(a.fam, nid)
        if sp is None:
            print('NORM ' + json.dumps(dict(id=nid, err='kein Zustand'))); continue
        st = pickle.load(open(sp, 'rb'))
        classes, order = st['classes'], st['order']
        corner4 = sum(c['n'] for c in classes if str(c.get('name', '')).startswith('corner')) >= 4
        for j in range(1, len(order)):
            c = classes[order[j]]
            if c['n'] < 1 or (corner4 and str(c.get('name', '')).startswith('corner')):
                continue
            jobs.append((nid, sp, c.get('name'), classes[order[0]].get('name'), float(st['vertex']['M']) - int(classes[order[0]]['n'])))

    def run(j):
        nid, sp, tgt, cls0, gap0 = j
        od = os.path.join(a.out, '%s_%s' % (nid, tgt)); os.makedirs(od, exist_ok=True)
        log = os.path.join(od, 'renorm.log')
        env = dict(os.environ, NODE_INIT_OUTDIR=od)
        with open(log, 'w') as lf:
            subprocess.run(['nice', '-n', '5', '/usr/bin/time', '-v', PY, 'tools/renorm.py', sp, '--target', tgt, '--rss_gb', '8'],
                           stdout=lf, stderr=subprocess.STDOUT, cwd=SDIR, env=env)
        r = None
        for line in open(log):
            if line.startswith('RESULT '):
                r = json.loads(line[7:])
        info = (r or {}).get('renorm') or {}
        at = (info.get('attempts') or [{}])[-1]
        return dict(id=nid, cls0=cls0, gap0=round(gap0, 4), target=tgt, need=at.get('need'), gap=at.get('gap'), status=at.get('status'),
                    used=info.get('used'), cpu=(r or {}).get('cpu'))

    with ThreadPoolExecutor(a.par) as ex:
        for res in ex.map(run, jobs):
            print('NORM ' + json.dumps(res), flush=True)


if __name__ == '__main__':
    main()
