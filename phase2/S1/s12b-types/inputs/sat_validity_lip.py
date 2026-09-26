"""a4-lemmas SAT-BRANCH-VALIDITY, check #3 (independent code path, mpmath 80 digits, no interval library):
the explicit Taylor bound of the LaTeX proof (Lemma SAT):
   g(z) <= g(z0) + r*Lam + r^2*M,  Lam = ||grad g(z0)||_1,
   M = ( |n.(v-a_o)|_xi + sqrt2/2 + sqrt2 + 4 sqrt2 )/2, |n.(v-a_o)|_xi <= |.|_0 + r(|v-a_o|_0 + 3.6r + 5 sqrt2/2)
For each non-tight line we take the vertex minimising this bound. Exit 0 iff all excluded (bound < 0)
AND every tight line gives bound >= 0 at its tight vertex (negative control)."""
import sys, json
import mpmath as mp
mp.mp.dps = 80
from e1 import SQ
C = json.load(open('contacts.json'))
CORE = {0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16}
EK = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
S2 = mp.sqrt(2)
def data(o, m, q, k):
    xo, yo, to = SQ[o]; xq, yq, tq = SQ[q]
    a = to + m*mp.pi/2; n = (mp.cos(a), mp.sin(a)); Jn = (-n[1], n[0])
    e1, e2 = EK[k]; rr = ((e1*mp.cos(tq) - e2*mp.sin(tq))/2, (e1*mp.sin(tq) + e2*mp.cos(tq))/2)
    v = (xq + rr[0], yq + rr[1]); d = (v[0] - xo, v[1] - yo)
    g = n[0]*d[0] + n[1]*d[1] - mp.mpf(1)/2
    Jr = (-rr[1], rr[0])
    lam = 2*(abs(n[0]) + abs(n[1])) + abs(n[0]*Jr[0] + n[1]*Jr[1]) + abs(Jn[0]*d[0] + Jn[1]*d[1])
    nd = abs(n[0]*d[0] + n[1]*d[1])
    dist = mp.sqrt(d[0]**2 + d[1]**2)        # |v - a_o| at z0 (bounds |Jn.(v-a_o)|)
    return g, lam, (nd, dist)
def bound(o, m, q, k, r):
    g, lam, (nd, dist) = data(o, m, q, k)
    # |n.(v-a_o)| at the intermediate point <= nd + r*(dist + 3.6 r + 2 sqrt2 + sqrt2/2)
    ndxi = nd + r*(dist + mp.mpf('3.6')*r + 2*S2 + S2/2)
    M = (ndxi + S2/2 + S2 + 4*S2)/2
    return g + r*lam + r*r*M, g, lam
r = mp.mpf(sys.argv[1]) / mp.mpf(sys.argv[2]); which = sys.argv[3] if len(sys.argv) > 3 else 'core'
nl = ne = 0; worst = None; neg_bad = 0; ntight = 0
for c in C['contacts']:
    i, j = c['pair']
    if which == 'core' and not ({i, j} <= CORE): continue
    tight = {(b['owner'], b['edge']) for b in c['branches']}
    for (o, q) in ((i, j), (j, i)):
        for m in range(4):
            bs = [bound(o, m, q, k, r) for k in range(4)]
            if (o, m) in tight:
                ntight += 1
                # control: at the tight vertices g(z0)=0 so the upper bound must be >= 0
                if min(b[0] for b in bs) < 0: neg_bad += 1
                continue
            nl += 1; b = min(bs, key=lambda t: t[0])
            if b[0] < 0:
                ne += 1
                if worst is None or b[0] > worst[0]: worst = (b[0], (i, j), (o, m), b[1], b[2])
print("r=%s set=%s nontight=%d excluded=%d ; weakest bound %s pair %s line %s (g0=%s, Lam=%s) ; tight lines %d wrongly excluded %d" % (
    mp.nstr(r, 6), which, nl, ne, mp.nstr(worst[0], 6), worst[1], worst[2], mp.nstr(worst[3], 8), mp.nstr(worst[4], 8), ntight, neg_bad))
ok = nl == ne and neg_bad == 0
print("RESULT", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
