"""rv_spot.py -- reviewer's independent SPOT-CHECKER for treeWIN.json (p2-s15-window).

For a selection of leaves it re-verifies EVERY claim of the leaf's certificate with the reviewer's own geometry
(rv_geom.py: absolute coordinates, direct definitional forms of Y^gen / X^cl, no mean-value forms, no shared code
with the generator or the checkers except the arb ball library), by
  (1) a FLOAT point test on random points of the leaf box x slack pieces (a false claim is REFUTED at once), then
  (2) rigorous adaptive bisection of the box (pose dims + the relevant slack dims) until every sub-box certifies the
      claim with plain interval evaluation, within a budget (exhausted budget = INCONCLUSIVE, never 'verified').
Own replay of the token list from the pinned domain, own K-certificate parsing and coverage check, own check
S >= Sigma(theta) on the theta-box (f unimodal with the own theta_m, U from the exact isolating interval).

Usage: python rv_spot.py OUT.json [--sample N] [--seed S] [--budget B] [--all-hard] [--perturb PZ] [--ident]
       [--leaf-ids i,j,k] [--tree FILE] [--fake-flip]  (--fake-flip / --perturb are NEGATIVE CONTROLS)
"""
import sys, os, json, time, random, argparse, hashlib, math
from flint import arb, ctx
ctx.prec = 100
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rv_geom as G

TREE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s15-window/runs/treeWIN.json'
PINNED_SHA = '5c8ad7ebba15e9cf17d92d9ef69ba80fb5cdc9113e483955c1d11b6a26c200dc'
DOM = [(0.45, 0.65), (-0.001, 1.5708), (0.5, 4.2), (0.5, 4.2)]     # own pinned domain (IEEE doubles)
AC = {'3': 'H3', 'L': 'BL', 'Q': 'O15'}; BC = {'8': 'H8'}; DC = {'0': 'H0', 'H': 'BH', 'R': 'O10'}
PI2 = arb.pi()/2
TH_M = arb.pi()/4 - (1/(3*arb(2).sqrt())).asin()     # own theta_m: f' = (1 + 3(s - c))/(c+s)^2 vanishes there
def f_arb(x):
    c, s = x.cos(), x.sin()
    return (3 + 2*c + 3*s)/(c + s)
F_MIN = f_arb(TH_M)

def replay(tokens, dom):
    stack = [tuple(float(x) for iv in dom for x in iv)]; out = []
    for tok in tokens:
        b = stack.pop()
        if type(tok) is int:
            lo, hi = b[2*tok], b[2*tok + 1]; m = (lo + hi)/2
            assert lo < m < hi
            stack.append(b[:2*tok] + (m,) + b[2*tok + 1:]); stack.append(b[:2*tok + 1] + (m,) + b[2*tok + 2:])
        else:
            out.append((b, tok))
    assert not stack
    return out

def parse_K(tok):
    _, N, S, A, B, D, cells = tok
    assert N in (1, 2, 4, 8, 16, 32, 64) and len(A) == len(B) == len(D) == N
    assert S > 0 and float(S*2**24).is_integer()
    cl = set()
    for q in cells:
        i, j, k = q//(N*N), (q//N) % N, q % N
        assert i <= j <= k and 0 <= q < N**3
        cl.add((i, j, k))
    for i in range(N):
        if A[i] != '-': continue
        for j in range(i, N):
            if B[j] != '-': continue
            for k in range(j, N):
                if D[k] != '-': continue
                assert (i, j, k) in cl, f"cell {(i, j, k)} uncovered"
    return N, S, A, B, D, sorted(cl)

def piece(S, N, i):
    return (S*i/N, S*(i + 1)/N)

def sigma_ok(S, tlo, thi, depth=0):
    """S >= Sigma(theta) = (U - f(theta))(c + s) for all theta in [tlo, thi] (own f-unimodality argument)."""
    a, b = arb(tlo), arb(thi)
    f = f_arb(a).union(f_arb(b))
    if not (b < TH_M or a > TH_M): f = f.union(F_MIN)
    c = b.cos().union(a.cos()); s = a.sin().union(b.sin())         # cos decreasing, sin increasing on [0, pi/2]
    Sig = (G.U_ARB - f)*(c + s)
    if bool(arb(S) >= Sig): return True
    if depth >= 14: return False
    m = (tlo + thi)/2
    return sigma_ok(S, tlo, m, depth + 1) and sigma_ok(S, m, thi, depth + 1)

