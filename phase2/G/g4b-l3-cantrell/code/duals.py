"""Dual supports (mechanisms) of the full-contact word LPs at perturbed angles. FLOAT."""
import sys, math
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell/code')
from words import *


def support(W, ang, cells=True, drop=()):
    v, res, tags = W.lp(ang, branch={}, cells=cells, drop=drop, full=True)
    d = -res.ineqlin.marginals
    s = [(tags[i], d[i]) for i in range(len(tags)) if d[i] > 1e-9]
    return v, s


def show(W, ang, label, cells=True, drop=()):
    v, s = support(W, ang, cells, drop)
    print('%s  G=%.9f' % (label, v))
    print('   ' + ' '.join('%s%s:%.3f' % (t[1], ('' if t[0] == 'sep' else ('' if t[0] == 'wall' else '/' + t[2] + t[3])) if t[0] != 'wall' else str(t[1]) + t[2], dd) if False else
                          ('W%s%s' % (t[1], t[2]) if t[0] == 'wall' else ('S' + t[1] if t[0] == 'sep' else 'C' + t[1] + t[2] + t[3])) + ':%.3f' % dd
                          for t, dd in s))


if __name__ == "__main__":
    for th, ga in [(L3_TH, L3_GA), (L3_TH, L3_GA - 0.5), (L3_TH, L3_GA + 0.5), (L3_TH - 1, L3_GA), (L3_TH + 1, L3_GA),
                   (L3_TH + 1, L3_GA + 0.5), (L3_TH - 1, L3_GA + 0.5), (47, 37), (52, 37)]:
        show(L3_WORD, l3_angles(th, ga), 'L3 th=%.3f ga=%.3f' % (th, ga))
    for tau in [30, 37.046, 40]:
        show(C_WORD, c_angles(tau, tau), 'C tau=%.3f' % tau)
