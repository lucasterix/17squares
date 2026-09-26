"""rev-b3: THIRD implementation (own code, python-flint arb, own obstacle derivation) re-verifying EVERY leaf of a b3
tree (tight or NT, non-SLACKDIMS): certificates C, O*, H*, B*, W, F, R (R against the constants of local_lemma.py,
hard-coded here, NOT read from the JSON). Failing leaves are subdivided (any certificate, depth <= 8).
Usage: python rev_satcheck.py tree.json"""
import sys, json, time
from flint import arb, ctx
import rev_wcheck
from rev_wcheck import data, wcert, replay, ivl, U, H
ctx.prec = 80
TH0 = 0.8760687339766656; PHI0 = 0.6392056569382095; CX0 = 1.430456380947585; CY0 = 3.372493861493854
RLOC = ((TH0 - 0.01, TH0 + 0.01), (PHI0 - 0.02, PHI0 + 0.02), (CX0 - 0.04, CX0 + 0.04), (CY0 - 0.04, CY0 + 0.04))
THEOREM_DOMAINS = {  # pinned from pocket_theorem.tex
    'tree_A': [(0.5585053606381855, 0.75)], 'tree_B3': [(0.75, 0.8761)], 'tree_C': [(0.24, 0.4)],
    'tree_D': [(0.4, 0.5585053606381855)], 'treeNT_A': [(0.65, 0.75)], 'treeNT_B': [(0.75, 0.8761)], 'treeNT_C': [(0.24, 0.45)]}

def full_data(tl, th, mode):
    d = data(tl, th, mode)
    # recompute the pieces not returned by rev_wcheck.data (own formulas again)
    x = ivl(tl, th); c, s = x.cos(), x.sin()
    L = d['L']
    if mode['nt']:
        Sig = (U - d['Lf'])*(c + s); up_ = Sig.upper(); span = arb(0).union(up_) if up_ > 0 else arb(0)
    else:
        span = arb(0)
    u3t = c + 2*s + H
    d.update(u3=u3t + span, u0=u3t + 2 + span,
             P3=-s*(L - 2) + c + arb(3)/2 + rev_wcheck.PERTURB, P0=1 + (-s*(L - (c + s)/2) + c*(2 + (c + s)/2)) + rev_wcheck.PERTURB)
    return d

def sq(cx, cy, cp, sp):
    return [(cx + (e1*cp - e2*sp)/2, cy + (e1*sp + e2*cp)/2) for e1, e2 in ((1, 1), (-1, 1), (-1, -1), (1, -1))]

def obstacle(nm, d):
    c, s, L = d['c'], d['s'], d['L']
    P = lambda a, b: (a*c - b*s, a*s + b*c)
    if nm == 'O1': return [(arb(0), L - 1), (arb(1), L - 1), (arb(1), L), (arb(0), L)], 'xy'
    if nm == 'O15': return [(arb(0), arb(-2)), (arb(1), arb(-2)), (arb(1), d['Yq']), (arb(0), d['Yq'])], 'xy'
    if nm == 'O10': return [(d['Xr'], L - 1), (L + 2, L - 1), (L + 2, L + 2), (d['Xr'], L + 2)], 'xy'
    if nm in ('H3', 'H8', 'H0'):
        uk = d['u' + nm[1]]; top = d['P' + nm[1]] + H
        return [P(uk - H, top), P(uk + H, top), P(uk + H, top - 8), P(uk - H, top - 8)], 'uv'
    if nm == 'BL':
        a = d['u3'] - H; return [P(a, arb(8)), P(a, arb(-8)), P(a - 8, arb(-8)), P(a - 8, arb(8))], 'uv'
    if nm == 'BH':
        b = d['u0'] + H; return [P(b, arb(8)), P(b, arb(-8)), P(b + 8, arb(-8)), P(b + 8, arb(8))], 'uv'

