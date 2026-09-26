"""Exact (sympy) verification of three explicit configurations used in the S6 note.
(Q) R0-quincunx at L=3+sqrt2: 4 axis corner squares + five 45-deg squares; checks containment, pairwise
    interior-disjointness (SAT with exact algebraic numbers), and the single-square slot bound depth <= (g/2)|sin 2t|.
(C) FULL-RING corner-protrusion equality configuration at L=4+1/sqrt2 (type iii): 12 ring squares (bottom/left first
    slot of full width g), 2x2 axis block in the opposite corner of the inner square, 45-deg square at (1+g/2,1+g/2).
(X) Cross family at L=4+1/sqrt2 (type i).
Exit 0 iff all checks pass; a tampered copy of (C) (diamond shifted by 1/100) must fail (negative control)."""
import sympy as sp, sys, itertools

r2 = sp.sqrt(2)


def verts(c, t):
    x, y = c
    ct, st = sp.cos(t), sp.sin(t)
    return [(sp.nsimplify(x + a * ct - b * st), sp.nsimplify(y + a * st + b * ct)) for a, b in
            ((sp.Rational(1, 2), sp.Rational(1, 2)), (-sp.Rational(1, 2), sp.Rational(1, 2)),
             (-sp.Rational(1, 2), -sp.Rational(1, 2)), (sp.Rational(1, 2), -sp.Rational(1, 2)))]


def axes(t):
    return [(sp.cos(t), sp.sin(t)), (-sp.sin(t), sp.cos(t))]


def disjoint(A, B):
    # A, B = (centre, angle); closed squares with disjoint interiors iff some face normal separates (SAT)
    VA = verts(*A); VB = verts(*B)
    for n in axes(A[1]) + axes(B[1]):
        pa = [sp.simplify(n[0] * v[0] + n[1] * v[1]) for v in VA]
        pb = [sp.simplify(n[0] * v[0] + n[1] * v[1]) for v in VB]
        if sp.simplify(max(pa) - min(pb)) <= 0 or sp.simplify(max(pb) - min(pa)) <= 0:
            return True
    return False


def contained(A, L):
    return all(sp.simplify(v[0]) >= 0 and sp.simplify(v[1]) >= 0 and sp.simplify(L - v[0]) >= 0 and sp.simplify(L - v[1]) >= 0 for v in verts(*A))


def check_packing(S, L, name):
    ok = True
    for i, A in enumerate(S):
        if not contained(A, L):
            print(name, 'containment fails for', i); ok = False
    for i, j in itertools.combinations(range(len(S)), 2):
        if not disjoint(S[i], S[j]):
            print(name, 'overlap', i, j); ok = False
    print(name, 'n=%d L=%s ok=%s' % (len(S), L, ok))
    return ok


h = sp.Rational(1, 2)
q = sp.pi / 4
allok = True
# (Q) quincunx
L = 3 + r2; g = L - 4
S = [((h, h), 0), ((L - h, h), 0), ((h, L - h), 0), ((L - h, L - h), 0)]
S += [((sp.Rational(3, 2), sp.Rational(3, 2)), q), ((L - sp.Rational(3, 2), sp.Rational(3, 2)), q),
      ((sp.Rational(3, 2), L - sp.Rational(3, 2)), q), ((L - sp.Rational(3, 2), L - sp.Rational(3, 2)), q), ((L / 2, L / 2), q)]
allok &= check_packing(S, L, 'Q-quincunx(R0)')
for (c, t) in S[4:]:
    hh = (sp.Abs(sp.cos(t)) + sp.Abs(sp.sin(t))) / 2
    for dep in (1 - (c[1] - hh), 1 - (c[0] - hh), c[1] + hh - (L - 1), c[0] + hh - (L - 1)):
        dep = sp.simplify(dep)
        if dep > 0 and sp.simplify(dep - g / 2 * sp.Abs(sp.sin(2 * t))) > 0:
            print('R0 slot bound violated'); allok = False
print('Q: L = 3+sqrt2 =', sp.N(L, 12), '< U')


def ring(L, bot, top, left, right):
    """ring squares: corners + two edge squares per wall at given lower coordinates (unit intervals)."""
    R = [((h, h), 0), ((L - h, h), 0), ((h, L - h), 0), ((L - h, L - h), 0)]
    R += [((a + h, h), 0) for a in bot] + [((a + h, L - h), 0) for a in top]
    R += [((h, a + h), 0) for a in left] + [((L - h, a + h), 0) for a in right]
    return R


# (C) corner protrusion, L = 4 + 1/sqrt2
L = 4 + 1 / r2; g = L - 4
R = ring(L, [1 + g, 2 + g], [1, 2], [1 + g, 2 + g], [1, 2])
blk = [((g + 1 + h, g + 1 + h), 0), ((g + 2 + h, g + 1 + h), 0), ((g + 1 + h, g + 2 + h), 0), ((g + 2 + h, g + 2 + h), 0)]
D = [((1 + g / 2, 1 + g / 2), q)]
allok &= check_packing(R + blk + D, L, 'C-corner-protrusion')
dep = sp.simplify(1 - (1 + g / 2 - r2 / 2))
print('C: protrusion depth into bottom and left slot =', dep, '= g/2:', sp.simplify(dep - g / 2) == 0)
# negative control: shift the diamond by 1/100 towards the block -> must fail
Dbad = [((1 + g / 2 + sp.Rational(1, 100), 1 + g / 2 + sp.Rational(1, 100)), q)]
neg = check_packing(R + blk + Dbad, L, 'C-tampered(negative control)')
if neg:
    print('NEGATIVE CONTROL FAILED'); allok = False
# (X) cross family
R = ring(L, [1, 2 + g], [1, 2 + g], [1, 2 + g], [1, 2 + g])
inner = [((1 + h, 1 + h), 0), ((L - 1 - h, 1 + h), 0), ((1 + h, L - 1 - h), 0), ((L - 1 - h, L - 1 - h), 0), ((L / 2, L / 2), q)]
allok &= check_packing(R + inner, L, 'X-cross')
print('ALL OK' if allok else 'FAILURE')
sys.exit(0 if allok else 1)
