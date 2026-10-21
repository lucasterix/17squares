"""xa_controls.py -- negative controls of the audit xaudit-c13-t14 (own code, exact Fractions; standard library).

E1 (archive/legacy_workspace/candidate_data.json, 60-digit decimals read as exact rationals) is an actual
admissible packing at U < V; Team B's exact rational packing at L = V (git show 49d4f23:...) is one at V.
Neither may be excluded by T(27/2)-RC / T13-RC.  We count, exactly, the squares with unsigned tilt > 1/64 rad
(tan of the unsigned tilt in [0,45 deg] = min(|sin|/|cos|, |cos|/|sin|) compared with rational bounds of
tan(1/64)); R-C requires EXACTLY four.  We also count tilts > 27/2 deg and > 17 deg.
Own bounds: sin/cos are bracketed
by consecutive partial sums of their alternating Taylor series (terms decrease in absolute value for x <= 1),
and tan = sin/cos is bracketed by (sin_lo/cos_hi, sin_hi/cos_lo).  pi is bracketed by 3.14159 < pi < 3.1416.
Also checked: containment of every square in [0,L]^2 is NOT re-verified here (E1 admissibility is inherited /
Team B section D); this control only certifies that the packings lie OUTSIDE the audited domain.
Expected last line: XA_CONTROLS PASS
"""
import json, os, subprocess
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'


def brackets(x, n=25):
    x = Fr(x); assert 0 < x <= 1
    s_terms = []; acc = Fr(0); t = x
    for k in range(n):
        acc += t if k % 2 == 0 else -t
        s_terms.append(acc); t = t * x * x / ((2 * k + 2) * (2 * k + 3))
    c_terms = []; acc = Fr(0); t = Fr(1)
    for k in range(n):
        acc += t if k % 2 == 0 else -t
        c_terms.append(acc); t = t * x * x / ((2 * k + 1) * (2 * k + 2))
    slo, shi = sorted(s_terms[-2:]); clo, chi = sorted(c_terms[-2:])
    assert 0 < slo and 0 < clo
    return slo / chi, shi / clo           # tan_lo, tan_hi


PI_LO, PI_HI = Fr(314159, 100000), Fr(31416, 10000)
T64 = brackets(Fr(1, 64))
T135 = (brackets(Fr(27, 2) * PI_LO / 180)[0], brackets(Fr(27, 2) * PI_HI / 180)[1])
T17 = (brackets(17 * PI_LO / 180)[0], brackets(17 * PI_HI / 180)[1])


def classify(sq):
    c = abs(Fr(sq['cos'])); s = abs(Fr(sq['sin']))
    if c == 0 or s == 0:
        tt = Fr(0)
    else:
        tt = min(s / c, c / s)
    def cmp(tt, br):
        if tt > br[1]:
            return 1
        if tt < br[0]:
            return -1
        raise SystemExit('undecided')
    return cmp(tt, T64), cmp(tt, T135), cmp(tt, T17)


def report(name, squares):
    cl = [classify(q) for q in squares]
    big = sum(1 for a, _, _ in cl if a > 0)
    over135 = sum(1 for _, b, _ in cl if b > 0)
    over17 = sum(1 for _, _, c in cl if c > 0)
    print('%s: %d squares; tilts > 1/64 rad: %d; > 27/2 deg: %d; > 17 deg: %d; R-C (exactly four): %s'
          % (name, len(squares), big, over135, over17, big == 4))
    return len(squares) == 17 and big != 4


E1 = json.load(open(os.path.join(REPO, 'archive', 'legacy_workspace', 'candidate_data.json')))
ok1 = report('E1 (L = %s...)' % E1['L'][:12], E1['squares'])
p = subprocess.run([GIT, '-C', REPO, 'show', '49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json'],
                   capture_output=True, text=True)
TB = json.loads(p.stdout)
assert Fr(TB['L']) == Fr(11689, 2500)
ok2 = report('Team B packing at L = V', TB['squares'])
print('tan(1/64) in [%.9f, %.9f]' % (float(T64[0]), float(T64[1])))
print('XA_CONTROLS PASS' if ok1 and ok2 else 'XA_CONTROLS FAIL')
