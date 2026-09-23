"""tok13_enum.py -- exhaustive two-phase token patterns for THIRTEEN cores (family A-13).

Model (necessary conditions, proved in THIRTEEN.txt Section 1):
  generic phases a1 < a2 and b1 < b2 in I = (d, s); token i (i = 1..13) has
  column index k_i(a) and row index l_i(b) in {0,..,3};
  (M1) at each of the four phase pairs the 13 cells (k_i, l_i) are distinct;
  (M2) k_i(a2) in {k_i(a1), k_i(a1) - 1} and l_i(b2) in {l_i(b1), l_i(b1) - 1}
       (indices are nonincreasing and drop by at most one since a2 - a1 < h < s).
Every pair of generic phase pairs of an actual configuration of thirteen
disjoint cores gives such a pattern.  The enumeration is over ALL hole triples
at (a1, b1) and ALL drop vectors, organised as a product of per-row column-drop
patterns and per-column row-drop patterns, followed by the (a2, b2) check.

Outputs (exact counts; tok13_enum.json):
  * number of patterns; maximum numbers of column movers, row movers and
    both-index movers;
  * whether a both-index mover exists (refuting C14-TOK (c) for 13 tokens);
  * all realised (K1, K2, Lambda1, Lambda2) quadruples, and in particular
    whether K1, K2 can be disjoint while Lambda changes;
  * sanity checks of the proved statements T13-TOK (a) (sorted missing
    indices nondecreasing) and (b) (tokens of a full row never change column)
    on every pattern.

Replay: /opt/homebrew/bin/python3 tok13_enum.py   -> last line TOK13_ENUM PASS
"""
import itertools
import json
import os
from collections import Counter

CELLS = [(k, l) for k in range(4) for l in range(4)]


def missing(idxs):
    cnt = Counter(idxs)
    out = []
    for k in range(4):
        out += [k] * (4 - cnt[k])
    return tuple(out)


def drop_patterns(positions):
    """positions: sorted list of indices occupied along one line (a row at b1 for
    column drops).  Return all drop vectors (tuple of 0/1 aligned with positions)
    keeping the indices distinct, never below 0."""
    res = []
    for v in itertools.product((0, 1), repeat=len(positions)):
        new = [p - x for p, x in zip(positions, v)]
        if min(new, default=0) < 0:
            continue
        if len(set(new)) != len(new):
            continue
        res.append(v)
    return res


