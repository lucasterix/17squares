"""controls_t14.py -- negative controls for T14-RC / T(theta*)-RC (exact; Fractions; standard library).

(1) E1 (archive/legacy_workspace/candidate_data.json; 60-digit decimals read as exact rationals) is an
    actual admissible packing at U < V.  Count its unsigned tilts > 1/64 rad exactly (tan of the unsigned
    tilt in [0,45 deg] against rational bounds of tan(1/64)): there are SEVEN, so E1 is not an R-C packing
    (R-C = exactly four tilts > 1/64 rad) and lies outside the domain of every statement of c13-t14.
(2) The same for Team B's exact rational packing at L = V (git show
    49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json; read-only git).
(3) Both packings also have a tilt > 17 deg (the E1 tilt ~50.2 deg has unsigned tilt ~39.8 deg), so they
    are outside the tilt range of the certificate as well (double exclusion; either suffices).
Expected output ends with 'CONTROLS_T14 PASS'."""
import json, os, subprocess
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'


def sin_cos_bounds(x, terms=30):
    """x rational in [0,1]: rational bounds of sin x, cos x (alternating Taylor series, decreasing terms)."""
    ps = []; S = Fr(0); term = Fr(x); k = 0
    while k < terms:
        S += term if k % 2 == 0 else -term
        ps.append(S); k += 1
        term = term * x * x / ((2 * k) * (2 * k + 1))
    pc = []; C = Fr(0); term = Fr(1); k = 0
    while k < terms:
        C += term if k % 2 == 0 else -term
        pc.append(C); k += 1
        term = term * x * x / ((2 * k - 1) * (2 * k))
    return min(ps[-2:]), max(ps[-2:]), min(pc[-2:]), max(pc[-2:])


# rational enclosure of tan(1/64): tlo < tan(1/64) < thi
slo, shi, clo, chi = sin_cos_bounds(Fr(1, 64))
TLO, THI = slo / chi, shi / clo
assert 0 < TLO < THI < Fr(15627, 1000000)
# rational upper bound of tan(17 deg): 17 deg < 17 * 3.1416 / 180 rad
x17 = Fr(17) * Fr(31416, 10000) / 180
slo17, shi17, clo17, chi17 = sin_cos_bounds(x17)
T17HI = shi17 / clo17


def count(squares):
    big = small = 0; above17 = 0
    for q in squares:
        c = abs(Fr(q['cos'])); sn = abs(Fr(q['sin']))
        tt = min(sn / c, c / sn) if sn > 0 and c > 0 else Fr(0)   # tan of the unsigned tilt in [0,45]
        if tt > THI:
            big += 1
            if tt > T17HI:
                above17 += 1
        elif tt < TLO:
            small += 1
        else:
            raise SystemExit('undecided tilt')
    return big, small, above17


J = json.load(open(os.path.join(ROOT, 'archive', 'legacy_workspace', 'candidate_data.json')))
b, sm, a17 = count(J['squares'])
assert b + sm == 17 and b == 7 and a17 >= 1, (b, sm, a17)
print('E1 (actual packing at U < V): tilts > 1/64 rad:', b, '; tilts > 17 deg:', a17,
      '-> not R-C (needs exactly 4): outside the domain, not excluded')
raw = subprocess.run([GIT, '-C', ROOT, 'show',
                      '49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json'],
                     capture_output=True, text=True, check=True).stdout
JB = json.loads(raw)
assert Fr(JB['L']) == Fr(11689, 2500)
b, sm, a17 = count(JB['squares'])
assert b + sm == 17 and b == 7 and a17 >= 1, (b, sm, a17)
print('Team B exact packing at L = V: tilts > 1/64 rad:', b, '; tilts > 17 deg:', a17,
      '-> not R-C: outside the domain, not excluded')
print('CONTROLS_T14 PASS')
