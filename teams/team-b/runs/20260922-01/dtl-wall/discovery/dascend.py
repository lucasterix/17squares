# DISCOVERY ONLY (floats).  From an R_off witness, increase L until the wall-aware penalty
# (R_wall, dwall.Model) reaches 0; then continue downward with dwall.descend.
import sys, os, json, random
import dwall as D

def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--start', default='../../dtl-offset/witness_roff_tight_L467085.json')
    ap.add_argument('--Ls', default='4.6712,4.6716,4.6720,4.6725,4.6730,4.6735,4.6740,4.6745,4.6750,4.6756')
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--restarts', type=int, default=4)
    ap.add_argument('--margin', type=float, default=5e-6)
    ap.add_argument('--out', default='asc.json')
    a = ap.parse_args()
    tilts = D.tilts_sharp()
    L0, sq = D.load_cfg(a.start)
    X0 = [[q[0], q[1]] for q in sq]
    rnd = random.Random(a.seed)
    logf = open(a.out + '.log', 'w', encoding='utf-8', newline='\n')
    def log(m):
        print(m, flush=True); logf.write(m + '\n'); logf.flush()
    for Ls in a.Ls.split(','):
        L = float(Ls)
        M = D.Model(tilts, L, margin=a.margin, lmargin=a.margin)
        best = None
        for r in range(a.restarts + 1):
            Y = D.scale_to(X0, L0, L)
            if r > 0:
                jj = 0.003 * (0.3 + rnd.random())
                Y = [[p[0] + rnd.gauss(0, jj), p[1] + rnd.gauss(0, jj)] for p in Y]
            Y, Fv = D.lbfgs(M, Y, iters=800)
            if best is None or Fv < best[1]:
                best = (Y, Fv)
            if Fv <= 1e-18:
                break
        Fv, _, w = M.pen(best[0], report=True)
        log('L=%.5f F=%.3e worst pair %.3g %s line %.3g cont %.3g' % (L, Fv, w['pair'], w['pairwho'], w['line'], w['cont']))
        if Fv <= 1e-18:
            D.save(a.out, L, best[0], tilts, 'float discovery (dascend.py), not a certificate')
            log('FEASIBLE at L=%.5f -> saved %s' % (L, a.out))
            b = D.descend(tilts, best[0], L, L - 0.004, dL=0.0004, iters=500, seed=a.seed, log=log,
                          margin=a.margin, lmargin=a.margin)
            log('BEST after descend %.6f' % b[0])
            D.save(a.out, b[0], b[1], tilts, 'float discovery (dascend.py + descend), not a certificate')
            return
    log('no feasible L found in list')

if __name__ == '__main__':
    main()
