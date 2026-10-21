"""Task 2 (and the combinatorial part of Task 1): exhaustive check of
thm:tokens on small boards, exact tests of lem:gaps (with its tight cases
and the counterexample to the unrepaired statement), and the exact
pinned-index criterion p in [js, js+d].

These computations are SUPPLEMENTARY to the written proofs in REPORT.md;
the tokens enumeration is COMPUTED_RIGOROUS for the stated sizes only.
Own code; nothing imported from any producer.

Replay: /opt/homebrew/bin/python3 check_task2_tokens_gaps.py
"""
import itertools
import json
import random
import sys
from fractions import Fraction as F

from kernel import V, S, D_, GAMMA

results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond), str(detail)))
    print(("PASS " if cond else "FAIL ") + name + ("  " + str(detail) if detail else ""))


# ------------------------------------------------------------ thm:tokens
def row_sequences(cols, m, n):
    """All assignments, for tokens with initial columns `cols` (distinct), of
    nonincreasing sequences c(a_1)=col >= c(a_2) >= ... >= c(a_m) >= 0 such
    that at every phase the tokens' columns are distinct."""
    per_token = []
    for c0 in cols:
        seqs = []
        def rec(seq):
            if len(seq) == m:
                seqs.append(tuple(seq))
                return
            for c in range(seq[-1], -1, -1):
                rec(seq + [c])
        rec([c0])
        per_token.append(seqs)
    out = []
    for combo in itertools.product(*per_token):
        ok = True
        for j in range(m):
            vals = [sq[j] for sq in combo]
            if len(set(vals)) != len(vals):
                ok = False
                break
        if ok:
            out.append(combo)
    return out


def enumerate_tokens(n, m, mp):
    """Enumerate every configuration of n^2-1 tokens on phases a_1<..<a_m,
    b_1<..<b_mp satisfying the hypotheses of thm:tokens; return
    (count, violations)."""
    count = 0
    viol = []
    cells = [(k, l) for k in range(n) for l in range(n)]
    for hole in cells:
        toks = [c for c in cells if c != hole]           # token i sits at cell i at (a1,b1)
        # column sequences, per row of b1
        rows = {}
        for i, (k, l) in enumerate(toks):
            rows.setdefault(l, []).append(i)
        row_opts = []
        for l, idx in sorted(rows.items()):
            opts = row_sequences([toks[i][0] for i in idx], m, n)
            row_opts.append((idx, opts))
        cols = {}
        for i, (k, l) in enumerate(toks):
            cols.setdefault(k, []).append(i)
        col_opts = []
        for k, idx in sorted(cols.items()):
            opts = row_sequences([toks[i][1] for i in idx], mp, n)
            col_opts.append((idx, opts))
        # combine
        for rchoice in itertools.product(*[o for _, o in row_opts]):
            K = [None] * len(toks)
            for (idx, _), combo in zip(row_opts, rchoice):
                for i, sq in zip(idx, combo):
                    K[i] = sq
            for cchoice in itertools.product(*[o for _, o in col_opts]):
                Lr = [None] * len(toks)
                for (idx, _), combo in zip(col_opts, cchoice):
                    for i, sq in zip(idx, combo):
                        Lr[i] = sq
                # full check at every (a_j, b_j'), with product-form hole
                ok = True
                holes = {}
                for ja in range(m):
                    for jb in range(mp):
                        occ = [(K[i][ja], Lr[i][jb]) for i in range(len(toks))]
                        if len(set(occ)) != len(occ):
                            ok = False
                            break
                        miss = [c for c in cells if c not in set(occ)]
                        holes[(ja, jb)] = miss[0]
                    if not ok:
                        break
                if not ok:
                    continue
                kap = [holes[(ja, 0)][0] for ja in range(m)]
                lam = [holes[(0, jb)][1] for jb in range(mp)]
                if any(holes[(ja, jb)] != (kap[ja], lam[jb])
                       for ja in range(m) for jb in range(mp)):
                    continue          # hypothesis (product-form hole) fails
                count += 1
                # conclusions
                c1 = all(kap[j] <= kap[j + 1] for j in range(m - 1)) and \
                     all(lam[j] <= lam[j + 1] for j in range(mp - 1))
                kc, lc = len(set(kap)) == 1, len(set(lam)) == 1
                c2 = kc or lc
                c3 = True
                if lc:
                    r = lam[0]
                    for i in range(len(toks)):
                        if len(set(Lr[i])) != 1:
                            c3 = False
                        if Lr[i][0] != r and len(set(K[i])) != 1:
                            c3 = False
                if kc:
                    kk = kap[0]
                    for i in range(len(toks)):
                        if len(set(K[i])) != 1:
                            c3 = False
                        if K[i][0] != kk and len(set(Lr[i])) != 1:
                            c3 = False
                if not (c1 and c2 and c3):
                    viol.append((hole, K, Lr))
    return count, viol


