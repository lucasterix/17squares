"""Teilbaum zurücksetzen und veraltete Dateien wegräumen (F/schranke, 04.10.2026, 23:45; Übernahme).

usage: source <FTDIR>/env.sh; python3 tools/reset_subtree.py FAM RID NID [NID ...] [--dry]
Nur bei angehaltenem Treiber (Baumsperre).  Für jeden Knoten: alle Nachfahren aus dem Baum entfernen, den Knoten auf
'pending' setzen (seine eigenen Schritte und Zustände bleiben; der Treiber teilt neu).  Dazu werden ALLE Dateien der
Nachfahren-Kennungen (state/<FAM>_<NID>.*_*.pkl, state/cls_<FAM>_<NID>.*.json, logs/*_<FAM>_<NID>.*) nach
state/stale_<Zeit>/ bzw. logs/stale_<Zeit>/ verschoben.  Grund: neue Kinder bekommen dieselben Kennungen
(<NID>.0, <NID>.1, ...); der Treiber übernimmt vorhandene Zustände ungeprüft (Fehler in tools/resplit_axis.py 23:35:
r.0.5.3.0.0 übernahm den I0-Zustand des alten, anders geteilten Kindes).  Baum atomar, Sicherung daneben.
"""
import os, sys, json, time, fcntl, shutil, argparse, glob
SDIR = os.environ['S']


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
    stamp = time.strftime('%H%M%S')
    sd = os.path.join('state', 'stale_' + stamp); ld = os.path.join('logs', 'stale_' + stamp)
    moved = 0
    for nid in a.nids:
        n = N[nid]
        d = [k for k in N if k.startswith(nid + '.')]
        files = glob.glob('state/%s_%s.*_*.pkl' % (a.fam, nid)) + glob.glob('state/cls_%s_%s.*.json' % (a.fam, nid)) + \
            glob.glob('logs/*_%s_%s.*' % (a.fam, nid))
        print('%s: %d Nachfahren entfernen, %d Dateien wegräumen%s' % (nid, len(d), len(files), ' (dry)' if a.dry else ''))
        if a.dry:
            continue
        for x in d:
            N.pop(x, None)
        for f in files:
            dst = sd if f.startswith('state/') else ld
            os.makedirs(dst, exist_ok=True)
            shutil.move(f, os.path.join(dst, os.path.basename(f))); moved += 1
        n['reset'] = dict(old_split=n.get('split'), old_why=n.get('why'), removed=len(d), files=len(files), t=time.strftime('%Y-%m-%dT%H:%M:%S%z'))
        for k in ('split', 'why', 'children', 'norm_key'):
            n.pop(k, None)
        n['status'] = 'pending'
    if a.dry:
        return
    shutil.copy(p, p + '.vor_reset_%s' % stamp)
    tmp = p + '.tmp'
    json.dump(t, open(tmp, 'w'), indent=0, default=str)
    os.replace(tmp, p)
    print('verschoben: %d Dateien nach %s / %s' % (moved, sd, ld))


if __name__ == '__main__':
    main()
