"""Fraktionale Packung eines Knotens als SVG, neben der nächsten echten Konfiguration (F/schranke, 02.10.2026).  NUMERISCH.

usage: source env.sh; python3 tools/frac_svg.py STATE.pkl OUT.svg [--census REC.jsonl]
Links: jede Platzierung mit Dual mu > 0 als gedrehtes Einheitsquadrat im kanonischen Klassenrahmen (Wand unten, Ecke
links unten), Deckkraft ~ mu, Farbe je Klasse; Klassenboxen der Zentren gestrichelt.  Rechts: die Konfiguration des
e3-Zensus (alle 17 Quadrate, Seite T) mit Kippwinkeln.
"""
import sys, math, json, pickle, argparse
import numpy as np

T = 4.675530093604551
COL = {'corner': '#1f77b4', 'mid': '#d62728', 'hugL': '#9467bd', 'hugR': '#8c564b', 'int': '#2ca02c', 'ring': '#2ca02c', 'core': '#ff7f0e'}


def color(name):
    for k in ('corner', 'mid', 'hugL', 'hugR'):
        if name.startswith(k):
            return COL[k]
    if 'core' in name:
        return COL['core']
    return COL['ring']


def square(x, y, th, s=60.0, ox=0.0, oy=0.0):
    c, d = math.cos(th) / 2, math.sin(th) / 2
    pts = [(x + c - d, y + d + c), (x - c - d, y - d + c), (x - c + d, y - d - c), (x + c + d, y + d - c)]
    return ' '.join('%.2f,%.2f' % (ox + px * s, oy + (T - py) * s) for px, py in pts)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('state'); ap.add_argument('out'); ap.add_argument('--census')
    a = ap.parse_args()
    st = pickle.load(open(a.state, 'rb'))
    classes, order = st['classes'], st['order']; mu = np.asarray(st['vertex']['mu'])
    s = 60.0; W = T * s
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="sans-serif" font-size="11">'
             % (2 * W + 60, W + 60, 2 * W + 60, W + 60)]
    parts.append('<rect x="0" y="0" width="%.1f" height="%.1f" fill="white" stroke="black"/>' % (W, W))
    M = float(st['vertex']['M']); need = int(classes[order[0]]['n'])
    parts.append('<text x="4" y="%.1f">fraktionale Packung (kanonischer Rahmen), M = %.4f, need = %d</text>' % (W + 16, M, need))
    for i, c in enumerate(classes):
        x0, x1, y0, y1 = (float(eval(str(v))) for v in c['box'])
        parts.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="%s" stroke-dasharray="4,3"/>' % (
            x0 * s, (T - y1) * s, (x1 - x0) * s, (y1 - y0) * s, color(c.get('name', ''))))
    items = []
    for r, (ci, p, b) in enumerate(st['placements']):
        if r < len(mu) and mu[r] > 1e-6:
            items.append((float(mu[r]), order[ci], float(p[0]), float(p[1]), float(p[2])))
    items.sort()
    for m, i, x, y, th in items:
        parts.append('<polygon points="%s" fill="%s" fill-opacity="%.3f" stroke="none"/>' % (square(x, y, th, s), color(classes[i].get('name', '')),
                                                                                         min(0.9, 0.55 * m)))
    leg = 0
    for i, c in enumerate(classes):
        parts.append('<text x="4" y="%.1f" fill="%s">%s n=%d</text>' % (W + 30 + 12 * (leg // 3), color(c.get('name', '')), c.get('name'), c['n']))
        leg += 1
    if a.census:
        rec = json.loads(open(a.census).read().strip().splitlines()[-1])
        ox = W + 50
        parts.append('<rect x="%.1f" y="0" width="%.1f" height="%.1f" fill="white" stroke="black"/>' % (ox, W, W))
        parts.append('<text x="%.1f" y="%.1f">nächste echte Konfiguration (e3), L − T = %.4f, exakt geprüft</text>' % (ox + 4, W + 16, rec['L_minus_T']))
        for x, y, th in rec['conf_T']:
            tilt = abs(((th + 45) % 90) - 45)
            col = '#888888' if tilt < 5 else '#d62728'
            parts.append('<polygon points="%s" fill="%s" fill-opacity="0.35" stroke="black" stroke-width="0.8"/>' % (square(x, y, math.radians(th), s, ox, 0), col))
    parts.append('</svg>')
    open(a.out, 'w').write('\n'.join(parts))
    print('geschrieben', a.out, len(items), 'Platzierungen')


if __name__ == '__main__':
    main()
