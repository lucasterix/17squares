"""Wirkung der Band-Zerlegung in den Bäumen (F/schranke, 02.10.2026).  Nur lesend.  NUMERISCH.

usage: python3 tools/band_effect.py [--since 'YYYY-mm-ddTHH:MM']
Je Baum und Teilungsgrund (tilt = Bandregel, median, annulus, ...): Zahl der Teilungen, Kinder, davon ausgewertet,
ausgeschlossen (sofort bzw. nach Runden), Median der Startverbesserung (I0/N0 minus Endlücke der Eltern; entartete
I0 mit N0 über die N0-Lücke) und der Endlücke der ausgewerteten, nicht ausgeschlossenen Kinder.
"""
import os, sys, json, glob, statistics, argparse
from collections import defaultdict
SDIR = os.environ.get('S', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def lg(n):
    if n.get('gap') is not None:
        return n['gap']
    for s in reversed(n.get('steps') or []):
        if s.get('gap') is not None:
            return s['gap']
    return None


def start_gap(n):
    st = [s for s in (n.get('steps') or []) if s.get('gap') is not None]
    if not st:
        return None
    if abs(st[0]['gap']) < 1e-6 and len(st) > 1 and st[1]['tag'] == 'N0':
        return st[1]['gap']
    return st[0]['gap']


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--since', default='')
    a = ap.parse_args()
    cfg = json.load(open(os.path.join(SDIR, 'data', 'root_trees.json')))
    tot = defaultdict(lambda: defaultdict(list))
    for key in sorted(cfg):
        fam, rid = key.split()
        p = os.path.join(SDIR, 'state', 'tree_%s_%s.json' % (fam, rid))
        if not os.path.exists(p):
            continue
        N = json.load(open(p))['nodes']
        per = defaultdict(lambda: dict(splits=0, kids=0, evald=0, excl=0, excl0=0, start=[], fin=[]))
        for n in N.values():
            if n['status'] != 'split' or n.get('why') in (None, 'quadrant'):
                continue
            why = n['why']; d = per[why]; d['splits'] += 1
            gp = lg(n)
            for c in n.get('children') or []:
                k = N.get(c)
                while k is not None and k.get('why') == 'quadrant' and k.get('children'):
                    k = N.get(k['children'][0])
                if k is None:
                    continue
                d['kids'] += 1
                if k['status'] in ('empty',):
                    d['excl'] += 1; d['excl0'] += 1; continue
                sg = start_gap(k)
                if sg is None:
                    continue
                d['evald'] += 1
                if k['status'] in ('excluded', 'excluded_semiburns_tied'):
                    d['excl'] += 1
                    if len([s for s in k.get('steps') or [] if s['tag'].startswith('PR')]) == 0:
                        d['excl0'] += 1
                elif lg(k) is not None:
                    d['fin'].append(lg(k))
                if gp is not None:
                    d['start'].append(sg - gp)
        for why, d in per.items():
            for x in ('splits', 'kids', 'evald', 'excl', 'excl0'):
                tot[why][x].append(d[x])
            tot[why]['start'] += d['start']; tot[why]['fin'] += d['fin']
        line = '  '.join('%s: %d T., %d Ki., %d bew., %d zu (%d sofort), Start %s' % (
            why, d['splits'], d['kids'], d['evald'], d['excl'], d['excl0'],
            ('%+.4f' % statistics.median(d['start'])) if d['start'] else '-') for why, d in sorted(per.items()) if why in ('tilt', 'median'))
        print('%-12s %s' % (key, line))
    print('Summe:')
    for why, d in sorted(tot.items()):
        ev = sum(d['evald']); ex = sum(d['excl'])
        print('  %-11s Teilungen %4d  Kinder %5d  bewertet %5d  zu %5d (%.0f%% der bewerteten+leeren)  Start Median %s  offene Endlücke Median %s' % (
            why, sum(d['splits']), sum(d['kids']), ev, ex, 100.0 * ex / max(1, ev + sum(d['excl0'])),
            ('%+.4f' % statistics.median(d['start'])) if d['start'] else '-', ('%+.4f' % statistics.median(d['fin'])) if d['fin'] else '-'))


if __name__ == '__main__':
    main()
