"""Auditor's own enumeration of the two-hole patterns of HP-CLASS (no producer code imported).
Supports are the sets of cells a hole visits (contiguous: a token slides only into a hole of its own
row, and two same-row tokens cannot slide at the same phase because their centres are > s apart,
see REPORT Sec. D).  A T square meets only pairwise king-adjacent boxes (boxes two apart are
s+d > sqrt2 apart).  For every pattern we list all king-cliques inside S1 u S2 and record:
  HOME  : every clique lies in one box or a (anti-)diagonal pair;
  LINE  : otherwise every clique lies in a line or a diagonal pair;   GLOBAL: otherwise.
Extra audit flag: LINE patterns that ALSO admit a diagonal-pair clique (Lemma LINE's hypothesis
does not cover such a T square; see REPORT Sec. D, repair via Lemma HOME).
usage: python3 xa_classify.py"""
import itertools
CELLS = [(k, l) for k in range(4) for l in range(4)]

def sym(c, g):
    k, l = c
    for _ in range(g % 4):
        k, l = l, 3 - k
    if g >= 4:
        k, l = l, k
    return (k, l)

def canon(sups):
    best = None
    for g in range(8):
        img = tuple(sorted(tuple(sorted(sym(c, g) for c in S)) for S in sups))
        best = img if best is None or img < best else best
    return best

def king(a, b): return abs(a[0] - b[0]) <= 1 and abs(a[1] - b[1]) <= 1
def diag(Sx):
    if len(Sx) <= 1: return True
    if len(Sx) != 2: return False
    (a, b), (c, e) = sorted(Sx); return abs(a - c) == 1 and abs(b - e) == 1
def line(Sx): return len({k for k, _ in Sx}) <= 1 or len({l for _, l in Sx}) <= 1

def classify(S1, S2):
    U = sorted(set(S1) | set(S2))
    cls = 'HOME'; has_diag2 = False
    for r in (1, 2, 3, 4):
        for C in itertools.combinations(U, r):
            if not all(king(a, b) for a, b in itertools.combinations(C, 2)): continue
            if diag(C):
                if len(C) == 2: has_diag2 = True
                continue
            if line(C):
                cls = 'LINE' if cls == 'HOME' else cls
            else:
                return 'GLOBAL', has_diag2
    return cls, has_diag2

def near(S1, S2): return any(king(a, b) for a in S1 for b in S2)

def main():
    pats = {}
    rng = [(a, b) for a in range(4) for b in range(a, 4)]
    for a, b in itertools.combinations(CELLS, 2):
        pats.setdefault(('C', canon([[a], [b]])), ([a], [b]))
    for l1 in range(4):
        for l2 in range(l1, 4):
            for (a1, b1) in rng:
                for (a2, b2) in rng:
                    if a1 == b1 and a2 == b2: continue
                    if l1 == l2 and not (a1 < a2 and b1 < b2): continue
                    S1 = [(c, l1) for c in range(a1, b1 + 1)]; S2 = [(c, l2) for c in range(a2, b2 + 1)]
                    pats.setdefault(('X/Y', canon([S1, S2])), (S1, S2))
    for ls in range(4):
        for ks in range(4):
            for (a1, b1) in rng:
                for (a2, b2) in rng:
                    if a1 == b1 or a2 == b2: continue
                    if a1 <= ks <= b1 and a2 <= ls <= b2: continue
                    S1 = [(c, ls) for c in range(a1, b1 + 1)]; S2 = [(ks, r) for r in range(a2, b2 + 1)]
                    pats.setdefault(('XY', canon([S1, S2])), (S1, S2))
    cnt = {}; flagged = []
    for (t, _), (S1, S2) in sorted(pats.items(), key=lambda kv: (kv[0][0], str(kv[0][1]))):
        cls, hd = classify(S1, S2)
        nf = 'near' if near(S1, S2) else 'far'
        cnt[(t, cls, nf)] = cnt.get((t, cls, nf), 0) + 1
        if cls == 'LINE' and hd:
            flagged.append((t, nf, S1, S2))
    tot = {}
    for (t, c, nf), v in sorted(cnt.items()):
        print('  ', t, c, nf, v); tot[t] = tot.get(t, 0) + v
    print('totals', tot)
    print('LINE patterns that also admit a diagonal-pair clique:', len(flagged),
          '(near:', sum(f[1] == 'near' for f in flagged), ')')
    for f in flagged[:4]:
        print('   e.g.', f[0], f[1], f[2], f[3])
    print('XA_CLASSIFY', 'C', tot.get('C'), 'X/Y', tot.get('X/Y'), 'XY', tot.get('XY'))

if __name__ == '__main__':
    main()
