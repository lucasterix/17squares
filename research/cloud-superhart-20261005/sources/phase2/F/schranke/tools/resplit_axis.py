"""Wirkungslose Achsenschnitte zurücknehmen (F/schranke, 04.10.2026, 23:35; Übernahme).

usage: source <FTDIR>/env.sh; python3 tools/resplit_axis.py FAM RID NID [NID ...] [--dry]
Nur bei angehaltenem Treiber (die Baumsperre state/tree_<FAM>_<RID>.lock wird genommen, sonst Abbruch).
Jeder genannte Knoten muss eine x/y-Teilung an der Spiegelachse eines symmetrischen Stücks tragen (Bereich [lo, hi] mit
lo + hi = T, Schnitt bei T/2).  Bei gebundenen Klassen enthält dort jedes Kind alle Packungen des Knotens (D4-Spiegelbild),
die Kinder sind Kopien.  Für jeden Knoten: alle Nachfahren aus dem Baum entfernen (auch schon bewertete; ihre Zustände
bleiben auf der Platte), Knoten auf 'pending' setzen (Schritte und Zustände bleiben; der Treiber teilt mit
tools/node_ops.py neu, seit 23:30 ohne Achsenschnitte).  Die alte Teilung steht in node['resplit'].  Der Baum wird atomar
geschrieben, eine Sicherung liegt daneben.  Ausgabe: entfernte Knoten (für das Beenden ihrer laufenden Schritte).
"""
import os, sys, json, time, fcntl, shutil, argparse
from fractions import Fraction as F
SDIR = os.environ['S']
T = 4.6755300936045510


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('fam'); ap.add_argument('rid'); ap.add_argument('nids', nargs='+')
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    os.chdir(SDIR)
    lockf = open('state/tree_%s_%s.lock' % (a.fam, a.rid), 'w')
    try:
        fcntl.flock(lockf, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print('Treiber läuft noch (Baumsperre gehalten) - abgebrochen'); sys.exit(2)
    p = 'state/tree_%s_%s.json' % (a.fam, a.rid)
    t = json.load(open(p)); N = t['nodes']
    kids = {}
    for nid, n in N.items():
        kids.setdefault(n.get('parent'), []).append(nid)

    def desc(nid):
        out = []; st = list(kids.get(nid, []))
        while st:
            x = st.pop(); out.append(x); st += kids.get(x, [])
        return out
    removed = []
    for nid in a.nids:
        n = N[nid]; spl = n.get('split')
        assert n['status'] == 'split' and spl and spl[1] in ('x', 'y'), (nid, n['status'], spl)
        x0, x1, y0, y1 = (float(F(v)) for v in n['classes'][spl[0]]['box'])
        lo, hi = (x0, x1) if spl[1] == 'x' else (y0, y1)
        assert abs(lo + hi - T) < 1e-3 and abs(float(F(spl[2])) - T / 2) < 2e-3, (nid, spl, lo, hi)
        d = desc(nid)
        print('%s: Achsenschnitt %s (%s), %d Nachfahren entfernen%s' % (nid, spl, n.get('why'), len(d), ' (dry)' if a.dry else ''))
        if a.dry:
            continue
        for x in d:
            N.pop(x, None)
        removed += d
        # 23:50: Dateien der entfernten Nachfahren wegräumen (neue Kinder bekommen dieselben Kennungen; sonst übernimmt der
        # Treiber deren alte Zustände, Fehler 23:35 an f9_c4 r.0.5.3.0.0); wie tools/reset_subtree.py
        import glob, shutil as _sh
        stamp = time.strftime('%H%M%S')
        for f in glob.glob('state/%s_%s.*_*.pkl' % (a.fam, nid)) + glob.glob('state/cls_%s_%s.*.json' % (a.fam, nid)) + glob.glob('logs/*_%s_%s.*' % (a.fam, nid)):
            dst = os.path.join('state' if f.startswith('state/') else 'logs', 'stale_' + stamp); os.makedirs(dst, exist_ok=True)
            _sh.move(f, os.path.join(dst, os.path.basename(f)))
        n['resplit'] = dict(old_split=spl, old_why=n.get('why'), removed=len(d), reason='Achsenschnitt eines symmetrischen Stücks',
                            t=time.strftime('%Y-%m-%dT%H:%M:%S%z'))
        for k in ('split', 'why', 'children', 'norm_key'):
            n.pop(k, None)
        n['status'] = 'pending'
    if a.dry:
        return
    shutil.copy(p, p + '.vor_resplit_axis_%s' % time.strftime('%H%M%S'))
    tmp = p + '.tmp'
    json.dump(t, open(tmp, 'w'), indent=0, default=str)
    os.replace(tmp, p)
    print('ENTFERNT ' + ' '.join(sorted(removed)))


if __name__ == '__main__':
    main()
