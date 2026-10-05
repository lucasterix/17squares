"""SVG der fraktionalen Konfiguration (Duale) eines Knoten-LP (F/schranke, 05.10.2026).  Nur Darstellung.
Links: kanonische Bilder (Deckkraft ~ Masse), rechts: alle 8 D4-Bilder (Masse/8), dazu optional eine Zensus-Konfiguration.
usage: dual_svg.py DUAL.json OUT.svg [CENSUS.jsonl]"""
import sys, json, math
T = 4.675530093604551
d = json.load(open(sys.argv[1]))
COL = {'corner': '#888888', 'mid': '#1f77b4', 'int.ring': '#2ca02c', 'int.core': '#d62728'}


def col(name):
    for k, v in COL.items():
        if name.startswith(k):
            return v
    return '#9467bd'


def sq(x, y, th):
    c, s = math.cos(th), math.sin(th)
    return [(x + 0.5 * (c * a - s * b), y + 0.5 * (s * a + c * b)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def d4(x, y, th):
    out = []
    for (fx, fy, sw) in [(0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0), (0, 0, 1), (1, 0, 1), (0, 1, 1), (1, 1, 1)]:
        a, b, t = (y, x, -th) if sw else (x, y, th)
        if fx:
            a, t = T - a, -t
        if fy:
            b, t = T - b, -t
        out.append((a, b, t))
    return out


S = 120.0; W = 2 * T * S + 60; H = T * S + 40
parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" style="background:#fff">' % (W, H)]


def poly(pts, ox, color, op):
    p = ' '.join('%.1f,%.1f' % (ox + x * S, 20 + (T - y) * S) for x, y in pts)
    return '<polygon points="%s" fill="%s" fill-opacity="%.3f" stroke="%s" stroke-opacity="%.3f" stroke-width="0.7"/>' % (p, color, op, color, min(1, 2 * op))


for ox in (20, 40 + T * S):
    parts.append('<rect x="%.1f" y="20" width="%.1f" height="%.1f" fill="none" stroke="#000"/>' % (ox, T * S, T * S))
for name, v in d['dual'].items():
    for mu, x, y, thd in v['top']:
        th = math.radians(thd)
        parts.append(poly(sq(x, y, th), 20, col(name), min(0.9, 0.6 * mu)))
        for (a, b, t) in d4(x, y, th):
            parts.append(poly(sq(a, b, t), 40 + T * S, col(name), min(0.9, 0.6 * mu / 8)))
if len(sys.argv) > 3:
    r = json.loads(open(sys.argv[3]).read().strip().splitlines()[-1])
    for x, y, thd in r['conf_T']:
        parts.append(poly(sq(x, y, math.radians(thd)), 40 + T * S, '#000000', 0.0))
parts.append('</svg>')
open(sys.argv[2], 'w').write('\n'.join(parts))
print('ok', sys.argv[2])
