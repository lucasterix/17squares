"""Neigungs-Mischung in den harten Knoten aller offenen Wurzelbäume (F/schranke, 02.10.2026).  Nur lesend.  NUMERISCH.

usage: source env.sh; python3 tools/tilt_survey.py [--top 5] [--min_gap 0.03] [--trees 'f9_c4 r.0;...']
Befund an f9_c4 r.0 und f9_c3 r.1: In gesättigten Knoten legt die fraktionale Packung (Duale der Platzierungszeilen)
Quadrate derselben Klasse teils achsennah, teils stark geneigt.  Eine Teilung nach der Neigung dieser Klasse trennt
die Mischung.  Je Baum:
  - Knoten: die --top ausgewerteten, nicht ausgeschlossenen Knoten mit der größten Endlücke (>= --min_gap);
  - je Knoten die Klasse mit der stärksten Mischung: Masse mit Kippung < 12° (achsennah) gegen >= 20° (geneigt),
    Kippung = min(θ, 90° - θ); Mischungsmaß = min(achsennah, geneigt) in Quadraten;
  - Stillstand: Gewinn der letzten Runde;
  - bisherige Wirkung der Teilungen im Baum je Achse (t = Neigung, x/y = Lage): Median der Startverbesserung der
    Kinder (I0 minus Endlücke der Eltern) und Median des Gewinns ihrer ersten Runde.
"""
import os, sys, json, math, pickle, argparse, statistics
import numpy as np
SDIR = os.environ['S']


def lg(n):
    if n.get('gap') is not None:
        return n['gap']
    for s in reversed(n.get('steps') or []):
        if s.get('gap') is not None:
            return s['gap']
    return None


def last_state(fam, n):
    for s in reversed(n.get('steps') or []):
        p = os.path.join(SDIR, 'state', '%s_%s_%s.pkl' % (fam, n['id'], s['tag']))
        if os.path.exists(p):
            return p, s['tag']
    return None, None


def mixing(path):
    st = pickle.load(open(path, 'rb'))
    classes = st['classes']; order = st['order']; mu = np.asarray(st['vertex']['mu'])
    per = {}
    for r, (ci, p, b) in enumerate(st['placements']):
        if r < len(mu) and mu[r] > 1e-9:
            th = math.degrees(float(p[2])) % 90.0
            tilt = min(th, 90.0 - th)
            per.setdefault(order[ci], []).append((float(mu[r]), tilt))
    out = []
    for i, c in enumerate(classes):
        L = per.get(i, [])
        lo = sum(m for m, t in L if t < 12.0); hi = sum(m for m, t in L if t >= 20.0); mid = sum(m for m, t in L if 12.0 <= t < 20.0)
        out.append(dict(name=c.get('name'), n=c['n'], lo=round(lo, 3), mid=round(mid, 3), hi=round(hi, 3), mix=round(min(lo, hi), 3),
                        k0=c['k0'], k1=c['k1']))
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--top', type=int, default=5); ap.add_argument('--min_gap', type=float, default=0.03)
    ap.add_argument('--trees', default='')
    a = ap.parse_args()
    if a.trees:
        keys = [k.strip() for k in a.trees.split(';') if k.strip()]
    else:
        keys = sorted(json.load(open(os.path.join(SDIR, 'data', 'root_trees.json'))))
    for key in keys:
        fam, rid = key.split()
        p = os.path.join(SDIR, 'state', 'tree_%s_%s.json' % (fam, rid))
        if not os.path.exists(p):
            print('%s: kein Baum' % key); continue
        N = json.load(open(p))['nodes']
        nopen = sum(1 for n in N.values() if n['status'] in ('pending', 'running', 'error', 'open_budget', 'residual'))
        # bisherige Wirkung der Teilungen je Achse
        eff = {}
        for n in N.values():
            par = N.get(n.get('parent'))
            while par is not None and par.get('why') == 'quadrant':
                par = N.get(par.get('parent'))
            if par is None or par['status'] != 'split' or not par.get('split') or lg(par) is None:
                continue
            st = [s for s in (n.get('steps') or []) if s.get('gap') is not None]
            if not st:
                continue
            ax = par['split'][1]
            e = eff.setdefault(ax, dict(start=[], r1=[]))
            g0 = st[0]['gap']
            if abs(g0) < 1e-6 and len(st) > 1 and st[1]['tag'] == 'N0':
                continue                     # entartet: Normierung gewechselt, nicht vergleichbar
            e['start'].append(g0 - lg(par))
            prs = [s for s in st if s['tag'].startswith('PR')]
            if prs:
                prev = st[[s['tag'] for s in st].index(prs[0]['tag']) - 1]['gap']
                e['r1'].append(prev - prs[0]['gap'])
        effs = '  '.join('%s: n=%d Start %+.4f, 1. Runde %.4f' % (ax, len(v['start']), statistics.median(v['start']),
                                                                  statistics.median(v['r1']) if v['r1'] else float('nan'))
                         for ax, v in sorted(eff.items()) if v['start'])
        cands = [n for n in N.values() if n['status'] != 'excluded' and lg(n) is not None and lg(n) >= a.min_gap and n.get('steps')]
        cands.sort(key=lambda n: -lg(n))
        print('=' * 110)
        print('%s: %d Knoten, %d offen.  Wirkung bisheriger Teilungen (Median): %s' % (key, len(N), nopen, effs or '-'))
        for n in cands[:a.top]:
            path, tag = last_state(fam, n)
            if path is None:
                continue
            try:
                mx = mixing(path)
            except Exception as e:
                print('  %s: Zustand nicht lesbar (%r)' % (n['id'], e)); continue
            st = [s for s in n['steps'] if s.get('gap') is not None]
            gain = (st[-2]['gap'] - st[-1]['gap']) if len(st) >= 2 and st[-1]['tag'].startswith('PR') else None
            best = max(mx, key=lambda c: c['mix'])
            spl = n.get('split')
            done = ' (bereits nach Neigung dieser Klasse geteilt)' if spl and spl[1] == 't' and \
                n['classes'][spl[0]].get('name') == best['name'] else (' (geteilt: %s %s)' % (n['classes'][spl[0]].get('name'), spl[1]) if spl else '')
            print('  %-30s %-8s Lücke %+.4f (%s, %d Runden, letzter Gewinn %s)' % (n['id'], n['status'], lg(n), tag,
                  sum(1 for s in st if s['tag'].startswith('PR')), ('%.4f' % gain) if gain is not None else '-'))
            print('      stärkste Mischung: %-14s n=%d  achsennah %.2f | 12-20° %.2f | geneigt %.2f  -> Maß %.2f%s' % (
                best['name'], best['n'], best['lo'], best['mid'], best['hi'], best['mix'], done))
            others = sorted((c for c in mx if c is not best and c['mix'] >= 0.3), key=lambda c: -c['mix'])[:3]
            if others:
                print('      weitere: ' + '; '.join('%s n=%d Maß %.2f' % (c['name'], c['n'], c['mix']) for c in others))


if __name__ == '__main__':
    main()
