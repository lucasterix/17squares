"""Teilungen ohne bewertete Kinder zurücknehmen, damit der Treiber sie neu (mit --tilt_first) teilt (F/schranke, 02.10.2026).

usage: source env.sh; python3 tools/resplit.py FAM RID [--mix 1.0] [--dry]
Nur bei angehaltenem Treiber (die Baumsperre state/tree_<FAM>_<RID>.lock wird genommen, sonst Abbruch).
Kandidaten wie tools/resplit_candidates.py, Gruppe 2: Knoten mit Median-Teilung, deren Kinder (durch Quadrant-Reduktionen
hindurch) alle unbewertet sind (pending, ohne Schritte), deren fraktionale Packung eine Klasse mit Mischung >= --mix trägt
und deren bisherige Teilung nicht schon die Neigung dieser Klasse war.  Für jeden: alle Nachfahren aus dem Baum entfernen,
Knoten auf 'pending' setzen (Schritte und Zustände bleiben; der Treiber nutzt vorhandene Zustände und teilt neu).
Die alte Teilung steht in node['resplit'].  Der Baum wird atomar geschrieben, eine Sicherung liegt daneben.
"""
import os, sys, json, time, fcntl, shutil, argparse
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'tools'))
from resplit_candidates import best_mix, state_of


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('fam'); ap.add_argument('rid'); ap.add_argument('--mix', type=float, default=1.0)
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    os.chdir(SDIR)
    lockf = open('state/tree_%s_%s.lock' % (a.fam, a.rid), 'w')
    try:
        fcntl.flock(lockf, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print('Treiber läuft noch (Baumsperre gehalten) - abgebrochen'); return
    p = 'state/tree_%s_%s.json' % (a.fam, a.rid)
    t = json.load(open(p)); N = t['nodes']
    kids = {}
    for nid, n in N.items():
        kids.setdefault(n.get('parent'), []).append(nid)

    def flat(nid):
        k = N[nid]
        while k.get('why') == 'quadrant' and k.get('children') and k['children'][0] in N:
            k = N[k['children'][0]]
        return k

    def desc(nid):
        out = []; st = list(kids.get(nid, []))
        while st:
            x = st.pop(); out.append(x); st += kids.get(x, [])
        return out
    todo = []
    for nid, n in list(N.items()):
        if n['status'] != 'split' or n.get('why') != 'median' or not n.get('children'):
            continue
        fl = [flat(c) for c in n['children'] if c in N]
        if not all(k['status'] == 'pending' and not k.get('steps') for k in fl):
            continue
        sp = state_of(a.fam, n)
        if not sp:
            continue
        name, mix = best_mix(sp)
        spl = n['split']
        if mix < a.mix or (spl[1] == 't' and n['classes'][spl[0]].get('name') == name):
            continue
        todo.append((nid, name, mix, spl))
    print('%s %s: %d Teilungen zurücknehmen' % (a.fam, a.rid, len(todo)))
    if a.dry or not todo:
        for x in todo:
            print('  %s  Mischung %s %.2f  bisher %s' % x)
        return
    shutil.copy(p, p + '.vor_resplit_%s' % time.strftime('%H%M%S'))
    for nid, name, mix, spl in todo:
        d = desc(nid)
        for x in d:
            N.pop(x, None)
        n = N[nid]
        n['resplit'] = dict(old_split=spl, old_why=n.get('why'), removed=len(d), mix_class=name, mix=round(mix, 3),
                            t=time.strftime('%Y-%m-%dT%H:%M:%S%z'))
        for k in ('split', 'why', 'children', 'norm_key'):
            n.pop(k, None)
        n['status'] = 'pending'
        print('  %s: %d unbewertete Nachfahren entfernt (bisher %s), Mischung %s %.2f' % (nid, len(d), spl, name, mix))
    tmp = p + '.tmp'
    json.dump(t, open(tmp, 'w'), indent=0, default=str)
    os.replace(tmp, p)


if __name__ == '__main__':
    main()
