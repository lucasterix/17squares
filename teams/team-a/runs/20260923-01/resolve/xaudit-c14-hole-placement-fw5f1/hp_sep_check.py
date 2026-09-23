"""Resolver fw5f1 (HP-CLASS objection): exact checks, standard library, fractions.Fraction only.

Parts (all exact unless labelled otherwise):
  P1  constants: V = 4s+d, 64/65 > s (Lemma S threshold), s*65/64 < 1 (auditor's variant bound).
  P2  core-level witness: fourteen pairwise disjoint open s-cores in [0,V]^2 that satisfy every
      property C14-TOK (a),(b),(c),(d),(e),(g) asserts, yet the hole of row 0 jumps from column 0 to
      column 2 at one breakpoint (two same-row tokens with p_i - p_j = s slide together).  So the
      step 'one token one column left, i.e. one hole one column right' does NOT follow from the
      cited core-level facts.  The corresponding tilt-0 unit squares overlap (Lemma S excludes it).
  P3  exhaustive row dynamics (rows with 2 or 3 tokens, 4 columns, every before-state, every slide
      set): (i) every transition in which some sliding token enters a cell occupied just before
      contains two sliders from adjacent columns (Lemma R's reduction); (ii) under Lemma R every
      sorted hole moves by 0 or +1, the order is kept, and a 3-token row has <= 1 slider;
      (iii) without Lemma R there are transitions with a jump of >= 2 (listed count).
  P4  negative control (E1): Lemma S on every pair of near-axis squares of Team B's exact rational
      E1 at L = V (git show 49d4f23:...), exact; and on the archived 60-digit E1 at L = U (decimals
      read as exact rationals; numerical control).
  P5  sanity (not proof): the closed axis-parallel square of side 64/65 lies in exact rational
      rotations of the unit square with tilt <= 1/64 (tan-half-angle rationals).
usage: /opt/homebrew/bin/python3 hp_sep_check.py      (expected last line: HP_SEP_CHECK PASS)
"""
from fractions import Fraction as F
from itertools import combinations
import json, subprocess, os

GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..', '..'))

s = F(3937, 4000); d = F(3693, 5000); V = F(11689, 2500); h = s - d
C64 = F(64, 65)


def p1():
    assert V == 4 * s + d
    assert C64 > s and C64 - s == F(19, 52000)          # 256000 > 255905
    assert s * F(65, 64) < 1 and s * F(65, 64) == F(255905, 256000)
    print('P1 constants: 64/65 - s =', C64 - s, '; s*65/64 =', s * F(65, 64), '< 1')


# ---------------------------------------------------------------- P2 core-level witness
def band_index(x):
    """column index of an open core (x, x+s) at generic phase: returns ('fixed',k) or ('slide',k,beta)."""
    for k in range(5):
        if k * s <= x <= k * s + d:
            return ('fixed', k)
    for k in range(4):
        if k * s + d < x < (k + 1) * s:
            return ('slide', k, x - k * s)
    raise AssertionError('core outside [0,V]')


def index_at(x, a):
    """the unique k in 0..3 with a+ks in (x, x+s), a generic (exact)."""
    ks = [k for k in range(4) if x < a + k * s < x + s]
    assert len(ks) == 1, (x, a, ks)
    return ks[0]


