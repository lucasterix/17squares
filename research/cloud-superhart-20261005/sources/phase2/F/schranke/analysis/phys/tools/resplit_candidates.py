"""Kandidaten für eine Neigungsteilung in den offenen Wurzelbäumen (F/schranke, 02.10.2026).  Nur lesend.  NUMERISCH.

usage: source env.sh; python3 tools/resplit_candidates.py [--mix 1.0]
Gruppe 2 'neu teilen': geteilte Knoten (Median, Achse x/y oder Neigung einer anderen Klasse), deren Kinder alle noch
          unbewertet sind (pending, ohne LP-Zustand) und deren fraktionale Packung eine Klasse mit Mischung >= --mix trägt;
          die alte Teilung kann ohne Verlust zurückgenommen und durch die Neigungsteilung ersetzt werden.
Gruppe 3 'Runden abbrechen': Knoten in Rundenfolgen (running) mit Lücke >= 0,05, Gewinn der letzten Runde < 0,004 und
          Mischung >= --mix.
Mischung einer Klasse: min(Masse mit Kippung < 12°, Masse mit Kippung >= 20°) der fraktionalen Packung des letzten Zustands.
"""
import os, sys, json, math, pickle, argparse
import numpy as np
SDIR = os.environ['S']


def lg(n):
    if n.get('gap') is not None:
        return n['gap']
    for s in reversed(n.get('steps') or []):
        if s.get('gap') is not None:
            return s['gap']
    return None


def state_of(fam, n):
    for s in reversed(n.get('steps') or []):
        p = os.path.join(SDIR, 'state', '%s_%s_%s.pkl' % (fam, n['id'], s['tag']))
        if os.path.exists(p):
            return p
    return None


def best_mix(path):
    st = pickle.load(open(path, 'rb'))
    classes = st['classes']; order = st['order']; mu = np.asarray(st['vertex']['mu'])
    lo = [0.0] * len(classes); hi = [0.0] * len(classes)
    for r, (ci, p, b) in enumerate(st['placements']):
        if r < len(mu) and mu[r] > 1e-9:
            th = math.degrees(abs(float(p[2])))
            i = order[ci]
            if th < 12.0:
                lo[i] += float(mu[r])
            elif th >= 20.0:
                hi[i] += float(mu[r])
    i = max(range(len(classes)), key=lambda k: min(lo[k], hi[k]))
    return classes[i].get('name'), min(lo[i], hi[i])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--mix', type=float, default=1.0)
    a = ap.parse_args()
    cfg = json.load(open(os.path.join(SDIR, 'data', 'root_trees.json')))
    tot2 = tot3 = 0
    for key in sorted(cfg):
        fam, rid = key.split()
        p = os.path.join(SDIR, 'state', 'tree_%s_%s.json' % (fam, rid))
        if not os.path.exists(p):
            continue
        N = json.load(open(p))['nodes']
        g2 = []; g3 = []
        for n in N.values():
            if n['status'] == 'split' and n.get('why') == 'median' and n.get('children'):
                kids = [N[c] for c in n['children'] if c in N]
                # Quadrant-Reduktionen durchreichen
                flat = []
                for k in kids:
                    while k.get('why') == 'quadrant' and k.get('children') and k['children'][0] in N:
                        k = N[k['children'][0]]
                    flat.append(k)
                if all(k['status'] == 'pending' and not k.get('steps') for k in flat):
                    sp = state_of(fam, n)
                    if sp:
                        name, mix = best_mix(sp)
                        spl = n['split']; same = spl[1] == 't' and n['classes'][spl[0]].get('name') == name
                        if mix >= a.mix and not same:
                            g2.append((n['id'], lg(n), name, mix, '%s %s' % (n['classes'][spl[0]].get('name'), spl[1]), len(flat)))
            if n['status'] == 'running':
                st = [s for s in (n.get('steps') or []) if s.get('gap') is not None]
                if len(st) >= 2 and st[-1]['tag'].startswith('PR') and st[-1]['gap'] >= 0.05 and st[-2]['gap'] - st[-1]['gap'] < 0.004:
                    sp = state_of(fam, n)
                    if sp:
                        name, mix = best_mix(sp)
                        if mix >= a.mix:
                            g3.append((n['id'], st[-1]['gap'], name, mix, st[-2]['gap'] - st[-1]['gap'], len(st) - 1))
        tot2 += len(g2); tot3 += len(g3)
        print('%-12s Gruppe 2 (neu teilen): %2d   Gruppe 3 (Runden abbrechen): %2d' % (key, len(g2), len(g3)))
        for x in sorted(g2, key=lambda x: -x[1])[:4]:
            print('    neu teilen   %-28s Lücke %+.4f  Mischung %s %.2f  bisher %s, %d unbewertete Kinder' % x)
        for x in sorted(g3, key=lambda x: -x[1])[:4]:
            print('    abbrechen    %-28s Lücke %+.4f  Mischung %s %.2f  letzter Gewinn %.4f nach %d Schritten' % x)
    print('Summe: Gruppe 2 %d, Gruppe 3 %d' % (tot2, tot3))


if __name__ == '__main__':
    main()
