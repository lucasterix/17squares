"""Einzelanalyse eines Wurzelbaums (F/schranke, 02.10.2026).  Nur lesend auf state/tree_<FAM>_<RID>.json.

usage: python3 tools/tree_analyze.py FAM RID [--open 40]
Ausgabe: Status je Tiefe, Teilungsgründe, Lücken je Tiefe (nach dem letzten LP-Schritt), Wirkung der Teilungen
(Lücke Kind gegen Eltern), offene Knoten je Teilbaum der Wurzel, die offenen Knoten mit Vorfahrenkette (Lücken) und
die Klassenboxen, die sich gegenüber der Wurzel am stärksten verkleinert haben.  Alles NUMERISCH (Float-LP-Werte).
"""
import os, sys, json, argparse
from fractions import Fraction as F
from collections import Counter, defaultdict

OPEN = ('pending', 'running', 'error', 'open_budget', 'residual')
LEAF = ('excluded', 'empty', 'excluded_semiburns_tied')


def last_gap(n):
    if n.get('gap') is not None:
        return n['gap']
    st = n.get('steps') or []
    for s in reversed(st):
        if s.get('gap') is not None:
            return s['gap']
    return None


def first_gap(n):
    st = n.get('steps') or []
    return st[0].get('gap') if st else None


def chain(N, nid):
    out = []
    while nid in N:
        out.append(N[nid]); nid = N[nid].get('parent')
    return out[::-1]


def boxsize(c):
    x0, x1, y0, y1 = (F(str(v)) for v in c['box'])
    return float(x1 - x0), float(y1 - y0), int(c['k1']) - int(c['k0'])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('fam'); ap.add_argument('rid'); ap.add_argument('--open', type=int, default=40)
    ap.add_argument('--state', default='state')
    a = ap.parse_args()
    t = json.load(open(os.path.join(a.state, 'tree_%s_%s.json' % (a.fam, a.rid))))
    N = t['nodes']
    print('Baum %s %s auf %s: %d Knoten, CPU (Treiberbuchhaltung) %.1f h' % (a.fam, a.rid, t.get('host'), len(N), t.get('cpu_s', 0) / 3600))
    st = Counter(n['status'] for n in N.values())
    print('Status:', dict(st))
    # je Tiefe
    byd = defaultdict(Counter)
    for n in N.values():
        byd[n['depth']][n['status']] += 1
    print('\nTiefe  ' + '  '.join('%-9s' % s for s in ('split', 'excluded', 'empty', 'open')))
    for d in sorted(byd):
        c = byd[d]
        print('%5d  %-9d  %-9d  %-9d  %-9d' % (d, c['split'], c['excluded'] + c['excluded_semiburns_tied'], c['empty'], sum(c[s] for s in OPEN)))
    print('\nTeilungsgründe:', dict(Counter(n.get('why') for n in N.values() if n['status'] == 'split')))
    sp = Counter()
    for n in N.values():
        if n['status'] == 'split' and n.get('split'):
            s = n['split']
            sp[(s[0], s[1])] += 1
    print('Teilungen (Klasse, Achse):', dict(sp))
    # Lücken je Tiefe
    print('\nLücke nach letztem LP-Schritt je Tiefe (ausgewertete Knoten): min / median / max, Anteil < 0')
    gd = defaultdict(list)
    for n in N.values():
        g = last_gap(n)
        if g is not None:
            gd[n['depth']].append(g)
    for d in sorted(gd):
        v = sorted(gd[d])
        print('  Tiefe %2d: n=%3d  %+.4f / %+.4f / %+.4f  ausgeschlossen %d' % (d, len(v), v[0], v[len(v) // 2], v[-1], sum(1 for x in v if x < 0)))
    # Wirkung der Teilungen
    print('\nWirkung der Teilungen: Startlücke der Kinder (I0) minus Endlücke der Eltern; je Grund')
    eff = defaultdict(list)
    for n in N.values():
        p = N.get(n.get('parent'))
        if not p or p['status'] != 'split':
            continue
        g0 = first_gap(n); gp = last_gap(p)
        if g0 is not None and gp is not None:
            eff[p.get('why')].append(g0 - gp)
    for w, v in eff.items():
        v = sorted(v)
        print('  %-11s n=%3d  min %+.4f  median %+.4f  max %+.4f   (negativ = Kind besser)' % (w, len(v), v[0], v[len(v) // 2], v[-1]))
    # offene Knoten je Teilbaum
    top = Counter(); topc = Counter()
    for n in N.values():
        parts = n['id'].split('.')
        k = '.'.join(parts[:3]) if len(parts) >= 3 else n['id']
        if n['status'] in OPEN:
            top[k] += 1
        elif n['status'] in LEAF:
            topc[k] += 1
    print('\nTeilbäume der Wurzel: offen / Blätter zu')
    for k in sorted(set(top) | set(topc)):
        print('  %-10s %4d / %4d' % (k, top[k], topc[k]))
    # offene Knoten
    op = sorted((n for n in N.values() if n['status'] in OPEN), key=lambda n: (-n['depth'], n['id']))
    print('\nOffene Knoten (tiefste zuerst, höchstens %d): Status, Kette der Endlücken der Vorfahren' % a.open)
    root = N[a.rid]
    for n in op[:a.open]:
        ch = chain(N, n['id'])
        gs = ' '.join('%+.3f' % last_gap(x) if last_gap(x) is not None else '  ?  ' for x in ch[:-1])
        why = ' '.join((x.get('why') or '?')[:3] for x in ch[:-1])
        print('  %-40s d%-2d %-8s eigene %s\n      Lücken %s\n      Gründe %s' % (
            n['id'], n['depth'], n['status'], ('%+.4f' % last_gap(n)) if last_gap(n) is not None else '-', gs, why))
    # Klassenverkleinerung: offene Knoten gegen Wurzel
    print('\nKlassenboxen offener Knoten (Breite x, Breite y, Winkelintervall in Kettenschritten) gegen Wurzel:')
    rb = [boxsize(c) for c in root['classes']]
    print('  Wurzel: ' + '; '.join('%s n%d %.3fx%.3f k%d' % (c['name'], c['n'], *b) for c, b in zip(root['classes'], rb)))
    for n in op[:min(a.open, 12)]:
        print('  %-40s ' % n['id'] + '; '.join('%s n%d %.3fx%.3f k%d' % (c.get('name', '?'), c['n'], *boxsize(c)) for c in n['classes']))


if __name__ == '__main__':
    main()
