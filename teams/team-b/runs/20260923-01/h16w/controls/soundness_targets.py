"""Soundness control of the whole rule system (incl. rules E/CL/FLL) on VALID configurations
(Team B worker h16w, run 20260923-01).

Every configuration below is a valid 15-narrow + Z + free-disk configuration at its own L > V
(the four exact 16+disk exports of worker h16, verified here by h16w_exact.py; the exact cross at
4+985/1393; the float optima of this worker's campaign, labelled DISCOVERY), for every choice of
Z such that the other fifteen squares have width <= w1.  Since the rules are necessary conditions,
the generator (discovery/cover_search.js, TARGET mode: descend towards the configuration's
parameter point and try every rule on every cell containing it) must NEVER certify a cell
containing such a configuration.  Output: counts; any certified target is a soundness failure.
usage (repository root; needs node):
  python teams/team-b/runs/20260923-01/h16w/controls/soundness_targets.py [w1num/w1den ...]
expected last line: SOUNDNESS TARGET CONTROL PASS
"""
import glob
import json
import math
import os
import subprocess
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
H16W = os.path.dirname(HERE)
sys.path.insert(0, H16W)
import h16w_exact as X

ROOT = os.path.abspath(os.path.join(H16W, '..', '..', '..', '..', '..'))
V = 11689 / 2500


def fold(th):
    t = math.fmod(th, math.pi / 2)
    if t > math.pi / 4:
        t -= math.pi / 2
    if t <= -math.pi / 4:
        t += math.pi / 2
    return t


def to_fundamental(L, sq, p):
    """sq: list of (x, y, theta) floats; p disk centre; apply D4 so that p_x <= p_y <= L/2"""
    sq = list(sq)
    px, py = p
    if px > L / 2:
        px = L - px
        sq = [(L - x, y, -t) for x, y, t in sq]
    if py > L / 2:
        py = L - py
        sq = [(x, L - y, -t) for x, y, t in sq]
    if px > py:
        px, py = py, px
        sq = [(y, x, -t) for x, y, t in sq]
    return sq, (px, py)


def run_target(w1, L, sqz, p):
    x, y, t = sqz
    h = math.tan(fold(t) / 2)
    LN, LD = math.floor(L * 10 ** 9), 10 ** 9     # container rounded DOWN by < 1e-9
    half = LN / LD / 2 - 1e-9
    px, py = min(p[0], half), min(p[1], half)       # disk moved by < 3e-9 (all controls have larger slack)
    env = dict(os.environ, TARGET='%.15g,%.15g,%.15g,%.15g,%.15g' % (px, py, x, y, h))
    out = os.path.join(HERE, 'target', '_tmp.json')
    r = subprocess.run(['node', os.path.join(H16W, 'discovery', 'cover_search.js'), str(w1[0]), str(w1[1]),
                        out, '100', '0.0005', str(LN), str(LD)], env=env, capture_output=True, text=True)
    if os.path.exists(out):
        os.remove(out)
    if r.returncode != 0:
        return 'ERROR ' + r.stderr[-200:]
    return r.stdout.strip()


def configs():
    res = []
    for f in sorted(glob.glob(os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260923-01', 'h16', 'controls', 'exact_disk_*.json'))):
        L, sq, disks, _ = X.load(f)
        X.check_config(L, sq, disks)    # exact validity (own checker)
        fl = [(float(q[0]), float(q[1]), math.atan2(float(q[3]), float(q[2]))) for q in sq]
        res.append(('h16 export ' + os.path.basename(f), float(L), fl, (float(disks[0][0]), float(disks[0][1])), [X.width(q) for q in sq]))
    g = F(985, 1393)
    L = 4 + g
    sq = [(ox + i + F(1, 2), oy + j + F(1, 2), F(1), F(0)) for ox in (F(0), 2 + g) for oy in (F(0), 2 + g) for i in (0, 1) for j in (0, 1)]
    X.check_config(L, sq, [(L / 2, L / 2)])
    res.append(('exact cross 4+985/1393', float(L), [(float(q[0]), float(q[1]), 0.0) for q in sq], (float(L / 2), float(L / 2)), [F(1)] * 16))
    for f in sorted(glob.glob(os.path.join(H16W, 'campaign', 'w1029_*.json'))):
        d = json.load(open(f, encoding='utf-8'))
        b = d['best']
        fl = [(float(q['x']), float(q['y']), float(q['theta'])) for q in b['squares']]
        ws = [F(abs(math.cos(t)) + abs(math.sin(t))) for _, _, t in fl]
        res.append(('DISCOVERY float optimum ' + os.path.basename(f) + ' (residual %.1e)' % min(b['residuals'].values()),
                    float(b['L']), fl, (float(b['disk']['x']), float(b['disk']['y'])), ws))
    return res


def main(argv=None):
    # optional arguments (added at the rev-4 resume): width bounds as num/den; default = the
    # original three (1, 127/125, 1029/1000), whose run gave the 48-descent PASS recorded earlier
    argv = sys.argv[1:] if argv is None else argv
    w1list = tuple(tuple(int(v) for v in a.split('/')) for a in argv) or ((1, 1), (127, 125), (1029, 1000))
    total = 0
    for name, L, fl, p, ws in configs():
        if not L > V:
            raise SystemExit('control configuration with L <= V: ' + name)
        for w1 in w1list:
            wf = F(*w1)
            zs = [i for i in range(len(fl)) if all(ws[j] <= wf for j in range(len(fl)) if j != i)]
            for i in zs[:4]:
                sq, pp = to_fundamental(L, fl, p)
                r = run_target(w1, L, sq[i], pp)
                total += 1
                if not r.startswith('TARGET NOT CERTIFIED'):
                    raise SystemExit('SOUNDNESS FAILURE: %s, w1=%s, Z=%d: %s' % (name, w1, i, r))
            print('  %-58s L=%.7f w1=%s: %d choices of Z tested, none certified' % (name[:58], L, '%d/%d' % w1, min(4, len(zs))))
    print('  %d target descents, all NOT CERTIFIED' % total)
    print('SOUNDNESS TARGET CONTROL PASS')


if __name__ == '__main__':
    main()
