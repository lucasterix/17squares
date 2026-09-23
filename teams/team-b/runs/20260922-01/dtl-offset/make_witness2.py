"""Round a float discovery configuration (discovery/runs/*.json: {"L", "X"}) to an exact rational witness
with the Pythagorean tilts of discovery/tight_tilts.py (half-angle tangents 38167/81487 and 31041/93794,
within 1.1e-8 deg of E1's signed tilts; the exact bound is written into the file).  The rounding is NOT part
of any certificate; the output file is certified (or rejected) only by check_roff.py.

Usage: python make_witness2.py DISCOVERY.json L_NUM/L_DEN OUT.json [DEN]
"""
import sys, json, os
from fractions import Fraction as F
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'discovery'))
import tight_tilts as TT


def main():
    src, Ls, out = sys.argv[1], sys.argv[2], sys.argv[3]
    den = int(sys.argv[4]) if len(sys.argv) > 4 else 1000000
    d = json.load(open(src))
    tt = TT.tight_tilts()
    sq = []
    dmax = F(0)
    for i, (x, y) in enumerate(d['X']):
        c, s, tr, te = tt[i]
        # |theta_rational - theta_E1| = 2 |atan(tr) - atan(te)| <= 2 |tr - te|  (atan is 1-Lipschitz)
        dmax = max(dmax, 2 * abs(tr - te))
        sq.append({'x': str(F(round(x * den), den)), 'y': str(F(round(y * den), den)), 'cos': str(c), 'sin': str(s),
                   'half_angle_tangent': str(tr)})
    W = {'L': str(F(Ls)), 'squares': sq,
         'tilt_distance_to_E1_rad_upper_bound': str(dmax),
         'tilt_distance_note': 'max_i |theta_i - theta_i(E1 60-digit data)| <= 2 max_i |t_i - t_i(E1)| (radians), t = tan(theta/2)',
         'provenance': 'rounded (denominator %d) from %s (float discovery, dtl-offset/discovery); tilts discovery/tight_tilts.py' % (den, src.replace(os.sep, '/'))}
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(W, f, indent=1)
    print('wrote', out, ' tilt distance to E1 <= %.3e rad' % float(dmax))


if __name__ == '__main__':
    main()
