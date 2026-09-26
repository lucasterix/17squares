# dual_tikz.py -- draw the dual measure (fractional obstruction) of a class LP as TikZ.
# Each row position p (quarter representative, interval j) with mass mu_p is drawn with its 4 C4 images
# (the charge is C4-invariant, so the physical fractional configuration is the C4 average), opacity ~ mu.
import sys, math
sys.path.insert(0, 'src')
import numpy as np
from design import interval_chain


def main(npz, L, out, thr=0.05, scale=1.6):
    z = np.load(npz)
    pos, kind, dual = z['pos'], z['kind'], np.abs(z['dual'])
    rows = interval_chain(2048)
    idx = [i for i in np.argsort(-dual) if dual[i] > thr]
    lines = ['\\begin{tikzpicture}[scale=%.3f]' % scale,
             '\\draw[thick] (0,0) rectangle (%.4f,%.4f);' % (L, L)]
    for i in idx:
        j, x, y = int(pos[i][0]), float(pos[i][1]), float(pos[i][2])
        th = rows[j]['theta']
        B = float(rows[j]['B'])
        op = min(1.0, dual[i] / 4)          # quarter mass spread over 4 rotations
        col = 'blue' if kind[i] else 'red'
        for k in range(4):
            # rotate centre by k*90 deg about the container centre
            cx, cy = x - L / 2, y - L / 2
            for _ in range(k):
                cx, cy = -cy, cx
            cx += L / 2; cy += L / 2
            pts = []
            for (u, v) in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)):
                u *= B; v *= B
                pts.append((cx + math.cos(th) * u - math.sin(th) * v, cy + math.sin(th) * u + math.cos(th) * v))
            lines.append('\\filldraw[draw=%s,fill=%s,fill opacity=%.2f,draw opacity=%.2f] %s -- cycle;' % (
                col, col, 0.6 * op, min(1, 0.3 + op), ' -- '.join('(%.4f,%.4f)' % p for p in pts)))
    lines.append('\\end{tikzpicture}')
    open(out, 'w').write('\n'.join(lines) + '\n')
    print('wrote', out, 'positions', len(idx))


if __name__ == '__main__':
    main(sys.argv[1], float(sys.argv[2]), sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 0.05)
