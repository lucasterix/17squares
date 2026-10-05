"""Bild der Schatten einiger Wandquadrate (F/schranke, 03.10.2026).  NUMERISCH.  .venv_ana"""
import math, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
sys.path.insert(0, 'tools/shadow')
from shadow_area import sq, shadow_mask, under_mask, L

h = 0.01
cases = [(10, 0.0), (20, 0.0), (30, 0.0), (45, 0.0), (20, 0.05), (45, 0.05), (0, 0.05), (30, 0.1)]
fig, axs = plt.subplots(2, 4, figsize=(16, 6.5))
for ax, (td, lift) in zip(axs.flat, cases):
    th = math.radians(td); hw = (math.cos(th) + math.sin(th)) / 2
    cx, cy = 2.3, hw + lift
    P = sq(cx, cy, th)
    xs = np.arange(cx - hw - 0.3, cx + hw + 0.3, h) + h / 2
    ys = np.arange(0, 1.2, h) + h / 2
    G = np.array([(x, y) for x in xs for y in ys])
    U = under_mask(P, G)
    sh = shadow_mask(P, G, 180)
    ax.add_patch(Polygon(P, closed=True, fc='#ccc', ec='k'))
    ax.scatter(G[U & ~sh, 0], G[U & ~sh, 1], s=1, c='#9ecae1')
    ax.scatter(G[sh, 0], G[sh, 1], s=1, c='#d62728')
    ax.set_xlim(cx - hw - 0.3, cx + hw + 0.3); ax.set_ylim(0, 1.2); ax.set_aspect('equal')
    ax.set_title('Kippung %d°, Abstand %.2f: Schatten %.3f' % (td, lift, sh.sum() * h * h))
    ax.axhline(0, c='k')
plt.suptitle('Schatten (rot) = von keinem anderen Einheitsquadrat erreichbar; blau = unter p, aber erreichbar')
plt.tight_layout(); plt.savefig('analysis/shadow_shapes.png', dpi=80)
print('ok')