for (n, m, mp) in [(2, 2, 2), (2, 3, 3), (3, 2, 2), (3, 3, 3), (4, 2, 2), (4, 3, 2)]:
    cnt, viol = enumerate_tokens(n, m, mp)
    check(f"thm:tokens exhaustive n={n}, |A|={m}, |B|={mp}: configs={cnt}, violations=0",
          cnt > 0 and not viol, (cnt, len(viol)))

# ------------------------------------------------------------ lem:gaps
def components(intervals, L):
    """Closed components of [0,L] minus the union of the open interiors."""
    iv = sorted(intervals)
    comps = []
    cur = F(0)
    for (a, b) in iv:
        comps.append((cur, a))
        cur = b
    comps.append((cur, L))
    return comps


random.seed(20260923)
L = V
bad = 0
trials = 0
for _ in range(4000):
    # four disjoint closed intervals of length >= 1 inside [0,L]:
    # choose lengths 1 + x_i and gaps g_0..g_4 >= 0 summing to L - sum lengths
    xs = [F(random.randint(0, 1000), 20000) for _ in range(4)]
    lens = [1 + x for x in xs]
    free = L - sum(lens)
    if free < 0:
        continue
    cuts = sorted(F(random.randint(0, 10 ** 6), 10 ** 6) * free for _ in range(4))
    gaps = [cuts[0]] + [cuts[i] - cuts[i - 1] for i in range(1, 4)] + [free - cuts[3]]
    pos = F(0)
    ivs = []
    for i in range(4):
        pos += gaps[i]
        ivs.append((pos, pos + lens[i]))
        pos += lens[i]
    trials += 1
    for (a, b) in components(ivs, L):
        if b <= a:
            continue
        # every open E inside (a,b) is inside some H_j = [j, j+gamma] iff (a,b) is
        if not any(j <= a and b <= j + GAMMA for j in range(5)):
            bad += 1
check(f"lem:gaps random exact configurations ({trials}): every gap in some H_j",
      bad == 0 and trials > 3000, (trials, bad))

# tight cases: E = (j, j+gamma) exactly
for j in range(5):
    ivs = [(F(i), F(i + 1)) for i in range(j)] + \
          [(j + GAMMA + i, j + GAMMA + i + 1) for i in range(4 - j)]
    ok = all(ivs[i][1] <= ivs[i + 1][0] for i in range(3)) and ivs[-1][1] <= L
    comps = [c for c in components(ivs, L) if c[1] > c[0]]
    check(f"lem:gaps tight: gap (j,j+gamma) realised for j={j}",
          ok and (F(j), j + GAMMA) in comps)

# the unrepaired statement: E not inside [0,L]
Ebad = (F(10), F(11))
check("unrepaired lem:gaps false without E in [0,L] (E=(10,11), L=4.5)",
      not any(j <= Ebad[0] and Ebad[1] <= j + (F(9, 2) - 4) for j in range(5)))

# [j, j+gamma] misses every B_j' = (j'+gamma, j'+1)
check("H_j = [j,j+gamma] disjoint from every open B_j'",
      all(not (max(F(j), jp + GAMMA) < min(j + GAMMA, F(jp + 1)))
          for j in range(5) for jp in range(4)))

# ------------------------------------------------------ pinned-index criterion
# index j at every phase a in (d,s)  <=>  (d,s) subset of (p-js, p-js+s) up to
# endpoints  <=>  p in [js, js+d].  Exact test on a rational grid of p that
# includes both endpoints and points just outside, via the exact set of phases
# where the index is j: (max(d, p-js), min(s, p-js+s)).
bad = 0
tested = 0
for j in range(4):
    grid = [j * S + D_ * F(i, 40) for i in range(-3, 44)]
    grid += [j * S - F(1, 10 ** 9), j * S, j * S + D_, j * S + D_ + F(1, 10 ** 9)]
    for p in grid:
        lo = max(D_, p - j * S)
        hi = min(S, p - j * S + S)
        all_phases = (lo == D_ and hi == S)
        crit = (j * S <= p <= j * S + D_)
        tested += 1
        if all_phases != crit:
            bad += 1
check(f"pinned-index criterion p in [js,js+d] exact on {tested} grid points", bad == 0,
      (tested, bad))

npass = sum(1 for r in results if r[1])
print(f"SUMMARY {npass}/{len(results)} PASS")
json.dump({"checks": [{"name": n, "pass": p, "detail": d} for n, p, d in results],
           "summary": f"{npass}/{len(results)}"},
          open("task2_tokens_gaps.json", "w"), indent=1)
sys.exit(0 if npass == len(results) else 1)
