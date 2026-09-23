"""Disk-only negative control C2 for H16W (Team B worker h16w, run 20260923-01; written at the
rev-4 resume to make the earlier manual ZDISK runs replayable).

The exact method-limit witnesses A and B (15 axis squares + two disjoint free open disks of
radius 1/2 in [0, 467/100]^2, hence also in [0, V]^2) satisfy every rule of the H16W rule
system when Z is replaced by the second disk (all rules are necessary conditions for fifteen
narrow interiors plus two disjoint open sets avoiding them).  So the generator, run in control
mode ZDISK=1 (Z tested only through its inscribed disk), must NEVER certify a cell containing
such a configuration, at L = 467/100 and at L = V, for every width bound: the inscribed-disk
route cannot prove H16W, and Z's actual geometry is necessary.

For each witness, each assignment (which disk is D, which is the inscribed disk of Z) and each
w1, the configuration is mapped into the D4 fundamental domain of the disk D and the generator
descends (TARGET mode) towards its parameter point.
usage (repository root; needs node):
  python teams/team-b/runs/20260923-01/h16w/controls/zdisk_control.py [w1num/w1den ...]
expected last line: ZDISK CONTROL PASS
"""
import os
import subprocess
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
H16W = os.path.dirname(HERE)
sys.path.insert(0, H16W)
import h16w_exact as X

V = F(11689, 2500)


def to_fundamental(L, p, c):
    px, py = p
    cx, cy = c
    if px > L / 2:
        px, cx = L - px, L - cx
    if py > L / 2:
        py, cy = L - py, L - cy
    if px > py:
        px, py, cx, cy = py, px, cy, cx
    return (px, py), (cx, cy)


def run_target(w1, L, p, c):
    env = dict(os.environ, ZDISK='1',
               TARGET='%.15g,%.15g,%.15g,%.15g,0' % (float(p[0]), float(p[1]), float(c[0]), float(c[1])))
    out = os.path.join(HERE, 'target', '_tmp_zdisk.json')
    r = subprocess.run(['node', os.path.join(H16W, 'discovery', 'cover_search.js'), str(w1.numerator),
                        str(w1.denominator), out, '100', '0.0005', str(L.numerator), str(L.denominator)],
                       env=env, capture_output=True, text=True)
    if os.path.exists(out):
        os.remove(out)
    if r.returncode != 0:
        return 'ERROR ' + r.stderr[-300:]
    return r.stdout.strip()


def main(argv):
    w1s = [F(*(int(v) for v in a.split('/'))) for a in argv] or [F(1), F(1029, 1000), F(207, 200)]
    total = 0
    for name in ('witness_A_15sq_2disks_L467_100.json', 'witness_B_15sq_2disks_L467_100.json'):
        Lw, sq, disks, _ = X.load(os.path.join(HERE, name))
        X.check_config(Lw, sq, disks)       # exact validity (own checker): raises on failure
        if len(disks) != 2 or len(sq) != 15:
            raise SystemExit('unexpected witness shape ' + name)
        if any(X.width(q) != 1 for q in sq):
            raise SystemExit('witness squares not axis-parallel ' + name)
        for L in (Lw, V):
            if not (Lw <= L <= V):
                raise SystemExit('bad container')
            for iD in (0, 1):
                p, c = to_fundamental(L, disks[iD], disks[1 - iD])
                for w1 in w1s:
                    r = run_target(w1, L, p, c)
                    total += 1
                    if not r.startswith('TARGET NOT CERTIFIED'):
                        raise SystemExit('ZDISK CONTROL FAILURE (%s, L=%s, D=disk%d, w1=%s): %s'
                                         % (name, L, iD, w1, r))
            print('  %s at L = %s: both disk assignments x %d widths: NOT CERTIFIED (as required)'
                  % (name, L, len(w1s)))
    print('  %d disk-only target descents, none certified' % total)
    print('ZDISK CONTROL PASS')


if __name__ == '__main__':
    main(sys.argv[1:])
