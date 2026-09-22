#!/usr/bin/env python3
"""Exhaustive sanity check of Theorem (token rigidity) for n=2, |A|=|B|=3 (3 tokens on a 2x2 grid).
This is a COMPUTED sanity check of the combinatorial statement, not a proof (the proof was re-derived
by hand in REPORT.md).  It also checks the converse direction is NOT claimed: configurations where both
kappa and lambda are constant, or only one, are listed."""
import itertools
n = 2; A = [0, 1, 2]; B = [0, 1, 2]
# nonincreasing functions A -> {0,1}
def nonincr(m, vals):
    out = []
    for f in itertools.product(range(vals), repeat=m):
        if all(f[i] >= f[i + 1] for i in range(m - 1)): out.append(f)
    return out
KS = nonincr(len(A), n); LS = nonincr(len(B), n)
tokens = n * n - 1
valid = 0; conclusion_ok = 0; both_const = 0; one_const = 0; fails = []
for ks in itertools.product(KS, repeat=tokens):
    for ls in itertools.product(LS, repeat=tokens):
        ok = True; kappa = {}; lam = {}
        for a in A:
            for b in B:
                cells = [(ks[i][a], ls[i][b]) for i in range(tokens)]
                if len(set(cells)) != tokens: ok = False; break
                un = [(c, r) for c in range(n) for r in range(n) if (c, r) not in cells][0]
                if kappa.setdefault(a, un[0]) != un[0] or lam.setdefault(b, un[1]) != un[1]: ok = False; break
            if not ok: break
        if not ok: continue
        valid += 1
        kc = len(set(kappa.values())) == 1; lc = len(set(lam.values())) == 1
        nondec = all(kappa[A[i]] <= kappa[A[i + 1]] for i in range(len(A) - 1)) and all(lam[B[i]] <= lam[B[i + 1]] for i in range(len(B) - 1))
        if nondec and (kc or lc):
            conclusion_ok += 1
            if kc and lc: both_const += 1
            else: one_const += 1
            # second part: if lambda constant, rows constant and full-row columns constant
            if lc:
                r = lam[B[0]]
                rows_const = all(len(set(ls[i])) == 1 for i in range(tokens))
                full_cols = all(len(set(ks[i])) == 1 for i in range(tokens) if ls[i][0] != r)
                if not (rows_const and full_cols): fails.append(('part2', ks, ls))
        else:
            fails.append((ks, ls, kappa, lam))
print(f"valid configurations: {valid}; conclusion holds: {conclusion_ok}; both const: {both_const}; exactly one const: {one_const}; failures: {len(fails)}")
print("done/total enumerated:", len(KS) ** tokens * len(LS) ** tokens, "/", len(KS) ** tokens * len(LS) ** tokens)
if fails: print(fails[:3])
