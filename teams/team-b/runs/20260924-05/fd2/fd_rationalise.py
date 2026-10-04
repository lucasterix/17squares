"""fd_rationalise.py -- turn a polished FLOAT configuration (output of discovery/fd_search.js polish) into an
exact rational fd2 configuration and decide it with fd_exact.py (Team B worker fd2, run 20260924-05).
Stdlib only, Fractions, explicit raises.  The float input is discovery data; only the exact check decides.

Rounding: centres to 1e-12; t = tan(theta/2) to 1e-12 (narrow squares: |t| reduced until the exact width
(1 - t^2 + 2|t|)/(1 + t^2) <= w); L: V if the float L is V to 1e-12, else ceil(L * 1e9)/1e9; disk radius:
'half' -> 1/2 exactly, else r_x = floor((r_p + eta/2) * 1e9)/1e9 (r_p, eta from the polish record).

usage (repo root, D = teams/team-b/runs/20260924-05/fd2):
  python D/fd_rationalise.py <polished.json> <m> <w> <half|auto> <out_exact.json>
Prints the exact verdict; writes <out_exact.json> only if the configuration is exactly valid.
"""
import json
import math
import os
import sys
from fractions import Fraction as F

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fd_exact as X  # noqa: E402

D12 = 10 ** 12


def rat(x, den=D12):
    return F(round(float(x) * den), den)


def narrow_t(theta, w):
    t = rat(math.tan(float(theta) / 2))
    sgn = 1 if t >= 0 else -1
    n = abs(t.numerator * (D12 // t.denominator)) if t != 0 else 0
    tt = F(n, D12)
    steps = 0
    while X.width_of_t(tt) > w:
        n -= 1
        steps += 1
        if steps > 10 ** 6:
            raise X.CheckError('narrow tilt far outside the width bound')
        tt = F(n, D12)
    return sgn * tt, steps


def main(argv):
    if len(argv) < 6:
        print(__doc__)
        return 2
    src, m, w, rmode, out = argv[1], int(argv[2]), F(argv[3]), argv[4], argv[5]
    d = json.load(open(src, encoding='utf-8'))
    Lf = float(d['L'])
    L = X.V if abs(Lf - float(X.V)) < 1e-12 else F(math.ceil(Lf * 10 ** 9), 10 ** 9)
    squares, recs, clamps, tan_ok = [], [], 0, True
    for e in d['squares']:
        x, y = rat(e['x']), rat(e['y'])
        if e['role'] == 'narrow':
            t, st = narrow_t(e['theta'], w)
            clamps += 1 if st else 0
            tan_ok = tan_ok and X.narrow_tan_ok(t, w)
        else:
            t = rat(math.tan(float(e['theta']) / 2))
        squares.append(X.sq_t(x, y, t))
        recs.append({'x': str(x), 'y': str(y), 't': str(t), 'role': e['role']})
    px, py = rat(d['disk']['x']), rat(d['disk']['y'])
    if rmode == 'half':
        r = F(1, 2)
    else:
        r = F(math.floor((float(d['r_p']) + float(d['eta']) / 2) * 10 ** 9), 10 ** 9)
    disk = (px, py, r)
    try:
        ok, inf = X.fd_verdict(L, squares, [disk], m, w)
    except X.CheckError as e:
        print('EXACT CHECK FAILED (configuration invalid): %s' % e)
        return 1
    print('EXACT: valid configuration of 16 unit squares + open disk of radius r = %s (%.9f) in [0,L]^2, L = %s (%.9f)'
          % (r, float(r), L, float(L)))
    print('  min SAT gap %.3e, min disk-square dist^2 %.9f (r^2 = %.9f), narrow count at w = %s: %d, largest narrow '
          'width %.9f, narrow tilts clamped: %d'
          % (float(inf['min_sat_gap']), float(inf['min_disk_square_dist2']), float(r * r), w, inf['n_narrow_at_w'],
             float(inf['largest_narrow_width']), clamps))
    print('  designated narrow squares: |tan(theta/2)| <= t_w exactly for all: %s' % tan_ok)
    print(('  FD_%d(%s) WITNESS (relaxation witness: 16 squares + a disk; not a packing)' % (m, w)) if ok
          else ('  not an FD_%d(%s) witness: %s' % (m, w, '; '.join(inf['reasons']))))
    res = {'note': 'EXACT rational fd2 configuration (16 closed unit squares + one open disk), rationalised from '
                   'the polished float configuration %s; decided by fd_exact.py. Squares: centre (x, y), '
                   'rotation cos = (1-t^2)/(1+t^2), sin = 2t/(1+t^2). This is a relaxation object, NOT a packing '
                   'of 17 squares.' % os.path.basename(src),
           'L': str(L), 'm': m, 'w': str(w), 'squares': recs,
           'disk': {'x': str(px), 'y': str(py), 'r': str(r)},
           'exact_verdict': {'valid': True, 'fd_witness': ok, 'reasons': inf['reasons'],
                             'designated_narrow_tan_le_t_w': tan_ok,
                             'min_sat_gap_float': float(inf['min_sat_gap']),
                             'min_disk_square_dist2': str(inf['min_disk_square_dist2']),
                             'narrow_count_at_w': inf['n_narrow_at_w'],
                             'largest_narrow_width': str(inf['largest_narrow_width']),
                             'largest_narrow_width_float': float(inf['largest_narrow_width'])}}
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(res, indent=1) + '\n')
    print('  written %s' % out)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
