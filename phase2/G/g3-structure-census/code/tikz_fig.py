"""TikZ drawing of a configuration (container frame).  tikz_fig.py IN.jsonl LINE OUT.tex [caption-tag]
Grey: unsigned tilt <= 10 deg; light blue: (10,30) deg; blue: >= 30 deg."""
import sys, json, math


def tikz(X, L, scale=1.0):
    N = len(X) // 3
    out = ['\\begin{tikzpicture}[scale=%.3f]' % scale,
           '\\draw[thick] (0,0) rectangle (%.5f,%.5f);' % (L, L)]
    for i in range(N):
        x, y, t = X[i], X[N + i], X[2 * N + i]
        c, s = math.cos(t), math.sin(t)
        d = math.degrees(t) % 90.0
        tau = abs(d - 90.0) if d > 45 else d
        col = 'gray!35' if tau <= 10 else ('cyan!30' if tau < 30 else 'blue!35')
        V = [(x + a * c - b * s, y + a * s + b * c) for a, b in ((.5, .5), (-.5, .5), (-.5, -.5), (.5, -.5))]
        out.append('\\filldraw[fill=%s,draw=black,line width=0.3pt] %s -- cycle;' %
                   (col, ' -- '.join('(%.5f,%.5f)' % p for p in V)))
        out.append('\\node[font=\\tiny] at (%.4f,%.4f) {%.0f};' % (x, y, tau))
    out.append('\\end{tikzpicture}')
    return '\n'.join(out)


if __name__ == '__main__':
    rows = [json.loads(l) for l in open(sys.argv[1])]
    r = rows[int(sys.argv[2])]
    open(sys.argv[3], 'w').write(tikz(r['X'], r['L'], float(sys.argv[4]) if len(sys.argv) > 4 else 0.8) + '\n')
