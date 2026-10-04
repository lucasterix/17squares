#!/usr/bin/env python3
"""Feature-logic controls built on a VERIFIED point-only THR1 certificate (exact integers, stdlib).

Written on relaunch 3 because no mixed certificate of the pilot verified: these controls exercise
the feature code path of ../thr_verify.py on a certificate that is known to verify
(tests/wp147_as_thr1.txt = the accepted WP147 certificate, h = 1/2).

usage: python make_feature_controls.py CERT OUTDIR
Files written (OUTDIR/<name>.txt) and the REQUIRED verdict of thr_verify.py:
  pos_f11      every weighted site p becomes weight 0 plus a 1-of-1 feature {p} with W = w(p)
               (same budget, same charge everywhere)      -> VERIFIED, identical node counts
  neg_f12      every such feature becomes 1-of-2 {p, g0 p}, g0 = point reflection through the
               container centre (commutes with D4)        -> exact budget check fails
               (threshold lowered: capacity floor(2/1) = 2 doubles the budget)
  neg_f22      the same pairs with threshold 2 (2-of-2): same budget, far smaller charge
                                                          -> failing box
  neg_f11_move pos_f11 with the member of the heaviest feature orbit moved by +1/8 in the
               representative's x coordinate (all D4 images moved)          -> failing box
  neg_f11_W0up pos_f11 with W0 raised by 0.5 percent      -> failing box
A site fixed by g0 (the exact centre) keeps its point weight in neg_f12 / neg_f22.
"""
import sys, os


def main():
    src, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    toks = open(src, 'rb').read().decode('ascii').split()
    if toks[0] != 'THR1':
        raise SystemExit('not THR1')
    K, Lint, Hint, W0, n, nf = (int(t) for t in toks[1:7])
    if nf != 0:
        raise SystemExit('expects a point-only certificate')
    sites = [[int(toks[7 + 3 * i]), int(toks[8 + 3 * i]), int(toks[9 + 3 * i])] for i in range(n)]
    if 7 + 3 * n != len(toks):
        raise SystemExit('trailing tokens')
    idx = {(x, y): i for i, (x, y, w) in enumerate(sites)}

    def write(name, W0_, sites_, feats_):
        p = os.path.join(outdir, name + '.txt')
        with open(p, 'w', encoding='ascii', newline='\n') as f:
            f.write('THR1\n%d %d %d %d %d %d\n' % (K, Lint, Hint, W0_, len(sites_), len(feats_)))
            for s in sites_:
                f.write('%d %d %d\n' % tuple(s))
            for k, W, mem in feats_:
                f.write('%d %d %d %s\n' % (k, W, len(mem), ' '.join(map(str, mem))))
        print('wrote', p, 'sites', len(sites_), 'features', len(feats_))

    # pos_f11
    s11 = [[x, y, 0] for (x, y, w) in sites]
    f11 = [[1, w, [i]] for i, (x, y, w) in enumerate(sites) if w > 0]
    write('pos_f11', W0, s11, f11)
    # pairs {p, g0 p}
    s2 = [[x, y, 0] for (x, y, w) in sites]
    f12, f22 = [], []
    for i, (x, y, w) in enumerate(sites):
        if w <= 0:
            continue
        j = idx.get((Lint - x, Lint - y))
        if j is None:
            raise SystemExit('g0 image missing (certificate not D4 invariant)')
        if j == i:
            s2[i][2] = w          # centre: keep as a point
            continue
        f12.append([1, w, [i, j]])
        f22.append([2, w, [i, j]])
    write('neg_f12', W0, s2, f12)
    write('neg_f22', W0, s2, f22)
    # move the member of the heaviest feature orbit of pos_f11
    imax = max(range(n), key=lambda i: sites[i][2])
    x0, y0, wmax = sites[imax]
    a, b = min(x0, Lint - x0), min(y0, Lint - y0)
    if a > b:
        a, b = b, a

    def d4(x, y):
        L = Lint
        return [(x, y), (L - x, y), (x, L - y), (L - x, L - y), (y, x), (L - y, x), (y, L - x), (L - y, L - x)]

    old = set(d4(a, b))
    new = set(d4(a + (1 << (K - 3)), b))
    sm = [s[:] for s in s11]
    coords = {(s[0], s[1]): i for i, s in enumerate(sm)}
    for q in new:
        if q not in coords:
            coords[q] = len(sm)
            sm.append([q[0], q[1], 0])
    fm = []
    for (k, W, mem) in f11:
        (i,) = mem
        q = (sites[i][0], sites[i][1])
        if q in old and W == wmax:
            g = [t for t in range(8) if d4(a, b)[t] == q][0]
            fm.append([1, W, [coords[d4(a + (1 << (K - 3)), b)[g]]]])
        else:
            fm.append([k, W, mem])
    write('neg_f11_move', W0, sm, fm)
    write('neg_f11_W0up', W0 * 1005 // 1000, s11, f11)


if __name__ == '__main__':
    main()
