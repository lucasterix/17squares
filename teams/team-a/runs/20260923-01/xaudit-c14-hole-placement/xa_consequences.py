"""Auditor's own derivation of BGA-C14, BGA-COUNT and the PAT numbers from the AUDITOR's certificate
files (xa_curve.json, xa_line.json, xa_home.json; produced by xa_cert.py with the producer's bin
lists).  Exact Fractions.  Also a consistency test: every exact square available (19 witnesses x 3,
Team B's E1 at V) has area(T cap G) >= the certified step function at its tilt.
Step function F(t) = max theta over bins [a,b] with a <= t <= b (0 outside all bins); a claim
"all tilts <= tau impossible" is checked as: min over t in [0,tau] of F(t) exceeds the bound, where
the min of a max of indicator-weighted constants is attained on the finite set of bin endpoints and
open elementary intervals (both are checked).
usage: python3 xa_consequences.py"""
import json, glob, math
from fractions import Fraction as Fr
import xa_kernel as K
H2 = K.H2
P = '../c14-hole-placement/'

def load(cert, binfile):
    got = {(r['a_deg'], r['b_deg'], r['theta']): r for r in json.load(open(cert))['bins']}
    out = []
    for l in open(binfile):
        l = l.split('#')[0].strip()
        if not l: continue
        a, b, t = l.split()
        r = got[(a, b, t)]
        assert r['status'] == 'PASS' and r['n_unresolved'] == 0
        out.append((Fr(a), Fr(b), Fr(t)))
    return out

def F(bins, t):
    return max([th for a, b, th in bins if a <= t <= b] or [Fr(0)])

def pieces(bins, lo, hi):
    """points and open-interval midpoints covering [lo,hi]: F is constant on each open elementary piece."""
    pts = sorted({lo, hi} | {x for a, b, _ in bins for x in (a, b) if lo < x < hi})
    return pts + [(pts[i] + pts[i + 1]) / 2 for i in range(len(pts) - 1)]

def minF(bins, lo, hi):
    return min(F(bins, t) for t in pieces(bins, lo, hi))

def largest_tau(pred, bins, grid):
    """largest grid value tau such that pred(minF on [0,tau]) holds."""
    best = None
    for tau in grid:
        if pred(minF(bins, Fr(0), tau)): best = tau
        else: break
    return best

