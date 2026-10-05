"""Fraktionale Packung eines Knotens als PNG (F/schranke, 02.10.2026).  NUMERISCH.  Python: .venv_ana (numpy, matplotlib).

usage: .venv_ana/bin/python tools/frac_plot.py STATE.pkl OUT.png [--census REC.jsonl] [--title TEXT]
Oben links: Platzierungen mit Dual mu > 0 als gedrehte Einheitsquadrate im kanonischen Klassenrahmen, Deckkraft ~ mu.
Oben rechts: Konfiguration des e3-Zensus (alle 17 Quadrate, Seite T), geneigte (> 5°) rot.
Unten: je Klasse Masse über Lage (x bzw. Abstand zur Wand) und Kippung (0..45°) als Streubild, Punktgröße ~ mu.
"""
import sys, math, json, pickle, argparse
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle

T = 4.675530093604551


def col(name):
    for k, c in (('corner', '#1f77b4'), ('mid', '#d62728'), ('hugL', '#9467bd'), ('hugR', '#8c564b')):
        if name.startswith(k):
            return c
    return '#ff7f0e' if 'core' in name else '#2ca02c'


def sq(x, y, th):
    c, d = math.cos(th) / 2, math.sin(th) / 2
    return [(x + c - d, y + d + c), (x - c - d, y - d + c), (x - c + d, y - d - c), (x + c + d, y + d - c)]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('state'); ap.add_argument('out'); ap.add_argument('--census'); ap.add_argument('--title', default='')
    a = ap.parse_args()
    st = pickle.load(open(a.state, 'rb'))
    classes, order = st['classes'], st['order']; mu = np.asarray(st['vertex']['mu'])
    M = float(st['vertex']['M']); need = int(classes[order[0]]['n'])
    items = [(float(mu[r]), order[ci], float(p[0]), float(p[1]), float(p[2])) for r, (ci, p, b) in enumerate(st['placements'])
             if r < len(mu) and mu[r] > 1e-6]
    items.sort()
    nc = len(classes)
    fig = plt.figure(figsize=(14, 7 + 2.2 * ((nc + 2) // 3)))
    gs = fig.add_gridspec(2 + (nc + 2) // 3, 3, height_ratios=[3, 3] + [1.6] * ((nc + 2) // 3))
    ax = fig.add_subplot(gs[0:2, 0:2] if not a.census else gs[0:2, 0])
    ax.add_patch(Rectangle((0, 0), T, T, fill=False, lw=1.2))
    for i, c in enumerate(classes):
        x0, x1, y0, y1 = (float(eval(str(v))) for v in c['box'])
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ls='--', lw=0.8, ec=col(c.get('name', ''))))
    for m, i, x, y, th in items:
        ax.add_patch(Polygon(sq(x, y, th), closed=True, fc=col(classes[i].get('name', '')), alpha=min(0.9, 0.5 * m), ec='none'))
    ax.set_xlim(-0.1, T + 0.1); ax.set_ylim(-0.1, T + 0.1); ax.set_aspect('equal')
    ax.set_title('fraktionale Packung (kanonischer Rahmen)\nM = %.4f, need = %d, Lücke %+.4f' % (M, need, M - need), fontsize=10)
    if a.census:
        rec = json.loads(open(a.census).read().strip().splitlines()[-1])
        ax2 = fig.add_subplot(gs[0:2, 1])
        ax2.add_patch(Rectangle((0, 0), T, T, fill=False, lw=1.2))
        for x, y, th in rec['conf_T']:
            tilt = abs(((th + 45) % 90) - 45)
            ax2.add_patch(Polygon(sq(x, y, math.radians(th)), closed=True, fc='#d62728' if tilt > 5 else '#999999', alpha=0.45, ec='k', lw=0.7))
        ax2.set_xlim(-0.1, T + 0.1); ax2.set_ylim(-0.1, T + 0.1); ax2.set_aspect('equal')
        ax2.set_title('nächste echte Konfiguration (e3, exakt geprüft)\nL − T = %.4f; rot: Kippung > 5°' % rec['L_minus_T'], fontsize=10)
    axl = fig.add_subplot(gs[0:2, 2]); axl.axis('off')
    txt = [a.title, ''] + ['%s  n=%d  box x[%.2f,%.2f] y[%.2f,%.2f]  k%d–%d' % ((c.get('name'), c['n']) + tuple(float(eval(str(v))) for v in c['box'])
                                                                              + (c['k0'], c['k1'])) for c in classes]
    axl.text(0, 1, '\n'.join(txt), va='top', fontsize=8, family='monospace')
    for i, c in enumerate(classes):
        r, cc = 2 + i // 3, i % 3
        axs = fig.add_subplot(gs[r, cc])
        L = [(m, x, y, th) for m, k, x, y, th in items if k == i]
        if L:
            m = np.array([v[0] for v in L]); xs = np.array([v[1] for v in L]); tl = np.degrees(np.abs(np.array([v[3] for v in L])))
            axs.scatter(xs, tl, s=80 * m, c=col(c.get('name', '')), alpha=0.6)
        axs.axhspan(12, 20, color='#eeeeee', zorder=0)
        axs.set_ylim(-2, 47); axs.set_ylabel('Kippung °', fontsize=8); axs.set_xlabel('x (kanonisch)', fontsize=8)
        lo = sum(v[0] for v in L if abs(math.degrees(v[3])) < 12); hi = sum(v[0] for v in L if abs(math.degrees(v[3])) >= 20)
        axs.set_title('%s n=%d: achsennah %.2f, geneigt %.2f' % (c.get('name'), c['n'], lo, hi), fontsize=9)
        axs.tick_params(labelsize=7)
    fig.tight_layout()
    fig.savefig(a.out, dpi=90)
    print('geschrieben', a.out)


if __name__ == '__main__':
    main()
