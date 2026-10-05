"""Auswertung archivierter Teilungen (F/schranke, 03.10.2026, nur lesend, NUMERISCH): Hängt der Gewinn einer Teilung
davon ab, wie die Dualmasse der geteilten Klasse am Schnitt liegt?

Je Teilung (x / y / t) aus den Baumdateien: Zustand des Elternknotens (final_state), Masse der geteilten Klasse im
unteren Teil (fraktionale Anzahl m), Abstand von m zur nächsten ganzen Zahl, Massendichte nahe am Schnitt (Anteil der
Klassenmasse im Fenster ±w um den Schnitt), und je Kind k (k Quadrate im unteren Teil) die Lücke nach dem ersten Schritt
(oder 'empty').  Ausgabe: Tabelle je Teilung und Zusammenfassung des schlechtesten Kindes.
usage: python3 tools/split_study.py ARCHDIR [ARCHDIR ...] > out.txt
"""
import os, sys, json, glob, math, pickle
import numpy as np
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code'))
from fractions import Fraction as F


def tilt_index(th):
    t = math.tan(abs(th) / 2)
    return min(int(t * 6000), 2486)


def first_gap(k):
    st = [s for s in (k.get('steps') or []) if s.get('gap') is not None]
    if k['status'] == 'empty':
        return -9.0
    if not st:
        return None
    return st[0]['gap']


def main():
    rows = []
    for B in sys.argv[1:]:
        for p in sorted(glob.glob(os.path.join(B, 'state', 'tree_*.json'))):
            t = json.load(open(p)); N = t['nodes']; fam = t['fam']
            for nid, n in N.items():
                if n['status'] != 'split' or n.get('why') not in ('median', 'tilt', 'stagnant') or not n.get('split'):
                    continue
                i, dim, cut = n['split']
                if dim not in ('x', 'y', 't'):
                    continue
                fs = n.get('final_state')
                if not fs:
                    continue
                sp = os.path.join(B, 'state', os.path.basename(fs))
                if not os.path.exists(sp):
                    continue
                try:
                    st = pickle.load(open(sp, 'rb'))
                except Exception:
                    continue
                classes = st['classes']; order = st['order']; mu = np.asarray(st['vertex']['mu'])
                if i >= len(classes):
                    continue
                c = classes[i]
                vals = []; ms = []
                for r, (ci, pp, b) in enumerate(st['placements']):
                    if r < len(mu) and mu[r] > 1e-9 and order[ci] == i:
                        if dim == 't':
                            vals.append(tilt_index(pp[2]))
                        else:
                            vals.append(pp[0] if dim == 'x' else pp[1])
                        ms.append(float(mu[r]))
                if not ms:
                    continue
                vals = np.array(vals, float); ms = np.array(ms)
                cv = float(cut) if dim == 't' else float(F(cut))
                low = float(ms[vals < cv].sum()); tot = float(ms.sum())
                if dim == 't':
                    w = 0.1 * (c['k1'] - c['k0'])
                else:
                    x0, x1, y0, y1 = (float(F(v)) for v in c['box'])
                    w = 0.1 * ((x1 - x0) if dim == 'x' else (y1 - y0))
                dens = float(ms[np.abs(vals - cv) <= w].sum()) / max(tot, 1e-12)
                kids = []
                for k, cid in enumerate(n.get('children') or []):
                    kk = N.get(cid)
                    while kk is not None and kk.get('why') == 'quadrant' and kk.get('children'):
                        kk = N.get(kk['children'][0])
                    kids.append(None if kk is None else first_gap(kk))
                ev = [(k, g) for k, g in enumerate(kids) if g is not None]
                if not ev:
                    continue
                worst = max(ev, key=lambda z: z[1])
                rows.append(dict(fam=fam, id=nid, why=n['why'], dim=dim, cls=c['name'], n=c['n'], gap=n['gap'], m=low, tot=tot,
                                 frac=abs(low - round(low)), dens=dens, kids=kids, worst_k=worst[0], worst=worst[1],
                                 nev=len(ev), nopen=sum(1 for _, g in ev if g > 0)))
    print('%d Teilungen ausgewertet' % len(rows))
    for r in rows[:60]:
        print('%-7s %-24s %-7s %s %-16s n=%d gap %+.4f m=%.2f/%.2f frac %.2f dens %.2f worst k=%d %+.4f | %s' % (
            r['fam'], r['id'], r['why'], r['dim'], r['cls'][:16], r['n'], r['gap'], r['m'], r['tot'], r['frac'], r['dens'],
            r['worst_k'], r['worst'], ' '.join('-' if g is None else ('E' if g <= -9 else '%+.3f' % g) for g in r['kids'])))
    # Zusammenfassung: Gewinn des schlechtesten Kindes (worst - gap) nach frac- und dens-Klassen
    print('\nGewinn des schlechtesten Kindes (Median), nach Abstand der Teilmasse zur ganzen Zahl und Dichte am Schnitt:')
    for lo, hi in ((0, 0.1), (0.1, 0.25), (0.25, 0.51)):
        for dl, dh in ((0, 0.1), (0.1, 0.25), (0.25, 1.01)):
            sel = [r['worst'] - r['gap'] for r in rows if lo <= r['frac'] < hi and dl <= r['dens'] < dh]
            if sel:
                print('  frac [%.2f,%.2f) dens [%.2f,%.2f): %4d Teilungen, Median %+.4f, Quartile %+.4f / %+.4f' % (
                    lo, hi, dl, dh, len(sel), float(np.median(sel)), float(np.quantile(sel, 0.25)), float(np.quantile(sel, 0.75))))
    for dim in ('x', 'y', 't'):
        sel = [r['worst'] - r['gap'] for r in rows if r['dim'] == dim]
        if sel:
            print('  dim %s: %d Teilungen, Median %+.4f' % (dim, len(sel), float(np.median(sel))))
    json.dump(rows, open(os.path.join(SDIR, 'tmp', 'split_study.json'), 'w'))


if __name__ == '__main__':
    main()