def main():
    G = load('xa_curve.json', P + 'bga_bins.txt')
    Lb = load('xa_line.json', P + 'line_bins.txt')
    Hb = load('xa_home.json', P + 'home_bins.txt')
    ok = True
    # (1) C14: all three tilts <= 221/20 impossible
    m = minF(G, Fr(0), Fr(221, 20))
    c1 = 3 * m > 2 * H2; ok &= c1
    print('BGA-C14(i): min M on [0,11.05] =', m, '3M - 2h^2 =', float(3 * m - 2 * H2), c1)
    # (2) t_mid <= 5 => t_max > T : need M(t_max) > 2h^2 - 2 min M[0,5]
    m5 = minF(G, Fr(0), Fr(5)); need = 2 * H2 - 2 * m5
    grid = [Fr(i, 4) for i in range(1, 181)]
    T2 = largest_tau(lambda v: v > need, G, grid)
    print('BGA-C14(ii): t_mid <= 5 deg forces t_max >', float(T2), 'deg; claimed: t_max < 25.75 impossible ->', T2 >= Fr(103, 4))
    ok &= T2 >= Fr(103, 4)
    # (4) counts
    claimed = {2: Fr(51, 4), 3: Fr(221, 20), 4: Fr(39, 4), 5: Fr(9), 6: Fr(17, 2), 7: Fr(33, 4), 17: Fr(13, 2)}
    grid2 = sorted(set([Fr(i, 20) for i in range(1, 900)]))
    res = {}
    for n in range(2, 18):
        cap = (n - 1) * H2          # N = 17-n, (16-N) h^2
        tau = largest_tau(lambda v: n * v > cap, G, grid2)
        res[n] = tau
    print('BGA-COUNT tau_n (largest 0.05-deg grid value with n*minM > (n-1)h^2):',
          [(n, float(t)) for n, t in res.items()])
    for n, t in claimed.items():
        good = res[n] >= t
        ok &= good
        print('   n =', n, 'claimed', float(t), 'verified', good)
    # n = 1: tilted square has zero area -> M must be 0 -> t > 27.25
    print('n=1: M > 0 on [0,27.25]:', minF(G, Fr(0), Fr(109, 4)) > 0)
    # PAT
    mlmax = max(th for _, _, th in Lb)
    home_ok = all(th > H2 / 2 for _, _, th in Hb) and minF(Hb, Fr(0), Fr(28)) > H2 / 2 and Fr(603, 10000) >= mlmax
    print('HOME theta > h^2/2 on [0,28] and 603/10000 >= max ML (diagonal-clique repair):', home_ok); ok &= home_ok
    mL125 = minF(Lb, Fr(0), Fr(25, 2)); c = 3 * mL125 > 2 * H2
    print('LINE-near: all tilts <= 12.5 impossible:', c); ok &= c
    m5L = minF(Lb, Fr(0), Fr(5)); needL = 2 * H2 - 2 * m5L
    TL = largest_tau(lambda v: v > needL, Lb, grid)
    print('LINE-near: t_mid <= 5 forces t_max >', float(TL), '(claimed >= 26):', TL >= 26); ok &= TL >= 26
    mL15 = minF(Lb, Fr(0), Fr(15)); c = 2 * mL15 > H2
    print('LINE-far: all tilts <= 15 impossible (pair bound):', c); ok &= c
    TLF = largest_tau(lambda v: m5L + v > H2, Lb, grid)
    print('LINE-far: t_mid <= 5 forces t_max >', float(TLF), '(claimed >= 26.5):', TLF >= Fr(53, 2)); ok &= TLF >= Fr(53, 2)
    # consistency: exact squares vs certified curve
    sqs = []
    for f in sorted(glob.glob(P + 'witness_*_*.json')):
        W = json.load(open(f))
        if 'squares' in W:
            sqs += [(Fr(q['x']), Fr(q['y']), Fr(q['cos']), Fr(q['sin'])) for q in W['squares']]
    import subprocess
    e = json.loads(subprocess.run(['/Library/Developer/CommandLineTools/usr/bin/git', 'show',
        '49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json'], capture_output=True, text=True).stdout)
    sqs += [(Fr(q['x']), Fr(q['y']), Fr(q['cos']), Fr(q['sin'])) for q in e['squares']]
    worst = None; worstpos = None; npos = 0
    for x, y, c, s in sqs:
        Pl = [(x + u * c - v * s, y + u * s + v * c) for u, v in ((Fr(1, 2), Fr(1, 2)), (Fr(-1, 2), Fr(1, 2)), (Fr(-1, 2), Fr(-1, 2)), (Fr(1, 2), Fr(-1, 2)))]
        a = sum(K.box_areas(Pl).values(), Fr(0))
        t = math.degrees(math.atan(float(min(abs(c), abs(s)) / max(abs(c), abs(s)))))
        # certified bound valid at t: use bins whose [a,b] contains t with a float margin of 1e-9 deg
        th = max([b3 for a3, b3_, b3 in [(aa, bb, tt) for aa, bb, tt in G] if float(a3) + 1e-9 < t < float(b3_) - 1e-9] or [Fr(0)])
        d = a - th
        worst = d if worst is None or d < worst else worst
        if th > 0:
            npos += 1; worstpos = d if worstpos is None or d < worstpos else worstpos
    print('consistency: min over', len(sqs), 'exact squares of area - M(t) =', float(worst), '(must be >= 0);',
          'over the', npos, 'squares with M(t) > 0:', float(worstpos))
    ok &= worst >= 0
    print('XA_CONSEQUENCES', 'PASS' if ok else 'FAIL')

if __name__ == '__main__':
    main()
