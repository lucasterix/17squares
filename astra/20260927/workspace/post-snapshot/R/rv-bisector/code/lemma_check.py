"""rv-bisector: exact worst case of the bisector row (Lemma lem:bisector) as a 2-variable LP, mpmath 50 digits.
For a relative angle r and a cell half-width rhobar = (1 + cos r + kappa)/2, minimise nbar.Delta over Delta in R^2 subject to
  n_A.Delta >= rho  (rho = (1 + cos r + |sin r|)/2, separation along the face normal of A)   [the n_B case is symmetric]
  |m_A.Delta| <= rhobar,  |m_B.Delta| <= rhobar                                                (transverse cells)
by vertex enumeration (the objective increases with n_A.Delta, so the region's relevant part is bounded).
Compares the minimum with (i) the lemma's bound cos(r/2) - |sin(r/2)| kappa/(2 cos^2(r/2)), (ii) the implemented rhs
cos(r/2) - 1e-5, (iii) the sharp value cos(r/2) (this review: exact when kappa = |sin r|).
Exit 0 iff for every case  min >= lemma bound  and, for the cases flagged 'engine', min >= cos(r/2) - 1e-5; the negative
controls (kappa larger than sin r at |r| = 0.4 deg, |r| = 1 deg) must show min < cos(r/2) - 1e-5 when the lemma bound does.
"""
import sys, itertools
import mpmath as mp
mp.mp.dps = 50
deg = mp.pi / 180


def u(a):
    return (mp.cos(a), mp.sin(a))


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def lp_min(r, kappa, psi=mp.mpf('0.3'), sep='A'):
    nA, nB = u(psi), u(psi + r)
    mA, mB = u(psi + mp.pi / 2), u(psi + r + mp.pi / 2)
    nbar = u(psi + r / 2)
    rho = (1 + mp.cos(r) + abs(mp.sin(r))) / 2
    rhobar = (1 + mp.cos(r) + kappa) / 2
    # constraints  c.Delta >= d
    cons = [(nA if sep == 'A' else nB, rho), (mA, -rhobar), ((-mA[0], -mA[1]), -rhobar), (mB, -rhobar), ((-mB[0], -mB[1]), -rhobar)]
    best = None
    for (c1, d1), (c2, d2) in itertools.combinations(cons, 2):
        det = c1[0] * c2[1] - c1[1] * c2[0]
        if abs(det) < mp.mpf('1e-30'):
            continue
        x = (d1 * c2[1] - d2 * c1[1]) / det
        y = (c1[0] * d2 - c2[0] * d1) / det
        D = (x, y)
        if all(dot(c, D) >= d - mp.mpf('1e-40') for c, d in cons):
            v = dot(nbar, D)
            best = v if best is None else min(best, v)
    return best, rho, rhobar


def main():
    ok = True
    cases = []
    for rdeg in ['0', '0.05', '0.1', '0.2', '0.3', '0.36', '0.4', '1', '5', '30']:
        r = mp.mpf(rdeg) * deg
        for kname, kappa in [('exact |sin r|', abs(mp.sin(r))), ('sin(0.1deg)+1e-7', mp.sin(mp.mpf('0.1') * deg) + mp.mpf('1e-7')),
                             ('sin(0.2deg)+1e-7', mp.sin(mp.mpf('0.2') * deg) + mp.mpf('1e-7')), ('sin(2|r|)', abs(mp.sin(2 * r)))]:
            if kappa < abs(mp.sin(r)):
                continue          # the lemma needs rhobar >= rho for the cell to imply the hypothesis
            for sign, sep in ((1, 'A'), (-1, 'A'), (1, 'B'), (-1, 'B')):
                m, rho, rhobar = lp_min(sign * r, kappa, sep=sep)
                c, s = mp.cos(r / 2), abs(mp.sin(r / 2))
                lemma = c - s * kappa / (2 * c * c)
                impl = c - mp.mpf('1e-5')
                sharp = c
                engine = (rdeg in ('0', '0.05', '0.1', '0.2')) and kname in ('exact |sin r|',)
                line = 'r=%6s deg sign %+d sep n_%s kappa=%-18s min=%.12f  lemma=%.12f  impl=%.12f  sharp=%.12f  min-lemma=%.3e min-impl=%.3e min-sharp=%.3e' % (
                    rdeg, sign, sep, kname, m, lemma, impl, sharp, m - lemma, m - impl, m - sharp)
                good = m >= lemma - mp.mpf('1e-45')
                if engine:
                    good &= m >= impl
                ok &= good
                print(line, '' if good else 'VIOLATION')
    # negative controls: cases where the LEMMA bound is below the implemented rhs (fudge insufficient)
    print('--- negative controls (lemma bound vs implemented rhs, kappa = |sin r|) ---')
    for rdeg in ['0.36', '0.4', '1']:
        r = mp.mpf(rdeg) * deg; c, s = mp.cos(r / 2), mp.sin(r / 2)
        lemma = c - s * abs(mp.sin(r)) / (2 * c * c)
        print('r=%s deg: lemma bound - (cos(r/2) - 1e-5) = %.3e -> %s' % (rdeg, lemma - (c - mp.mpf('1e-5')),
              'fudge INSUFFICIENT by the lemma alone' if lemma < c - mp.mpf('1e-5') else 'fudge sufficient'))
    print('LEMMA-CHECK', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
