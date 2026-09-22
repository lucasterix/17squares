"""Exhaustive (pruned DFS) check of thm:tokens for small n and phase sets.
Hypothesis: n^2-1 labelled tokens, token i has column k_i: A->{0..n-1} nonincreasing,
row l_i: B->{0..n-1} nonincreasing; at every (a,b) occupied cells distinct and the unique
missing cell is (kappa(a), lambda(b)) with kappa depending only on a, lambda only on b.
Conclusion to test: kappa, lambda nondecreasing; at least one constant; if lambda constant
then all rows constant and full rows have constant columns.
We enumerate ALL instances for |A|=|B|=m by DFS: fix the board at (a_0,b_0) up to token
relabelling (token i sits in the i-th occupied cell), then for each later a choose each
token's column <= previous (pruned by distinctness at (a, b_0)), similarly rows, then check all boards.
"""
import itertools, sys

def all_instances(n, m):
    N = n*n - 1
    cells = [(c, r) for r in range(n) for c in range(n)]
    count_inst = 0
    viol = []
    for miss0 in cells:
        occ0 = [cell for cell in cells if cell != miss0]
        # token i at occ0[i] at (a0,b0)
        k0 = [c for (c, r) in occ0]
        l0 = [r for (c, r) in occ0]
        # enumerate column sequences: k[t][i] for t=0..m-1, nonincreasing in t, board at (a_t, b_0) valid
        def col_seqs():
            seqs = [[k0]]
            for t in range(1, m):
                new = []
                for seq in seqs:
                    prev = seq[-1]
                    # DFS over tokens
                    def dfs(i, cur, used):
                        if i == N:
                            # check unique missing cell exists (automatically: N distinct cells among n^2)
                            yield list(cur); return
                        for c in range(prev[i], -1, -1):
                            cell = (c, l0[i])
                            if cell in used: continue
                            used.add(cell); cur.append(c)
                            yield from dfs(i+1, cur, used)
                            cur.pop(); used.remove(cell)
                    for comp in dfs(0, [], set()):
                        new.append(seq + [comp])
                seqs = new
            return seqs
        def row_seqs():
            seqs = [[l0]]
            for t in range(1, m):
                new = []
                for seq in seqs:
                    prev = seq[-1]
                    def dfs(i, cur, used):
                        if i == N:
                            yield list(cur); return
                        for r in range(prev[i], -1, -1):
                            cell = (k0[i], r)
                            if cell in used: continue
                            used.add(cell); cur.append(r)
                            yield from dfs(i+1, cur, used)
                            cur.pop(); used.remove(cell)
                    for comp in dfs(0, [], set()):
                        new.append(seq + [comp])
                seqs = new
            return seqs
        CS = col_seqs(); RS = row_seqs()
        for K in CS:
            for Lr in RS:
                # check all boards (a_t, b_u): distinct cells, missing cell = (kappa(t), lambda(u))
                ok = True
                kappa = [None]*m; lam = [None]*m
                for t in range(m):
                    for u in range(m):
                        occ = set()
                        for i in range(N):
                            cell = (K[t][i], Lr[u][i])
                            if cell in occ: ok = False; break
                            occ.add(cell)
                        if not ok: break
                        missing = [cell for cell in cells if cell not in occ]
                        assert len(missing) == 1
                        mc, mr = missing[0]
                        if kappa[t] is None: kappa[t] = mc
                        elif kappa[t] != mc: ok = False; break
                        if lam[u] is None: lam[u] = mr
                        elif lam[u] != mr: ok = False; break
                    if not ok: break
                if not ok: continue
                count_inst += 1
                # conclusions
                nd = all(kappa[t] <= kappa[t+1] for t in range(m-1)) and all(lam[u] <= lam[u+1] for u in range(m-1))
                kconst = len(set(kappa)) == 1; lconst = len(set(lam)) == 1
                concl = nd and (kconst or lconst)
                if lconst:
                    r = lam[0]
                    rows_const = all(len(set(Lr[u][i] for u in range(m))) == 1 for i in range(N))
                    full_cols_const = all(len(set(K[t][i] for t in range(m))) == 1 for i in range(N) if l0[i] != r)
                    concl = concl and rows_const and full_cols_const
                if not concl:
                    viol.append((miss0, K, Lr, kappa, lam))
    return count_inst, viol

for n, m in [(2, 2), (2, 3), (2, 4), (3, 2), (3, 3), (4, 2), (4, 3)]:
    cnt, viol = all_instances(n, m)
    print(f"n={n} tokens={n*n-1} |A|=|B|={m}: instances(mod relabelling)={cnt} violations={len(viol)}")
    for v in viol[:3]: print("   VIOLATION", v)
    sys.stdout.flush()
print("TOKENS_CHECK_DONE")
