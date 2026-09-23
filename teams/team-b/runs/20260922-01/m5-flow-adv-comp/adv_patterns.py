"""Independent re-implementation of the case enumeration of M5_THEOREM.tex (Sections 3, 5-8):
patterns (J-sets of the three pinned squares and the multiset of extras' J-sets), the exact
line capacities of Lemma 'line capacity', and the pair vectors of Lemma 'pair reduction'.
NO producer code is imported.  NO monotone pruning: every multiset is generated and tested.

Definitions used (from the tex, re-derived):
  * J(T) = lines in the open window K_R(T) = {chord > R}, of length ell_R(w_T) < ell_R(w_delta)
    <= 2*lRin.  Lines in it are consecutive in the merged order (fixed for every c in the
    window, checked in adv_kernel) and include a q- and an r-line (F2).  A consecutive run
    L_i..L_j is admitted iff it has >= 2 lines and  min_c (L_j(c) - L_i(c)) < 2*lRin  (exact,
    linear in c).  (Runs failing this cannot lie in an open interval of length < 2*lRin.)
  * pinned squares: J(P1) >= {r3,q1}, J(P2) >= {r2,q2}, J(P3) >= {r1,q3} (F3); pin filter of
    certify_refined (tex Sec. 'refined'): L in J needs dist([Pm,Pp], LINT[L]) < lRin, L not in J
    needs maxdist >= lRout.  Option 'nopin' disables the filter (certify_m6 universe).
  * n_H: pinned H-chords q1 (P1), r2, q2 (P2), r1 (P3); every other incidence L in J(T) of a T
    square is a chord > R.  cap(L) = max n >= 0 with H(n+n_H) + R n_R < V (n_R >= 1), <= V
    (n_R = 0); pattern dead if n = 0 already fails.
  * cases = pair vectors a in Z_{>=0}^7 with sum 17-m and a_{k-1} + a_k <= cap(L_k) (k=0..7,
    a_{-1} = a_7 = 0).  A pattern survives iff it has at least one case.
"""
import sys, json, time
from fractions import Fraction as F
from itertools import product, combinations_with_replacement
import adv_kernel as AK

V = AK.V
NH = [0, 0, 1, 1, 1, 1, 0, 0]
MAND = {0: {1, 2}, 1: {3, 4}, 2: {5, 6}}          # P1: r3,q1 ; P2: r2,q2 ; P3: r1,q3
HLINES = {0: {2}, 1: {3, 4}, 2: {5}}              # P1: q1 ; P2: r2,q2 ; P3: r1


def universe(K, mode='geo'):
    """mode 'geo': exact span filter (default).  mode 'len4': every run of 2..4 lines (the
    producer's universe C.INTS, justified in certify_m5 only by 'five lines span 2S >= 1')."""
    out = []
    for i in range(8):
        for j in range(i + 1, 8):
            (ai, si), (aj, sj) = K['lines'][i], K['lines'][j]
            span = min((aj + sj * c) - (ai + si * c) for c in (K['c_lo'], K['c_hi']))
            has_q = any(AK.IS_Q[t] for t in range(i, j + 1))
            has_r = any(not AK.IS_Q[t] for t in range(i, j + 1))
            keep = span < 2 * K['lRin'] if mode == 'geo' else j - i + 1 <= 4
            if has_q and has_r and keep:
                out.append(tuple(range(i, j + 1)))
    return out


def interval_dist(a, b, c, d):
    """min and max of |x-y| for x in [a,b], y in [c,d]."""
    mn = max(F(0), c - b, a - d)
    mx = max(abs(b - c), abs(d - a))
    return mn, mx


def pin_options(K, U, use_pin=True):
    opts = []
    for k in range(3):
        lst = []
        for J in U:
            if not MAND[k] <= set(J):
                continue
            ok = True
            if use_pin:
                for L in range(8):
                    mn, mx = interval_dist(K['Pm'][k], K['Pp'][k], *K['LINT'][L])
                    if L in J and mn >= K['lRin']:
                        ok = False
                    if L not in J and mx < K['lRout']:
                        ok = False
            if ok:
                lst.append(J)
        opts.append(lst)
    return opts


def cap_line(K, nH, nR):
    H, R = K['H'], K['R']
    n = -1
    while True:
        tot = H * (n + 1 + nH) + R * nR
        fits = tot < V if nR > 0 else tot <= V
        if not fits:
            return n if n >= 0 else None
        n += 1


def pair_vectors(caps, nA):
    """all a (7-tuple) with sum nA and a_{k-1}+a_k <= caps[k]; plain nested enumeration."""
    res = []
    def rec(k, acc, rem):
        if k == 7:
            if rem == 0 and acc[6] <= caps[7]:
                res.append(tuple(acc))
            return
        prev = acc[k - 1] if k > 0 else 0
        top = min(caps[k] - prev, rem)
        for v in range(top + 1):
            rec(k + 1, acc + [v], rem - v)
    rec(0, [], nA)
    return res


def base_nR(Js3):
    nR = [0] * 8
    for k in range(3):
        for L in Js3[k]:
            if L not in HLINES[k]:
                nR[L] += 1
    return nR


def enumerate_cases(K, m, use_pin=True, keep=True, mode='geo'):
    """returns (patterns dict key->caps, cases list of (key, a)) ; key = (J1,J2,J3,extras)."""
    U = universe(K, mode)
    opts = pin_options(K, U, use_pin)
    nA = 17 - m
    memo = {}
    pats = {}
    ncases = 0
    cases = [] if keep else None
    for J1, J2, J3 in product(*opts):
        b0 = base_nR((J1, J2, J3))
        for ex in combinations_with_replacement(U, m - 3):
            nR = list(b0)
            for J in ex:
                for L in J:
                    nR[L] += 1
            key_nR = tuple(nR)
            if key_nR not in memo:
                caps = [cap_line(K, NH[L], nR[L]) for L in range(8)]
                if any(cp is None for cp in caps):
                    memo[key_nR] = (None, [])
                else:
                    memo[key_nR] = (tuple(caps), pair_vectors(caps, nA))
            caps, avs = memo[key_nR]
            if avs:
                key = (J1, J2, J3, ex)
                pats[key] = caps
                ncases += len(avs)
                if keep:
                    for a in avs:
                        cases.append((key, a))
    return {'universe': U, 'pin_options': opts, 'patterns': pats, 'ncases': ncases, 'cases': cases}


def fmt(J):
    return [AK.NAMES[L] for L in J]


if __name__ == '__main__':
    row, m = sys.argv[1], int(sys.argv[2])
    use_pin = 'nopin' not in sys.argv[3:]
    mode = 'len4' if 'len4' in sys.argv[3:] else 'geo'
    K = AK.row_constants(row)
    assert K['ok']
    t0 = time.time()
    res = enumerate_cases(K, m, use_pin, keep=False, mode=mode)
    print(row, 'm=%d' % m, 'pin' if use_pin else 'nopin', mode, 'universe', [''.join(fmt(J)) for J in res['universe']])
    print('  pinned options', [[''.join(fmt(J)) for J in o] for o in res['pin_options']])
    print('  patterns', len(res['patterns']), 'cases', res['ncases'], 'secs', round(time.time() - t0, 1))