def p2():
    beta = (d + s) / 2                                # breakpoint phase, inside I = (d,s)
    cores = []                                        # (name, p, q): open core (p,p+s)x(q,q+s)
    cores += [('j', beta, 0 * s), ('i', beta + s, 0 * s), ('o', 3 * s, 0 * s)]   # row 0: 3 tokens
    cores += [('r1c%d' % k, k * s, 1 * s) for k in range(3)]                     # row 1: 3 tokens
    cores += [('r%dc%d' % (l, k), k * s, l * s) for l in (2, 3) for k in range(4)]
    assert len(cores) == 14
    for _, p, q in cores:                             # closure of each core in [0,V]^2
        assert 0 <= p and p + s <= V and 0 <= q and q + s <= V
    for (_, p1_, q1_), (_, p2_, q2_) in combinations(cores, 2):   # open cores pairwise disjoint
        assert p1_ + s <= p2_ or p2_ + s <= p1_ or q1_ + s <= q2_ or q2_ + s <= q1_
    # TOK(e): every core is fixed or a slider with breakpoint in I; record the data
    kinds = {n: band_index(p) for n, p, _ in cores}
    rkinds = {n: band_index(q) for n, _, q in cores}
    assert all(r[0] == 'fixed' for r in rkinds.values())          # Lambda constant (case X)
    sliders = [n for n, k in kinds.items() if k[0] == 'slide']
    assert sorted(sliders) == ['i', 'j'] and kinds['i'][2] == kinds['j'][2] == beta
    am, ap = beta - F(1, 100), beta + F(1, 100)       # generic phases on both sides
    b = (d + s) / 2 + F(1, 70)                        # a generic row phase
    assert d < am < beta < ap < s and d < b < s
    holes = {}
    for a in (am, ap):
        cells = [(index_at(p, a), index_at(q, b)) for _, p, q in cores]
        assert len(set(cells)) == 14                  # distinct cells (Lemma counts)
        colcount = [sum(1 for c in cells if c[0] == k) for k in range(4)]
        assert max(colcount) <= 4
        H = sorted(set((k, l) for k in range(4) for l in range(4)) - set(cells))
        K = sorted(k for k in range(4) for _ in range(4 - colcount[k]))
        assert sum(c[0] for c in cells) == 24 - sum(K)                # TOK(a) sum identity
        holes[a] = (H, K)
    (Hm, Km), (Hp, Kp) = holes[am], holes[ap]
    assert Hm == [(0, 0), (3, 1)] and Hp == [(2, 0), (3, 1)]          # hole of row 0 jumps 0 -> 2
    assert Km == [0, 3] and Kp == [2, 3] and Km[0] <= Kp[0] and Km[1] <= Kp[1]   # TOK(a) monotone
    # TOK(b): full rows 2,3 have constant columns (all fixed); TOK(c): no token changes both indices;
    # TOK(d): both sliders have the constant row 0, and 0 lies in Lambda(b) = rows of the holes
    assert all(kinds[n][0] == 'fixed' for n, _, q in cores if q >= 2 * s)
    assert rkinds['i'] == rkinds['j'] == ('fixed', 0) and 0 in [l for _, l in Hm] and 0 in [l for _, l in Hp]
    assert sorted(l for _, l in Hm) == sorted(l for _, l in Hp) == [0, 1]      # Lambda constant
    # the tilt-0 unit squares centred at the core centres of i and j overlap (interiors meet):
    ci = (beta + s + s / 2, s / 2); cj = (beta + s / 2, s / 2)
    dx, dy = ci[0] - cj[0], ci[1] - cj[1]
    assert dx == s and dy == 0 and abs(dx) < 1 and abs(dy) < 1        # axis-parallel unit squares overlap
    assert max(abs(dx), abs(dy)) < C64                                  # Lemma S violated -> excluded
    print('P2 core-level witness: holes', Hm, '->', Hp, '; K', Km, '->', Kp,
          '; TOK(a)-(e),(g) data hold; tilt-0 squares i,j overlap (Chebyshev distance s < 64/65)')


# ---------------------------------------------------------------- P3 exhaustive row dynamics
def p3():
    n_trans = n_R = n_jump = 0
    for n in (2, 3):
        for before in combinations(range(4), n):     # sorted token columns (tokens labelled by order)
            for m in range(1, n + 1):
                for S in combinations(range(n), m):  # sliding tokens
                    if any(before[t] == 0 for t in S):
                        continue                     # column 0 cannot slide further left
                    after = [before[t] - (1 if t in S else 0) for t in range(n)]
                    if len(set(after)) < n:
                        continue                     # distinct cells after the breakpoint
                    n_trans += 1
                    occupied = set(before)
                    violates_R = any(before[t] - 1 in occupied for t in S)
                    adj_pair = any(before[t] - before[u] == 1 for t in S for u in S)
                    if violates_R:                   # (i) the occupant must itself slide: adjacent pair
                        assert adj_pair, (before, S)
                    Hb = sorted(set(range(4)) - set(before))
                    Ha = sorted(set(range(4)) - set(after))
                    moves = [y - x for x, y in zip(Hb, Ha)]
                    if not violates_R:
                        n_R += 1
                        assert all(mv in (0, 1) for mv in moves), (before, S, Hb, Ha)
                        for x, y in zip(Hb, Ha):     # each moved hole went to a vacated cell
                            assert x == y or (y == x + 1 and x + 1 in occupied)
                        if n == 3:
                            assert m == 1            # one hole, one slider per breakpoint
                        if n == 2 and m == 2:
                            assert before == (1, 3)  # simultaneous only from columns 2 apart
                    else:
                        if any(mv >= 2 for mv in moves):
                            n_jump += 1
    assert n_jump > 0
    print('P3 row dynamics: %d admissible transitions, %d satisfy Lemma R (all unit hole moves, order kept),'
          ' %d without Lemma R have a hole jump >= 2 (each has adjacent sliders)' % (n_trans, n_R, n_jump))