def main():
    n_pat = 0
    max_colmov = max_rowmov = max_both = 0
    both_examples = []
    quads = Counter()
    disjoint_K_with_L_change = 0
    disjoint_both = 0
    both_block_holes = Counter()
    sanity_a = sanity_b = 0
    for holes in itertools.combinations(CELLS, 3):
        toks = [c for c in CELLS if c not in holes]          # 13 tokens, cell at (a1,b1)
        # per-row column-drop patterns (rows at b1)
        rows = {l: sorted([t for t in toks if t[1] == l]) for l in range(4)}
        cols = {k: sorted([t for t in toks if t[0] == k], key=lambda t: t[1]) for k in range(4)}
        row_opts = []
        for l in range(4):
            members = rows[l]
            pats = drop_patterns([t[0] for t in members])
            row_opts.append([(members, p) for p in pats])
        col_opts = []
        for k in range(4):
            members = cols[k]
            pats = drop_patterns([t[1] for t in members])
            col_opts.append([(members, p) for p in pats])
        col_choices = []
        for combo in itertools.product(*row_opts):
            dk = {}
            for members, p in combo:
                for t, x in zip(members, p):
                    dk[t] = x
            col_choices.append(dk)
        row_choices = []
        for combo in itertools.product(*col_opts):
            dl = {}
            for members, p in combo:
                for t, x in zip(members, p):
                    dl[t] = x
            row_choices.append(dl)
        for dk in col_choices:
            for dl in row_choices:
                c22 = {(t[0] - dk[t], t[1] - dl[t]) for t in toks}
                if len(c22) != 13:
                    continue
                n_pat += 1
                colmov = [t for t in toks if dk[t]]
                rowmov = [t for t in toks if dl[t]]
                both = [t for t in toks if dk[t] and dl[t]]
                max_colmov = max(max_colmov, len(colmov))
                max_rowmov = max(max_rowmov, len(rowmov))
                if len(both) > max_both:
                    max_both = len(both)
                    both_examples.append({"holes_a1b1": holes, "both_movers_a1b1": both})
                K1 = missing([t[0] for t in toks])
                K2 = missing([t[0] - dk[t] for t in toks])
                L1 = missing([t[1] for t in toks])
                L2 = missing([t[1] - dl[t] for t in toks])
                quads[(K1, K2, L1, L2)] += 1
                # sanity (a): sorted missing indices nondecreasing
                assert all(x <= y for x, y in zip(K1, K2)) and all(x <= y for x, y in zip(L1, L2))
                sanity_a += 1
                # sanity (b): a token lying in a row full at b1 or at b2 never changes column
                for bb in (0, 1):
                    rcount = Counter(t[1] - (dl[t] if bb else 0) for t in toks)
                    for t in toks:
                        if rcount[t[1] - (dl[t] if bb else 0)] == 4:
                            assert dk[t] == 0
                    ccount = Counter(t[0] - (dk[t] if bb else 0) for t in toks)
                    for t in toks:
                        if ccount[t[0] - (dk[t] if bb else 0)] == 4:
                            assert dl[t] == 0
                sanity_b += 1
                if set(K1).isdisjoint(K2) and L1 != L2:
                    disjoint_K_with_L_change += 1
                if set(K1).isdisjoint(K2) and set(L1).isdisjoint(L2):
                    disjoint_both += 1
                for t in both:
                    k, l = t
                    blk = [(k - 1, l), (k, l - 1), (k - 1, l - 1)]
                    both_block_holes[sum(1 for c in blk if c in holes)] += 1
    # summarise the (K1,K2,L1,L2) data
    Kpairs = Counter()
    for (K1, K2, L1, L2), m in quads.items():
        Kpairs[(K1, K2)] += m
    disjK = sorted({(K1, K2) for (K1, K2) in Kpairs if set(K1).isdisjoint(K2)})
    disjK_Lchange = sorted({(K1, K2, L1, L2) for (K1, K2, L1, L2) in quads
                            if set(K1).isdisjoint(K2) and L1 != L2})
    out = {
        "model": "two phases per direction; distinct cells at all four phase pairs; drops of at most one",
        "patterns": n_pat,
        "max_column_movers": max_colmov,
        "max_row_movers": max_rowmov,
        "max_both_index_movers": max_both,
        "both_mover_examples": [{"holes_a1b1": [list(c) for c in e["holes_a1b1"]],
                                 "both_movers_a1b1": [list(c) for c in e["both_movers_a1b1"]]}
                                for e in both_examples],
        "both_mover_block_holes_histogram": {str(k): v for k, v in sorted(both_block_holes.items())},
        "distinct_(K1,K2,L1,L2)": len(quads),
        "K_pairs_with_disjoint_supports": [[list(a), list(b)] for a, b in disjK],
        "count_patterns_K_disjoint_and_Lambda_changes": disjoint_K_with_L_change,
        "examples_K_disjoint_and_Lambda_changes": [[list(x) for x in q] for q in disjK_Lchange[:12]],
        "count_patterns_K_disjoint_and_Lambda_disjoint": disjoint_both,
        "sanity_checks_a_b": [sanity_a, sanity_b],
    }
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "tok13_enum.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    for key in ("patterns", "max_column_movers", "max_row_movers", "max_both_index_movers",
                "both_mover_block_holes_histogram", "distinct_(K1,K2,L1,L2)",
                "count_patterns_K_disjoint_and_Lambda_changes",
                "count_patterns_K_disjoint_and_Lambda_disjoint"):
        print(key, ":", out[key])
    print("K pairs with disjoint supports:", len(disjK))
    print("first examples K disjoint & Lambda changes:", out["examples_K_disjoint_and_Lambda_changes"][:4])
    print("TOK13_ENUM PASS")


if __name__ == "__main__":
    main()