# ---------------------------------------------------------------- claim evaluation on a sub-box (arb) or point (float)
PZ = [0.0]
REFINE_W = [32]     # theta-refinement (union over K sub-intervals) of the theta-only quantities for W claims
REFINE_O = [4]      # ... for obstacle claims
def eval_claim(kind, sub, mode='arb'):
    """kind: ('C',None) | ('O1',None) | (obstacle, slackvar) | ('W', None).  sub = 7 (lo,hi) pairs
    theta, phi, cx, cy, a, b, d.  mode 'arb': True iff the claim certainly holds on the whole sub-box.
    mode 'float': sub gives points (lo == hi); True iff the claim holds at the point (plain floats)."""
    if mode == 'arb':
        th, ph, cx, cy, a, b, d = (G.I(lo, hi) for lo, hi in sub); L = G.U_ARB
        K = REFINE_W[0] if kind[0] == 'W' else REFINE_O[0]
        D = G.relax_data_refined(th, L, a, b, d, PZ[0], K)
    else:
        th, ph, cx, cy, a, b, d = (lo for lo, hi in sub); L = G.U_FLOAT
        D = G.relax_data(th, L, a, b, d, PZ[0])
    P = G.pose_data(ph, cx, cy, D['c'], D['s'])
    nm = kind[0]
    if nm == 'C':
        return any(G.certain_pos(e) for e in G.container_out_exprs(D, P))
    if nm == 'W':
        if mode == 'arb':
            dlo = arb(sub[1][0]) - arb(sub[0][1]); dhi = arb(sub[1][1]) - arb(sub[0][0])
            if not (bool(dhi < 0) and bool(dlo + PI2 > 0)): return False
            X = D['Xcl'].upper(); Y = D['Ygen'].lower()
        else:
            dp = ph - th
            if not (-math.pi/2 < dp < 0): return False
            X = D['Xcl']; Y = D['Ygen']
        bv, W1, W2 = G.w_exprs(D, P, X, Y)
        if not all(G.certain_pos(e) for e in bv): return False
        return G.certain_neg(W1) or G.certain_neg(W2)
    return all(G.certain_pos(e) for e in G.overlap_exprs(nm, D, P))

def relevant_dims(kind):
    if kind[0] in ('C',): return [1, 2, 3]
    if kind[0] == 'O1': return [0, 1, 2, 3]
    # W: Y = lower bound of Y^gen over the a-piece and X = upper bound of X^cl over the d-piece are the worst cases
    # (W1, W2 monotone in X, Y; Lemma Wcell holds for any uniform choice), so a and d are never split; b enters
    # only through the BV condition |u.V3 - u8| < 1/2 and is split when needed.
    if kind[0] == 'W': return [0, 1, 2, 3, 5]
    return [0, 1, 2, 3, {'a': 4, 'b': 5, 'd': 6}[kind[1]]]

WEIGHTS = [5.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0]

def verify_claim(kind, sub0, budget, rng, npts=24):
    """returns (status, nboxes, maxdepth): status in 'VERIFIED' | 'REFUTED' | 'INCONCLUSIVE'."""
    dims = relevant_dims(kind)
    # (1) float point refutation
    for _ in range(npts):
        pt = [(lo + rng.random()*(hi - lo),)*2 for lo, hi in sub0]
        if not eval_claim(kind, pt, 'float'):
            return 'REFUTED', 0, 0, pt
    # (2) rigorous bisection
    stack = [(sub0, 0)]; n = 0; md = 0
    while stack:
        sub, dep = stack.pop(); n += 1; md = max(md, dep)
        if n > budget: return 'INCONCLUSIVE', n, md, sub
        if eval_claim(kind, sub, 'arb'): continue
        k = max(dims, key=lambda j: (sub[j][1] - sub[j][0])*WEIGHTS[j])
        lo, hi = sub[k]; m = (lo + hi)/2
        if not (lo < m < hi): return 'INCONCLUSIVE', n, md, sub
        left = list(sub); right = list(sub); left[k] = (lo, m); right[k] = (m, hi)
        stack.append((tuple(right), dep + 1)); stack.append((tuple(left), dep + 1))
    return 'VERIFIED', n, md, None

