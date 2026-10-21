"""Exhaustive enumeration of two-phase token patterns for fourteen tokens on
the 4x4 board (combinatorial part of TEAM-A-R02-C14-TOK).

Model (necessary conditions for any two generic phases a1<a2 and b1<b2 of
a packing with fourteen near-axis cores, see FOURTEEN.tex section 1):
  token i has column k_i(a1) >= k_i(a2) and row l_i(b1) >= l_i(b2);
  at each of the four phase pairs the fourteen cells are distinct.
Two models are enumerated: "unordered" (only the conditions above) and
"ordered" (additionally, two tokens that share a row at some b_y keep the same
strict column order at a1 and a2 -- their cores are disjoint and meet a common
horizontal probe, so their x-intervals are disjoint and ordered -- and
symmetrically for columns).  Both are valid necessary conditions; the
conclusions are asserted in BOTH models.
The script enumerates ALL such patterns (exact integers) and reports:
  - number of patterns, and number with K and Lambda both changing;
  - whether some token can change BOTH indices;
  - maximal numbers of column-changing / row-changing tokens;
  - the checks of Theorem T14-TOK (a)-(d) on every pattern.

Replay:  /opt/homebrew/bin/python3 tok14_enum.py
Expected last line: TOK14_ENUM PASS
"""
import itertools
import json
import os
from collections import Counter

CELLS = [(k, l) for k in range(4) for l in range(4)]


def line_shifts(positions, ordered):
    """All decreasing re-assignments of sorted distinct positions (each new
    position <= old, >= 0, pairwise distinct); if `ordered`, also strictly
    increasing (order preserved)."""
    res = []
    ranges = [range(0, p + 1) for p in positions]
    for new in itertools.product(*ranges):
        if ordered:
            ok = all(new[i] < new[i + 1] for i in range(len(new) - 1))
        else:
            ok = len(set(new)) == len(new)
        if ok:
            res.append(tuple(p - q for p, q in zip(positions, new)))
    return res


def enumerate_model(ordered):
    total = 0
    both_vary = 0
    token_both = 0
    max_colmov = 0
    max_rowmov = 0
    typestats = Counter()
    example_both = None
    all_share = True
    for holes in itertools.combinations(CELLS, 2):
        occ = [c for c in CELLS if c not in holes]
        idx = {c: i for i, c in enumerate(occ)}
        rows = {l: sorted(k for (k, ll) in occ if ll == l) for l in range(4)}
        cols = {k: sorted(l for (kk, l) in occ if kk == k) for k in range(4)}
        row_opts = {l: line_shifts(rows[l], ordered) for l in range(4)}
        col_opts = {k: line_shifts(cols[k], ordered) for k in range(4)}
        for rsel in itertools.product(*[row_opts[l] for l in range(4)]):
            dk = [0] * 14
            for l in range(4):
                for k, s in zip(rows[l], rsel[l]):
                    dk[idx[(k, l)]] = s
            for csel in itertools.product(*[col_opts[k] for k in range(4)]):
                dl = [0] * 14
                for k in range(4):
                    for l, s in zip(cols[k], csel[k]):
                        dl[idx[(k, l)]] = s
                # the four configurations
                conf = {}
                ok = True
                for ax in (0, 1):
                    for by in (0, 1):
                        cells = [(c[0] - ax * dk[i], c[1] - by * dl[i]) for i, c in enumerate(occ)]
                        if len(set(cells)) != 14:
                            ok = False
                            break
                        conf[(ax, by)] = cells
                    if not ok:
                        break
                if not ok:
                    continue
                # order preservation for tokens sharing a row at b2 (b1 handled by row_opts)
                for i in (range(14) if ordered else ()):
                    for j in range(i + 1, 14):
                        ci, cj = conf[(0, 1)][i], conf[(0, 1)][j]
                        if ci[1] == cj[1]:
                            o1 = conf[(0, 1)][i][0] < conf[(0, 1)][j][0]
                            o2 = conf[(1, 1)][i][0] < conf[(1, 1)][j][0]
                            if o1 != o2:
                                ok = False
                        if ci[0] == cj[0]:  # share a column at a1 -> checked by col_opts; a2:
                            pass
                        di, dj = conf[(1, 0)][i], conf[(1, 0)][j]
                        if di[0] == dj[0]:
                            o1 = conf[(1, 0)][i][1] < conf[(1, 0)][j][1]
                            o2 = conf[(1, 1)][i][1] < conf[(1, 1)][j][1]
                            if o1 != o2:
                                ok = False
                if not ok:
                    continue
                total += 1
                # missing multisets
                def miss(cells, coord):
                    cnt = Counter(c[coord] for c in cells)
                    return tuple(sorted(sum([[x] * (4 - cnt[x]) for x in range(4)], [])))
                K1, K2 = miss(conf[(0, 0)], 0), miss(conf[(1, 0)], 0)
                L1, L2 = miss(conf[(0, 0)], 1), miss(conf[(0, 1)], 1)
                assert K1 == miss(conf[(0, 1)], 0) and K2 == miss(conf[(1, 1)], 0)
                assert L1 == miss(conf[(1, 0)], 1) and L2 == miss(conf[(1, 1)], 1)
                # T14-TOK (b): sorted missing indices nondecreasing
                assert K1[0] <= K2[0] and K1[1] <= K2[1] and L1[0] <= L2[0] and L1[1] <= L2[1]
                # T14-TOK (a),(c): tokens in a full row at b_y have constant column
                for by in (0, 1):
                    cnt = Counter(c[1] for c in conf[(0, by)])
                    for i, c in enumerate(conf[(0, by)]):
                        if cnt[c[1]] == 4:
                            assert dk[i] == 0
                for ax in (0, 1):
                    cnt = Counter(c[0] for c in conf[(ax, 0)])
                    for i, c in enumerate(conf[(ax, 0)]):
                        if cnt[c[0]] == 4:
                            assert dl[i] == 0
                if K1 != K2 and L1 != L2:
                    both_vary += 1
                    if not (set(K1) & set(K2) and set(L1) & set(L2)):
                        all_share = False
                nb = sum(1 for i in range(14) if dk[i] > 0 and dl[i] > 0)
                if nb:
                    token_both += 1
                    if example_both is None:
                        example_both = {"holes_a1b1": holes, "dk": dk, "dl": dl, "occ": occ}
                max_colmov = max(max_colmov, sum(1 for x in dk if x))
                max_rowmov = max(max_rowmov, sum(1 for x in dl if x))
                typestats[("Kchange" if K1 != K2 else "Kconst", "Lchange" if L1 != L2 else "Lconst")] += 1
    return {
        "patterns": total,
        "patterns_K_and_Lambda_both_change": both_vary,
        "patterns_with_a_token_changing_both_indices": token_both,
        "max_column_changing_tokens": max_colmov,
        "max_row_changing_tokens": max_rowmov,
        "type_counts": {"/".join(k): v for k, v in typestats.items()},
        "both_change_quadruples_all_share_elements": all_share,
    }


def main():
    out = {"ordered_model": enumerate_model(True), "unordered_model": enumerate_model(False)}
    for mdl in out.values():
        assert mdl["patterns_with_a_token_changing_both_indices"] == 0
        assert mdl["both_change_quadruples_all_share_elements"]
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "tok14_enum.json"), "w") as fh:
        json.dump(out, fh, indent=1, default=str)
    for name, mdl in out.items():
        print(name)
        for k, v in mdl.items():
            print("  ", k, v)
    print("TOK14_ENUM PASS")


if __name__ == "__main__":
    main()
