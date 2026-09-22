"""Round a float discovery configuration (discovery/runs/*.json: {"L", "X"}) to an exact rational
witness file with the Pythagorean E1-class tilts.  The rounding is NOT part of any certificate; the
output file is certified (or rejected) only by check_roff.py.

Usage: python make_witness.py DISCOVERY.json L_NUM/L_DEN OUT.json [DEN]
"""
import sys, json
from fractions import Fraction as F

TB = ('2436/3805', '2923/3805')        # theta_B = 2 atan(37/79)  ~ 50.1925 deg
TC = ('15051/18749', '11180/18749')    # theta_C = 2 atan(43/130) ~ 36.6053 deg
TILTED_B = (0, 3, 4, 5, 8, 13)          # E1 index order
TILTED_C = (7,)


def main():
    src, Ls, out = sys.argv[1], sys.argv[2], sys.argv[3]
    den = int(sys.argv[4]) if len(sys.argv) > 4 else 1000000
    d = json.load(open(src))
    sq = []
    for i, (x, y) in enumerate(d['X']):
        if i in TILTED_B:
            c, s = TB
        elif i in TILTED_C:
            c, s = TC
        else:
            c, s = '1', '0'
        sq.append({'x': str(F(round(x * den), den)), 'y': str(F(round(y * den), den)), 'cos': c, 'sin': s})
    W = {'L': str(F(Ls)), 'squares': sq,
         'provenance': 'rounded (denominator %d) from %s (float discovery, dtl-offset/discovery)' % (den, src.replace('\\', '/'))}
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(W, f, indent=1)
    print('wrote', out)


if __name__ == '__main__':
    main()
