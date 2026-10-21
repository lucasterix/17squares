"""xaudit-fourteen-core: independent exhaustive enumeration of two-phase token
patterns for fourteen tokens on the 4x4 board (audit of C14-TOK (c),(h)).

Written from the definitions only (the producer's tok14_enum.py was read but
is NOT imported).  Different algorithm: per hole pair at (a1,b1), a depth-first
search over tokens assigns (k_i(a2), l_i(b2)) with 0 <= k_i(a2) <= k_i(a1),
0 <= l_i(b2) <= l_i(b1), keeping the occupied cells distinct in each of the
three other phase pairs (a2,b1), (a1,b2), (a2,b2).

Model U (unordered): exactly the conditions above (necessary for any generic
a1<a2, b1<b2 of fourteen interior-disjoint cores: Lemma counts of FOURTEEN.tex,
which I re-derived: indices nonincreasing, cells distinct at generic pairs).
Model O (ordered): additionally, two tokens in a common row at b1 or at b2
have the same strict column order at a1 and a2, and two tokens in a common
column at a1 or a2 have the same strict row order at b1 and b2.  (Proof of
validity: two disjoint open axis-parallel cores meeting one horizontal line
have disjoint x-intervals, so every probe of the left one is left of every
probe of the right one.)

Checks, for every pattern of both models:
  (c) no token has k decrease AND l decrease;
  (h) K(a1)!=K(a2) and L(b1)!=L(b2)  ==>  K(a1),K(a2) share an element and
      L(b1),L(b2) share an element;
  and additionally the stronger statement proved by hand in REPORT.md:
  (h') K(a1)!=K(a2) ==> L(b1),L(b2) share an element (and symmetrically).
Reports pattern counts (the producer reports 3932 unordered / 1560 ordered).

Replay: /opt/homebrew/bin/python3 xa_enum.py
Expected last line: XA_ENUM PASS
"""
import itertools
import json
import os
from collections import Counter

CELLS = [(k, l) for k in range(4) for l in range(4)]


def missing(cells, coord):
    c = Counter(x[coord] for x in cells)
    out = []
    for v in range(4):
        out += [v] * (4 - c[v])
    return tuple(out)


def run(ordered):
    total = 0
    viol_c = 0
    viol_h = 0
    viol_hp = 0
    maxmovk = 0
    maxmovl = 0
    both_change = 0
    for holes in itertools.combinations(CELLS, 2):
        toks = [c for c in CELLS if c not in holes]
        # order tokens: small index first (fewest options)
        toks.sort(key=lambda c: (c[0] + c[1], c))
        n = len(toks)
        assign = [None] * n
        occ21, occ12, occ22 = set(), set(), set()
        sols = []

        def dfs(t):
            if t == n:
                sols.append(list(assign))
                return
            k1, l1 = toks[t]
            for k2 in range(k1 + 1):
                c21 = (k2, l1)
                if c21 in occ21:
                    continue
                for l2 in range(l1 + 1):
                    c12 = (k1, l2)
                    c22 = (k2, l2)
                    if c12 in occ12 or c22 in occ22:
                        continue
                    occ21.add(c21); occ12.add(c12); occ22.add(c22)
                    assign[t] = (k2, l2)
                    dfs(t + 1)
                    occ21.discard(c21); occ12.discard(c12); occ22.discard(c22)
            assign[t] = None

        dfs(0)
        for sol in sols:
            k1s = [c[0] for c in toks]
            l1s = [c[1] for c in toks]
            k2s = [s[0] for s in sol]
            l2s = [s[1] for s in sol]
            if ordered:
                ok = True
                for i in range(n):
                    for j in range(i + 1, n):
                        for (li, lj) in ((l1s[i], l1s[j]), (l2s[i], l2s[j])):
                            if li == lj and ((k1s[i] < k1s[j]) != (k2s[i] < k2s[j])):
                                ok = False
                        for (ki, kj) in ((k1s[i], k1s[j]), (k2s[i], k2s[j])):
                            if ki == kj and ((l1s[i] < l1s[j]) != (l2s[i] < l2s[j])):
                                ok = False
                        if not ok:
                            break
                    if not ok:
                        break
                if not ok:
                    continue
            total += 1
            c11 = list(zip(k1s, l1s)); c21 = list(zip(k2s, l1s))
            c12 = list(zip(k1s, l2s)); c22 = list(zip(k2s, l2s))
            for cfg in (c11, c21, c12, c22):
                assert len(set(cfg)) == 14
            K1, K2 = missing(c11, 0), missing(c21, 0)
            L1, L2 = missing(c11, 1), missing(c12, 1)
            assert missing(c12, 0) == K1 and missing(c22, 0) == K2
            assert missing(c21, 1) == L1 and missing(c22, 1) == L2
            # sorted monotonicity (part (a)) as a consistency check
            assert K1[0] <= K2[0] and K1[1] <= K2[1] and L1[0] <= L2[0] and L1[1] <= L2[1]
            movk = sum(1 for i in range(n) if k2s[i] < k1s[i])
            movl = sum(1 for i in range(n) if l2s[i] < l1s[i])
            maxmovk = max(maxmovk, movk)
            maxmovl = max(maxmovl, movl)
            if any(k2s[i] < k1s[i] and l2s[i] < l1s[i] for i in range(n)):
                viol_c += 1
            kch, lch = K1 != K2, L1 != L2
            if kch and lch:
                both_change += 1
                if not (set(K1) & set(K2) and set(L1) & set(L2)):
                    viol_h += 1
            if kch and not (set(L1) & set(L2)):
                viol_hp += 1
            if lch and not (set(K1) & set(K2)):
                viol_hp += 1
    return {"patterns": total, "both_K_and_L_change": both_change,
            "violations_c": viol_c, "violations_h": viol_h, "violations_h_strong": viol_hp,
            "max_col_moving_tokens": maxmovk, "max_row_moving_tokens": maxmovl}


def main():
    res = {"unordered": run(False), "ordered": run(True)}
    for name, r in res.items():
        print(name, r)
        assert r["violations_c"] == 0 and r["violations_h"] == 0 and r["violations_h_strong"] == 0
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "xa_enum.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    print("XA_ENUM PASS")


if __name__ == "__main__":
    main()