# ---------------------------------------------------------------- P4 negative control E1
DELTA_LO = F(1, 64) - F(1, 64) ** 3 / 6              # sin(1/64) >= this (alternating Taylor)
DELTA_HI = F(1, 64)                                   # sin(1/64) <= this


def classify_tilt(c, sn):
    m = min(abs(c), abs(sn))                          # = sin(unsigned tilt) * sqrt(c^2+sn^2)
    # exact: sin t = m / sqrt(c^2+sn^2); compare m^2 with delta^2 (c^2+sn^2)
    n2 = c * c + sn * sn
    if m * m <= DELTA_LO ** 2 * n2:
        return 'near'
    if m * m > DELTA_HI ** 2 * n2:
        return 'far'
    return 'border'


def lemma_s_on(squares, label):
    near = []
    for q in squares:
        cl = classify_tilt(q['cos'], q['sin'])
        assert cl != 'border', label
        if cl == 'near':
            near.append(q)
    worst = None
    for a, b in combinations(near, 2):
        cheb = max(abs(a['x'] - b['x']), abs(a['y'] - b['y']))
        assert cheb >= C64, (label, cheb)
        worst = cheb if worst is None or cheb < worst else worst
    print('P4 %s: %d near-axis squares, min pairwise Chebyshev centre distance %.6f >= 64/65 = %.6f'
          % (label, len(near), float(worst), float(C64)))


def p4():
    raw = subprocess.run([GIT, '-C', ROOT, 'show',
                          '49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json'],
                         capture_output=True, text=True, check=True).stdout
    dat = json.loads(raw)
    assert F(dat['L']) == V
    sq = [{k: F(v[k]) for k in ('x', 'y', 'cos', 'sin')} for v in dat['squares']]
    assert len(sq) == 17 and all(q['cos'] ** 2 + q['sin'] ** 2 == 1 for q in sq)
    lemma_s_on(sq, 'E1 exact rational at L=V (Team B 49d4f23)')
    dat2 = json.load(open(os.path.join(ROOT, 'archive', 'legacy_workspace', 'candidate_data.json')))
    sq2 = [{k: F(v[k]) for k in ('x', 'y', 'cos', 'sin')} for v in dat2['squares']]
    assert len(sq2) == 17
    lemma_s_on(sq2, 'E1 60-digit decimals at L=U (numerical control)')


# ---------------------------------------------------------------- P5 sanity of the inscribed square
def p5():
    r = C64 / 2
    cnt = 0
    for num in range(0, 129):                         # tan(phi/2) = num/16384 -> phi <= ~0.0157
        u = F(num, 16384)
        c, sn = (1 - u * u) / (1 + u * u), 2 * u / (1 + u * u)
        # phi = 2 atan(u) <= 2u <= 2*128/16384 = 1/64
        assert 2 * u <= F(1, 64)
        for (ex, ey) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            x, y = ex * r, ey * r
            assert abs(c * x + sn * y) <= F(1, 2) and abs(-sn * x + c * y) <= F(1, 2)
            cnt += 1
    print('P5 sanity (sampled, not proof): %d corner tests of the side-64/65 square inside rotated squares' % cnt)


if __name__ == '__main__':
    p1(); p2(); p3(); p4(); p5()
    print('HP_SEP_CHECK PASS')