def overlap_certain(box, d, nm):
    (tl, th), (pl, ph), (xl, xh), (yl, yh) = box[:4]
    phi = ivl(pl, ph); cp, sp = phi.cos(), phi.sin(); cx, cy = ivl(xl, xh), ivl(yl, yh)
    V7 = sq(cx, cy, cp, sp)
    VO, kind = obstacle(nm, d)
    axes = [(cp, sp), (-sp, cp)] + ([(arb(1), arb(0)), (arb(0), arb(1))] if kind == 'xy' else [(d['c'], d['s']), (-d['s'], d['c'])])
    for (nx, ny) in axes:
        p7 = [vx*nx + vy*ny for (vx, vy) in V7]; pO = [vx*nx + vy*ny for (vx, vy) in VO]
        # need max(p7) > min(pO) and max(pO) > min(p7) for all parameters: exists i,j with p7[i] > pO[j] certainly
        ok1 = any(any(bool(a > b) for b in pO) for a in p7) and all(any(bool(a > b) for a in p7) for b in pO[:0]) if False else None
        # certainly max p7 > min pO  <=  for EACH obstacle vertex? no: min pO <= pO[j] for any j, so it suffices that
        # some p7[i] > some pO[j] certainly.
        if not any(bool(a > b) for a in p7 for b in pO): return False
        if not any(bool(b > a) for a in p7 for b in pO): return False
    return True

def container_out(box, d):
    (tl, th), (pl, ph), (xl, xh), (yl, yh) = box[:4]
    phi = ivl(pl, ph); cp, sp = phi.cos(), phi.sin(); cx, cy = ivl(xl, xh), ivl(yl, yh)
    for (vx, vy) in sq(cx, cy, cp, sp):
        if bool(vx < 0) or bool(vy < 0) or bool(vx > d['L']) or bool(vy > d['L']): return True
    return False

NAMES = ['O1', 'O15', 'O10', 'H3', 'H8', 'H0', 'BL', 'BH']
def cert_ok(box, cert, mode):
    if cert == 'R':
        return all(RLOC[k][0] <= box[k][0] and box[k][1] <= RLOC[k][1] for k in range(4))
    d = full_data(box[0][0], box[0][1], mode)
    if cert == 'F': return mode['nt'] and bool(d['Lf'] > U)
    if cert == 'G': return (not mode['nt']) and bool(d['L'] > U)
    if cert == 'C': return container_out(box, d)
    if cert == 'W': return wcert(box, mode)[0]
    return overlap_certain(box, d, cert)

def any_ok(box, mode, depth):
    d = full_data(box[0][0], box[0][1], mode)
    if container_out(box, d) or any(overlap_certain(box, d, n) for n in NAMES) or (mode['nt'] and bool(d['Lf'] > U)):
        return True
    if wcert(box, mode)[0]: return True
    branch = rev_wcheck.LAST_BRANCH
    if depth == 0: return False
    w = [box[k][1] - box[k][0] for k in range(4)]
    if branch and max(3*w[0], w[1]) > 1e-9:
        k = 0 if 3*w[0] >= w[1] else 1       # E1 branch: W1, W2 depend on (th, phi) only -> split angles first
    else:
        k = max(range(4), key=lambda j: w[j])
    lo, hi = box[k]; m = (lo + hi)/2
    L_ = list(box); R_ = list(box); L_[k] = (lo, m); R_[k] = (m, hi)
    return any_ok(tuple(L_), mode, depth - 1) and any_ok(tuple(R_), mode, depth - 1)

if __name__ == "__main__":
    fn = sys.argv[1]; name = fn.split('/')[-1].replace('.json', '')
    T = json.load(open(fn))
    mode = dict(nt=bool(T.get('nontight')), ext=bool(T.get('ext')), yqgen=bool(T.get('yqgen')))
    assert not T.get('slackdims')
    dom = [tuple(x) for x in T['domain']]
    pinned = THEOREM_DOMAINS[name][0]
    assert dom[0] == pinned and dom[1] == (-0.001, 1.5708) and dom[2] == (0.5, 4.2) and dom[3] == (0.5, 4.2), "domain mismatch"
    print(fn, "mode", mode, "domain pinned OK", flush=True)
    t0 = time.time(); n = 0; direct = 0; sub = 0; bad = []; cnt = {}
    for tok, box in replay(T['tokens'], T['domain']):
        n += 1; cnt[tok] = cnt.get(tok, 0) + 1
        if cert_ok(box, tok, mode): direct += 1
        elif tok != 'R' and any_ok(box, mode, 12): sub += 1
        else: bad.append((tok, box))
        if n % 100000 == 0: print(f"  {n} leaves, direct {direct}, sub {sub}, bad {len(bad)}, {time.time()-t0:.0f}s", flush=True)
    print(f"leaves {n} {cnt}: verified directly {direct}, after own subdivision {sub}, FAILED {len(bad)}; {time.time()-t0:.0f}s")
    for b in bad[:10]: print("  FAILED", b)
    print("THIRD-IMPLEMENTATION VERIFIED" if not bad else "THIRD-IMPLEMENTATION FAILED")
    sys.exit(0 if not bad else 1)
