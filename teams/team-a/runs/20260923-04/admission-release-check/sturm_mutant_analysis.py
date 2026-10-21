"""Analysis of the surviving mutant X-sturm-signed-normalization (r = [x/r[-1] ...] instead of
x/abs(r[-1])).  Own code; Fraction only; the chain construction mirrors the audited prototype
sturm() textually but is re-typed here (not imported).  Reports: the signs of the leading
coefficients of the canonical chain for the pinned PL (if all are positive the mutant builds
the identical chain, i.e. it is EQUIVALENT on the pinned reference); and a toy polynomial
x^3+x on (-1,1) where the mutant chain gives a wrong root count (a test that would kill it)."""
import json
from fractions import Fraction as F
from pathlib import Path
HERE = Path(__file__).resolve().parent
def trim(p):
    p = list(p)
    while p and p[-1] == 0: p.pop()
    return p
def rem(p, q):
    p = trim(p)
    while len(p) >= len(q):
        k = len(p)-len(q); s = p[-1]/q[-1]
        for j, c in enumerate(q): p[j+k] -= s*c
        p = trim(p)
    return p
def chain(p, signed):
    seq = [p, [i*p[i] for i in range(1, len(p))]]
    lead = []
    while True:
        r = [-x for x in rem(seq[-2], seq[-1])]
        if not r: break
        lead.append(r[-1] > 0)
        r = [x/(r[-1] if signed else abs(r[-1])) for x in r]
        seq.append(r)
    return seq, lead
def ev(p, x):
    y = F(0)
    for c in reversed(p): y = y*x + c
    return y
def var(seq, x):
    s = [v for v in (ev(p, x) for p in seq) if v]
    return sum((a > 0) != (b > 0) for a, b in zip(s, s[1:]))
ref = json.loads((HERE/'proto'/'reference_U.json').read_text())
p = [F(int(c)) for c in reversed(ref['coefficients_descending'])]
seq0, lead = chain(p, False)
seq1, _ = chain(p, True)
print('PL chain length', len(seq0), '| leading coefficients of -rem terms positive:', lead)
print('mutant chain identical to canonical chain on PL:', seq0 == seq1)
toy = [F(0), F(1), F(0), F(1)]   # x^3 + x, single real root 0
t0, tl = chain(toy, False); t1, _ = chain(toy, True)
print('toy x^3+x: -rem leading signs', tl, '| canonical V(-1)-V(1) =', var(t0, F(-1))-var(t0, F(1)),
      '| mutant V(-1)-V(1) =', var(t1, F(-1))-var(t1, F(1)), '(true root count 1)')
# Equivalence on the pinned reference: if no chain term p_k (k >= 1) has a root in [lo, hi], then
# for every L in (lo, hi) the only sign change between lo and L is that of p_0 at U, and a
# sign-flipped tail changes neither V(lo)-V(L) nor V(lo)-V(hi); outside the bracket the chain is
# unused.  Count roots of each p_k in the closed bracket with its own canonical Sturm chain
# (endpoints checked separately).
lo, hi = F(ref['isolating_interval'][0]), F(ref['isolating_interval'][1])
tot = 0
for k, pk in enumerate(seq0[1:], 1):
    if len(pk) < 2:
        continue
    sq, _ = chain(pk, False)
    n = var(sq, lo) - var(sq, hi) + (ev(pk, lo) == 0) + (ev(pk, hi) == 0)
    # var-difference counts DISTINCT roots in (lo, hi] when pk(lo) != 0; exact endpoints added
    tot += n
print('roots of chain terms p_1..p_m in [lo, hi] (distinct, by their own Sturm chains):', tot)
print('=> mutant', 'EQUIVALENT on the pinned reference' if tot == 0 else 'NOT shown equivalent')
