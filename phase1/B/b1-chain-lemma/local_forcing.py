"""local_forcing.py -- local forcing of the E1 chain relations by disjointness alone.
For each chain pair (A,B) of E1 and each of the 8 candidate separations of Lemma 2.3
(A <_n B or B <_n A, n a face normal of A or B) compute the gap g at E1 with mpmath interval
arithmetic (80-digit enclosures, radius 1e-70 around every coordinate/angle).
The chain relation has g = 0; every other relation must have g <= -m (margin m > 0).
Perturbation bound (Lemma 6.2 of chain_lemma.tex): if every centre moves by <= rho and every angle by
<= a, then |Delta g| <= a(|d| + 2 rho + 1) + 2 rho, d = z_B - z_A.  Hence every non-chain relation stays
impossible, i.e. the chain relation (in the rotated frame) is FORCED, as long as
  a(|d| + 2 rho + 1) + 2 rho < m    for all non-chain relations of all 5 pairs.
Output: margins, the admissible (rho, a) curve, results/local_forcing.json."""
import sys, json
import mpmath as mp
mp.mp.dps = 80
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-local-e1')
import e1 as E
HERE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma'
iv = mp.iv
iv.dps = 80
R = mp.mpf(10)**-70
def I(x): return iv.mpf([x - R, x + R])
SQ = {i: (I(x), I(y), I(a)) for i, (x, y, a) in enumerate(E.SQ)}
PI2 = iv.pi/2
def om(t): return abs(iv.cos(t)) + abs(iv.sin(t))
def gap(A, B, psi):
    """g_n(Q_A,Q_B) = n.(z_B-z_A) - (om(phi_A-psi)+om(phi_B-psi))/2 , n = (cos psi, sin psi)"""
    xa, ya, pa = SQ[A]; xb, yb, pb = SQ[B]
    c, s = iv.cos(psi), iv.sin(psi)
    return c*(xb - xa) + s*(yb - ya) - (om(pa - psi) + om(pb - psi))/2
pairs = [(2, 6, 'e2'), (6, 3, 'u'), (3, 8, 'u'), (8, 0, 'u'), (0, 14, 'u')]
out = {}
allrel = []
for A, B, lab in pairs:
    rows = []
    for owner in (A, B):
        for k in range(4):
            psi = SQ[owner][2] + k*PI2          # the 4 outer face normals of 'owner'
            g = gap(A, B, psi)                   # A <_n B
            rows.append(dict(owner=owner, k=k, psi_deg=float(psi.a)*57.29577951308232, rel=f'{A}<{B}', g_lo=float(g.a), g_hi=float(g.b)))
    # the chain relation: the maximal gap (should be 0 within the enclosure)
    best = max(rows, key=lambda r: r['g_hi'])
    others = [r for r in rows if not (abs(r['psi_deg'] - best['psi_deg']) % 360 < 1e-9)]
    # rows with the same psi (both squares share the normal) are the same relation: drop duplicates of best
    m = -max(r['g_hi'] for r in others)
    xa, ya, _ = SQ[A]; xb, yb, _ = SQ[B]
    dist = float(iv.sqrt((xb - xa)**2 + (yb - ya)**2).b)
    out[f'{A}-{B}'] = dict(chain_relation=best, margin_others=m, centre_distance=dist, rows=rows)
    allrel.append((m, dist))
    print(f'pair {A}-{B}: chain rel psi={best["psi_deg"]:.6f} g in [{best["g_lo"]:.2e},{best["g_hi"]:.2e}]  margin of other relations m={m:.6f}  |d|={dist:.4f}')
# admissible radii: a(|d|+2rho+1)+2rho < m for all pairs
def ok(rho, a): return all(a*(d + 2*rho + 1) + 2*rho < m for m, d in allrel)
curve = []
for rho in [0, 1e-4, 1e-3, 2e-3, 5e-3, 1e-2, 2e-2]:
    lo, hi = 0.0, 1.0
    if not ok(rho, 0.0): curve.append((rho, None)); continue
    for _ in range(60):
        mid = (lo + hi)/2
        if ok(rho, mid): lo = mid
        else: hi = mid
    curve.append((rho, lo))
    print(f'rho={rho:g}: angles may move by up to a={lo:.6f} rad = {lo*57.29577951:.4f} deg')
out['admissible_curve_rho_a'] = curve
out['min_margin'] = min(m for m, d in allrel)
json.dump(out, open(HERE + '/results/local_forcing.json', 'w'), indent=1)
