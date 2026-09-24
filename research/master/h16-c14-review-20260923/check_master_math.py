"""Exact constants, conservative rank cuts, and portable path ordering.

The analytic arguments are in MASTER_LEMMAS.tex and REPORT.md. This script
checks their rational constants, not the validity of the analytic proofs.
"""
from fractions import Fraction as F
from pathlib import Path, PurePosixPath, PureWindowsPath
import json

V, W = F(11689, 2500), F(5479, 5000)
S = F(3937, 4000)

def require(value, message):
    if not value:
        raise ValueError(message)

def atan_bounds(x, n=24):
    partial = sum((-1)**k * x**(2*k+1)/F(2*k+1) for k in range(n))
    nxt = partial + (-1)**n*x**(2*n+1)/F(2*n+1)
    return min(partial, nxt), max(partial, nxt)

def width(m):
    return (1-m*m+2*m)/(1+m*m)

def main():
    p, q = atan_bounds(F(1,5)), atan_bounds(F(1,239))
    pi_lo, pi_hi = 16*p[0]-4*q[1], 16*p[1]-4*q[0]
    xlo, xhi = F(579,18000)*pi_lo, F(579,18000)*pi_hi
    require(0 < xlo < xhi < 1, 'angle range')
    upper = 1-xlo*xlo/2+xhi**4/24 + xhi-xlo**3/6+xhi**5/120
    require(upper < W, '5.79 degree bound must round down')
    # Width is increasing on [0,2/5], which contains the smaller root.
    den = 2**32
    lo, hi = 0, den//4
    while hi-lo > 1:
        mid = (lo+hi)//2
        if width(F(mid,den)) <= W:
            lo = mid
        else:
            hi = mid
    cut, nxt = F(lo,den), F(hi,den)
    require(F(1,64) < cut < nxt < F(2,5), 'cut range')
    require(width(cut) <= W < width(nxt), 'cut straddles width threshold')
    t=F(1,64)
    ell_lower=1-t-t*t/2-t**3/6
    require(ell_lower > S, 'core side')
    d=V-4*S
    require(64*(1-d)>V-1, 'W2 second normal impossible')
    require((V-4+d)**2 < 2, 'f minimum exceeds gap')
    names=['inputs/b/candidates/z.json','inputs/b/candidates/A.json','inputs/b/candidates/a.json']
    canonical=sorted(names)
    windows=sorted((PureWindowsPath(x) for x in names), key=lambda p:p.as_posix())
    posix=sorted((PurePosixPath(x) for x in names), key=lambda p:p.as_posix())
    require([p.as_posix() for p in windows]==[p.as_posix() for p in posix]==canonical,'portable ordering')
    result={'status':'MASTER_CONSTANTS_PASS','V':str(V),'width_threshold':str(W),
            'pair_low_cut':str(cut),'next_dyadic':str(nxt),
            'width_cut_margin':str(W-width(cut)),
            'degree_5_79_margin_lower':str(W-upper),
            'core_side_margin_lower':str(ell_lower-S),
            'small_cross_witness_m':'1/64',
            'small_cross_witness_excluded_by_pair_cut':True,
            'portable_ordering':'PASS'}
    (Path(__file__).parent/'results/master_constants.json').write_text(json.dumps(result,indent=2)+'\n')
    print('MASTER CONSTANTS PASS; pair cut',cut,'; core margin',ell_lower-S)

if __name__=='__main__':
    main()
