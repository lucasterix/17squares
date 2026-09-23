"""Coverage bookkeeping checks for Sec. 10 of M5_THEOREM.tex (and claim.json 'coverage_gain').
Adversary m5-flow-adv-proof.  Stdlib only; exact Fractions; own kernel (indep_rows.py).

C1 FC1 threshold: FC1 gives L >= 2 + 3/w(t_max).  At L <= V it excludes exactly t_max < beta*,
   w(beta*) = 3/(V-2).  Check exactly: 7.4516 deg < beta* < 7.4517 deg.
C2 Example (i) ('t_max in (8.17, 8.28] deg with 5 <= n_{1/64 rad} <= 12: entirely new'):
   exhibit a tilt multiset in that set which RP4 (row F6: t_max <= 8.20 deg, n_{4 deg} <= 4)
   already excludes, so it is NOT in M minus (FC1 u RP4 u MP6 u MP7); evaluate the written
   'exact difference' formula on it (must be False) and the example predicate (True).
C3 Examples (ii), (iii), converse example: evaluated on concrete multisets with the formula.
C4 E1 negative control: folded tilts of archive/legacy_workspace/candidate_data.json (60-digit
   decimals read as exact rationals): number of tilts > beta_k and > delta_k for every row.
Replay: python indep_coverage.py -> 'INDEP COVERAGE OK ...'
"""
import json
from fractions import Fraction as F
from pathlib import Path
import indep_rows as IR

V = IR.V


def tan_bounds_deg(d):
    (cl, ch), (sl, sh) = IR.cs_bounds(F(d), 'deg')
    return sl / ch, sh / cl


def w_bounds_deg(d):
    (cl, ch), (sl, sh) = IR.cs_bounds(F(d), 'deg')
    return cl + sl, ch + sh


# C1
target = 3 / (V - 2)
assert w_bounds_deg('7.4516')[1] < target < w_bounds_deg('7.4517')[0]
print('C1: FC1 excludes t_max < beta* with 7.4516 < beta* < 7.4517 deg (exact)')

# rows (delta in degrees; F1 in rad), beta, N
ROWS = [(('rad', F(1, 64)), F('8.28'), 12), (('deg', F('0.5')), F('8.28'), 9), (('deg', F(2)), F('8.27'), 9),
        (('deg', F(3)), F('8.24'), 9), (('deg', F('3.5')), F('8.23'), 9), (('deg', F(4)), F('8.2'), 9),
        (('deg', F('4.1')), F('8.16'), 9), (('deg', F('4.2')), F('8.12'), 9), (('deg', F('4.3')), F('8.08'), 9),
        (('deg', F('4.4')), F('8.04'), 9), (('deg', F('4.5')), F('8.01'), 9), (('deg', F('4.6')), F('7.97'), 9),
        (('deg', F('4.7')), F('7.76'), 9)]
DEG_PER_RAD_LO = 180 / IR.PI_HI


def deg(delta):
    unit, v = delta
    return v if unit == 'deg' else None


def n_above(tilts_deg, thr):
    """tilts given in degrees (exact rationals); thr = ('deg', v) or ('rad', v)."""
    unit, v = thr
    if unit == 'deg':
        return sum(1 for t in tilts_deg if t > v)
    lo, hi = v * 180 / IR.PI_HI, v * 180 / IR.PI_LO     # enclosure of the threshold in degrees
    assert all(t > hi or t <= lo for t in tilts_deg)    # decidable for the test multisets
    return sum(1 for t in tilts_deg if t > hi)


def in_M(T):
    tm = max(T)
    return any(tm <= be and n_above(T, de) <= N for de, be, N in ROWS)


def in_RP4(T):
    tm = max(T)
    return any(tm <= be and n_above(T, de) <= 4 for de, be, N in ROWS)


def in_MP(T):
    tm = max(T)
    return (tm <= F('8.17') and n_above(T, ('deg', F('4.8'))) <= 5) or \
           (tm <= F('7.82') and n_above(T, ('deg', F('5.25'))) <= 6)


def in_FC1_stated(T):          # the set used in Sec. 10 (subset of the true FC1 exclusion)
    return max(T) <= F('7.4516')


def written_difference(T):
    """Sec. 10 'Exact difference' formula, transcribed."""
    tm = max(T)
    for de, be, N in ROWS:
        if F('7.4516') < tm <= be and 5 <= n_above(T, de) <= N:
            c1 = tm > F('8.17') or n_above(T, ('deg', F('4.8'))) >= 6
            c2 = tm > F('7.82') or n_above(T, ('deg', F('5.25'))) >= 7
            c3 = all(n_above(T, dj) >= 5 for dj, bj, Nj in ROWS if bj >= tm)
            if c1 and c2 and c3:
                return True
    return False


def true_difference(T):
    return in_M(T) and not (in_FC1_stated(T) or in_RP4(T) or in_MP(T))


# C2: one tilt 8.18 deg, four tilts 1 deg (> 1/64 rad ~ 0.8952 deg), twelve 0
T_i = [F('8.18')] + [F(1)] * 4 + [F(0)] * 12
ex_i = F('8.17') < max(T_i) <= F('8.28') and 5 <= n_above(T_i, ('rad', F(1, 64))) <= 12
assert ex_i and in_M(T_i) and in_RP4(T_i)
assert not written_difference(T_i) and not true_difference(T_i)
print('C2: T=(8.18, 1,1,1,1, 0 x12) deg satisfies example (i) but lies in RP4 row F6 -> example (i) FALSE;'
      ' the written formula correctly excludes it')

# C3
T_ii = [F('8.1')] * 8 + [F(4)] * 9          # eight in (5.25, 8.16], nine below 4.1
T_iii = [F('7.7')] * 7 + [F('4.6')] * 10     # seven > 5.25, <= 9 above 4.7 (row F13)
T_conv = [F('8.1')] * 5 + [F('4.75')] * 12   # five in (4.8, 8.17], twelve in (4.7, 4.8]
for name, T in (('ii', T_ii), ('iii', T_iii)):
    assert written_difference(T) and true_difference(T), name
assert in_MP(T_conv) and not in_M(T_conv)
print('C3: examples (ii), (iii) confirmed new (formula and set difference agree); converse example confirmed')

# C4: E1
root = Path(__file__).resolve().parents[5]
data = json.loads((root / 'archive' / 'legacy_workspace' / 'candidate_data.json').read_text())
res = []
for de, be, N in ROWS:
    tb_hi = tan_bounds_deg(be)[1]
    if de[0] == 'rad':
        (cl, ch), (sl, sh) = IR.cs_bounds(de[1], 'rad'); td_hi = sh / cl
    else:
        td_hi = tan_bounds_deg(de[1])[1]
    nb = nd = 0
    for q in data['squares']:
        c, s = abs(F(q['cos'])), abs(F(q['sin']))
        lo, hi = min(c, s), max(c, s)
        nb += lo > tb_hi * hi
        nd += lo > td_hi * hi
    res.append((nd, nb))
    assert nb >= 1                    # some tilt > beta_k: E1 outside {t_max <= beta_k}
print('C4: E1 (tilts > delta_k, tilts > beta_k) per row:', res)
print('INDEP COVERAGE OK')