def leaf_claims(tok, fake_flip=False):
    """list of (kind, slack sub-intervals (a, b, d)) for the leaf; also returns (N, S)."""
    if isinstance(tok, str):
        return [((tok, None), None)], (None, None)
    N, S, A, B, D, cells = parse_K(tok)
    full = (0.0, S); out = []
    flipmap = {'Q': '3', '3': 'Q', 'L': '3', 'R': 'H', '0': 'R', 'H': '0'}
    for i in range(N):
        pa = piece(S, N, i)
        if A[i] != '-':
            code = flipmap[A[i]] if fake_flip else A[i]
            out.append(((AC[code], 'a'), (pa, full, full)))
        if B[i] != '-': out.append(((BC[B[i]], 'b'), (full, pa, full)))
        if D[i] != '-':
            code = flipmap[D[i]] if fake_flip else D[i]
            out.append(((DC[code], 'd'), (full, full, pa)))
    for (i, j, k) in cells:
        out.append((('W', None), (piece(S, N, i), piece(S, N, j), piece(S, N, k))))
    return out, (N, S)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out'); ap.add_argument('--tree', default=TREE); ap.add_argument('--sample', type=int, default=120)
    ap.add_argument('--seed', type=int, default=20260926); ap.add_argument('--budget', type=int, default=120000)
    ap.add_argument('--all-hard', action='store_true'); ap.add_argument('--perturb', type=float, default=0.0)
    ap.add_argument('--ident', action='store_true'); ap.add_argument('--leaf-ids', default=None)
    ap.add_argument('--fake-flip', action='store_true'); ap.add_argument('--cpu-cap', type=float, default=2400.0)
    ap.add_argument('--refine-w', type=int, default=32); ap.add_argument('--refine-o', type=int, default=4)
    a = ap.parse_args()
    PZ[0] = a.perturb; G.USE_IDENT[0] = a.ident; REFINE_W[0] = a.refine_w; REFINE_O[0] = a.refine_o
    control = a.perturb != 0.0 or a.fake_flip or a.tree != TREE
    T = json.load(open(a.tree)); h = hashlib.sha256(open(a.tree, 'rb').read()).hexdigest()
    print(f"rv_spot: tree {a.tree} sha256 {h} pinned-match {h == PINNED_SHA}; control={control} ident={a.ident} pz={a.perturb}")
    assert [tuple(x) for x in T['domain']] == [tuple(x) for x in DOM] or control
    leaves = replay(T['tokens'], DOM)
    print(f"  own replay: {len(leaves)} leaves; volume identity {sum(math.prod(b[2*k+1]-b[2*k] for k in range(4)) for b,_ in leaves)/math.prod(hi-lo for lo,hi in DOM):.15f}")
    # own structural checks on ALL K leaves: parse/coverage and S >= Sigma
    nK = 0; bad_struct = []
    for li, (b, tok) in enumerate(leaves):
        if isinstance(tok, list):
            nK += 1
            try:
                N, S, A, B, D, cells = parse_K(tok)
            except AssertionError as e:
                bad_struct.append((li, str(e))); continue
            if not sigma_ok(S, b[0], b[1]): bad_struct.append((li, 'S < Sigma'))
    print(f"  structural checks on all {nK} K leaves (parse, coverage, S >= Sigma with own f/U): {len(bad_struct)} problems {bad_struct[:5]}")
    # selection
    rng = random.Random(a.seed)
    hard = [li for li, (b, t) in enumerate(leaves) if isinstance(t, list) and (t[1] > 1 or t[6])]
    easy = [li for li in range(len(leaves)) if li not in set(hard)]
    if a.leaf_ids:
        sel = [int(x) for x in a.leaf_ids.split(',')]
    else:
        sel = (hard if a.all_hard else []) + rng.sample(easy, min(a.sample, len(easy)))
    print(f"  selected {len(sel)} leaves ({len(hard)} hard: N>1 or W cells; {len(sel) - (len(hard) if a.all_hard else 0)} random others)")
    results = []; t0 = time.process_time(); tot = dict(VERIFIED=0, REFUTED=0, INCONCLUSIVE=0); nclaims = 0
    for li in sel:
        b, tok = leaves[li]
        claims, (N, S) = leaf_claims(tok, a.fake_flip)
        rec = dict(leaf=li, box=[b[2*k:2*k+2] for k in range(4)], cert=tok if isinstance(tok, str) else tok[:6], N=N, S=S,
                   claims=[])
        for kind, sl in claims:
            sub0 = tuple(b[2*k:2*k+2] for k in range(4)) + (sl if sl else ((0.0, 0.0),)*3)
            st, n, md, wit = verify_claim(kind, sub0, a.budget, rng)
            tot[st] += 1; nclaims += 1
            rec['claims'].append(dict(kind=kind, slack=sl, status=st, boxes=n, maxdepth=md,
                                      witness=None if wit is None else [list(x) for x in wit]))
            if st != 'VERIFIED':
                print(f"    leaf {li} claim {kind} slack {sl}: {st} after {n} boxes (depth {md}) witness {wit}")
        rec['cpu'] = round(time.process_time() - t0, 1)
        results.append(rec)
        if time.process_time() - t0 > a.cpu_cap:
            print("  CPU cap reached; stopping"); break
    cpu = time.process_time() - t0
    summ = dict(tree=a.tree, sha256=h, pinned_match=h == PINNED_SHA, control=control, ident=a.ident, perturb=a.perturb,
                fake_flip=a.fake_flip, seed=a.seed, budget=a.budget, leaves_selected=len(results), claims=nclaims,
                totals=tot, structural_problems=bad_struct, cpu_s=round(cpu, 1), results=results)
    json.dump(summ, open(a.out, 'w'), indent=1)
    print(f"  claims {nclaims}: {tot}; leaves {len(results)}; cpu {cpu:.1f} s")
    print("RV-SPOT " + ("ALL SELECTED CLAIMS VERIFIED" if tot['REFUTED'] == 0 and tot['INCONCLUSIVE'] == 0 and not bad_struct
                        else "NOT ALL VERIFIED") + ("   [CONTROL RUN]" if control else ''))
    return 0 if (tot['REFUTED'] == 0 and tot['INCONCLUSIVE'] == 0 and not bad_struct) else 1

if __name__ == '__main__':
    sys.exit(main())
