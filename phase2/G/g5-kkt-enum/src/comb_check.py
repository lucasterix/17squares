"""Independent brute-force re-count for comb_count.py (k <= kmax, pure Python, explicit per-square wall sets,
BFS from the wall node in Python sets instead of the bitmask BFS, explicit planar-Euler check).
Exit code 0 iff all counts agree with ../out/comb_counts.json.  Includes a negative control (a deliberately
wrong condition must change the count)."""
import sys, json, itertools
import frame

WS = [frozenset(), frozenset('L'), frozenset('B'), frozenset('R'), frozenset('T'),
      frozenset('LB'), frozenset('BR'), frozenset('RT'), frozenset('TL')]


def conds(k, E, walls):
    adj = {i: set() for i in range(k)}
    for a, b in E:
        adj[a].add(b); adj[b].add(a)
    # A: connected (components from frame.components)
    A = len(frame.components(list(range(k)), adj)) == 1
    # H_W
    hw = {i: set(adj[i]) for i in range(k)}
    hw['W'] = set()
    for i in range(k):
        if walls[i]:
            hw[i].add('W'); hw['W'].add(i)
    B = all(len(hw[i]) >= 2 for i in range(k))
    C = True
    for j in range(k):
        seen, st = {'W'}, ['W']
        while st:
            u = st.pop()
            for v in hw[u]:
                if v != j and v not in seen:
                    seen.add(v); st.append(v)
        if any(i not in seen for i in range(k) if i != j):
            C = False
            break
    U = frozenset().union(*walls)
    D = U in (frozenset('LR'), frozenset('BT'), frozenset('LRBT'))
    nwe = sum(len(w) for w in walls)
    Eu = len(E) + nwe + 4 <= 3 * (k + 4) - 6
    return A, B, C, D, Eu


def count(k, negative=False):
    pairs = [(i, j) for i in range(k) for j in range(i + 1, k)]
    res = {}
    for r in range(len(pairs) + 1):
        for E in itertools.combinations(pairs, r):
            for walls in itertools.product(WS, repeat=k):
                A, B, C, D, Eu = conds(k, E, walls)
                if negative:
                    D = D or (frozenset().union(*walls) == frozenset('LB'))
                for S in range(32):
                    ok = True
                    for bit, c in zip((1, 2, 4, 8, 16), (A, B, C, D, Eu)):
                        if S & bit and not c:
                            ok = False
                            break
                    if ok:
                        nm = ''.join(ch for bit, ch in zip((1, 2, 4, 8, 16), 'ABCDE') if S & bit) or 'none'
                        res[nm] = res.get(nm, 0) + 1
    return res


def main():
    kmax = int(sys.argv[1])
    ref = json.load(open('../out/comb_counts.json'))
    bad = 0
    for k in range(1, kmax + 1):
        res = count(k)
        refk = ref[str(k)]['counts']
        mism = [nm for nm in refk if refk[nm] != res.get(nm, 0)]
        print('k=%d' % k, 'ABCDE', res.get('ABCDE', 0), 'mismatches', mism)
        bad += len(mism)
    neg = count(3, negative=True)
    negdiff = neg.get('ABCD', 0) != ref['3']['counts']['ABCD']
    print('negative control changes ABCD at k=3:', negdiff)
    sys.exit(0 if (bad == 0 and negdiff) else 1)


if __name__ == '__main__':
    main()
