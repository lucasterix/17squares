"""Exact (sympy) check: the standard optimal packing for n=5 (L = 2 + 1/sqrt2: four corner squares, central square at 45 deg)
is a KKT point, and the central square's four stressed contact lines all pass through its centre.
Independent of frame.py/b2_cclib (own row formulas, exact arithmetic).  Exit 0 iff all checks pass and the negative
control (L = 27/10) fails as it must."""
import sys
import sympy as sp

EV = [(sp.Rational(1, 2), sp.Rational(1, 2)), (-sp.Rational(1, 2), sp.Rational(1, 2)),
      (-sp.Rational(1, 2), -sp.Rational(1, 2)), (sp.Rational(1, 2), -sp.Rational(1, 2))]


def setup(L):
    h = sp.Rational(1, 2)
    sq = [(h, h, 0), (L - h, h, 0), (h, L - h, 0), (L - h, L - h, 0), (L / 2, L / 2, sp.pi / 4)]
    return sq


def vert(s, k):
    x, y, t = s
    e, d = EV[k]
    return (x + e * sp.cos(t) - d * sp.sin(t), y + e * sp.sin(t) + d * sp.cos(t))


def dvert(s, k):
    x, y, t = s
    e, d = EV[k]
    return (-e * sp.sin(t) - d * sp.cos(t), e * sp.cos(t) - d * sp.sin(t))


def rows(sq, L):
    n = len(sq)
    R = []  # (gradient vector length 3n+1, description, force direction on receiver, point, receiver)
    for i, s in enumerate(sq):
        for k in range(4):
            p = vert(s, k); dp = dvert(s, k)
            for ax, w in ((0, 'L'), (1, 'B')):
                if sp.simplify(p[ax]) == 0:
                    g = [0] * (3 * n + 1); g[ax * n + i] = 1; g[2 * n + i] = dp[ax]
                    R.append((g, ('wall', i, w, k)))
            for ax, w in ((0, 'R'), (1, 'T')):
                if sp.simplify(L - p[ax]) == 0:
                    g = [0] * (3 * n + 1); g[ax * n + i] = -1; g[2 * n + i] = -dp[ax]; g[3 * n] = 1
                    R.append((g, ('wall', i, w, k)))
    for a in range(n):
        for b in range(n):
            if a == b:
                continue
            xb, yb, tb = sq[b]
            for j in range(4):
                nb = (sp.cos(tb + j * sp.pi / 2), sp.sin(tb + j * sp.pi / 2))
                tbv = (-nb[1], nb[0])
                vals = [sp.nsimplify(sp.simplify(nb[0] * (vert(sq[a], k)[0] - xb) + nb[1] * (vert(sq[a], k)[1] - yb) - sp.Rational(1, 2)))
                        for k in range(4)]
                if any(sp.simplify(v) < 0 for v in vals):
                    continue  # piece not valid
                for k in range(4):
                    if sp.simplify(vals[k]) == 0:
                        p = vert(sq[a], k)
                        r = (p[0] - xb, p[1] - yb)
                        if sp.simplify(abs(tbv[0] * r[0] + tbv[1] * r[1]) - sp.Rational(1, 2)) > 0:
                            continue  # outside the edge segment
                        dp = dvert(sq[a], k)
                        g = [0] * (3 * n + 1)
                        g[a] += nb[0]; g[n + a] += nb[1]; g[2 * n + a] += nb[0] * dp[0] + nb[1] * dp[1]
                        g[b] -= nb[0]; g[n + b] -= nb[1]; g[2 * n + b] += tbv[0] * r[0] + tbv[1] * r[1]
                        R.append((g, ('pair', a, b, k, j)))
    return R


def check(L):
    sq = setup(L)
    n = len(sq)
    R = rows(sq, L)
    m = len(R)
    lam = sp.symbols('l0:%d' % m, nonnegative=True)
    eqs = []
    for c in range(3 * n + 1):
        eqs.append(sp.simplify(sum(lam[q] * sp.nsimplify(sp.simplify(R[q][0][c])) for q in range(m)) - (1 if c == 3 * n else 0)))
    # symmetric ansatz: all pair rows equal (mu), all wall rows equal (nu)
    mu, nu = sp.symbols('mu nu')
    sub = {lam[q]: (mu if R[q][1][0] == 'pair' else nu) for q in range(m)}
    sol = sp.solve([sp.simplify(e.subs(sub)) for e in eqs], [mu, nu], dict=True)
    return R, sol


def main():
    L = 2 + 1 / sp.sqrt(2)
    R, sol = check(L)
    npair = sum(1 for r in R if r[1][0] == 'pair')
    nwall = sum(1 for r in R if r[1][0] == 'wall')
    ok = len(sol) == 1 and all(sp.simplify(v) > 0 for v in sol[0].values())
    print('rows', len(R), 'pair', npair, 'wall', nwall, 'solution', sol)
    # concurrency: every pair row touching the central square 4 has its contact point on the line through c4 along the force
    c4 = (L / 2, L / 2)
    conc = True
    for g, d in R:
        if d[0] == 'pair' and 4 in (d[1], d[2]):
            a, b, k, j = d[1], d[2], d[3], d[4]
            sq = setup(L)
            p = vert(sq[a], k)
            tb = sq[b][2]
            nb = (sp.cos(tb + j * sp.pi / 2), sp.sin(tb + j * sp.pi / 2))
            cross = sp.simplify((p[0] - c4[0]) * nb[1] - (p[1] - c4[1]) * nb[0])
            conc &= (cross == 0)
    print('central square: all stressed lines through its centre:', conc)
    # negative control: L = 27/10 (not the optimum): the corner-centre contacts disappear -> no symmetric stress
    Rn, soln = check(sp.Rational(27, 10))
    neg_ok = not (len(soln) == 1 and all(sp.simplify(v) > 0 for v in soln[0].values()) and
                  sum(1 for r in Rn if r[1][0] == 'pair') == npair)
    print('negative control rejected:', neg_ok, 'pair rows at L=27/10:', sum(1 for r in Rn if r[1][0] == 'pair'))
    sys.exit(0 if (ok and conc and npair == 4 and neg_ok) else 1)


if __name__ == '__main__':
    main()
