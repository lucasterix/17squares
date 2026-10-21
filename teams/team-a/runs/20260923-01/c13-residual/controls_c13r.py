"""controls_c13r.py -- negative controls for the new necessary conditions (exact where stated).

E1 is an actual admissible packing (archive, L = U, 60-digit decimals read as exact rationals) and
Team B's exact rational E1 at L = V (git show 49d4f23:...).  Every PROVED necessary condition of
C13_RESIDUAL.md that applies to general packings must hold on both:
  * Lemma RS (general form): on every horizontal / vertical line, sum of chords of the non-near-axis
    squares <= V - N(c), N(c) = number of cores (side s, concentric, of the near-axis squares) whose
    open projection contains c.  Checked exactly on all band lines through vertex coordinates and a
    grid of 40 lines per band, both directions.
  * Lemma PW (general form, N near-axis squares): at every phase b, sum_l ceil(excess_l)^+ <= 16 - N.
    Checked exactly on 200 phases.
E1 has N = 10 near-axis squares, so it is NOT an R-C packing; the R-C specialisations (caps
gamma + m_l, the value 3) do not apply to it and are not claimed on it.
usage: python3 controls_c13r.py   -> prints CONTROLS_C13R PASS
"""
from fractions import Fraction as Fr
import json, os, subprocess
from c13r_kernel import V, s, d, h, gamma

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', '..'))
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
TAN164_LO = Fr(15626, 1000000)      # < tan(1/64) = 0.01562627...: ratio <= TAN164_LO certifies tilt < 1/64; used to SORT
                                   # squares: tilt-0 squares of E1 have sin = 0 exactly

def load(which):
    if which == 'archive':
        dd = json.load(open(os.path.join(ROOT, 'archive/legacy_workspace/candidate_data.json')))
    else:
        txt = subprocess.run([GIT, '-C', ROOT, 'show', '49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json'],
                             capture_output=True, text=True, check=True).stdout
        dd = json.loads(txt)
    return [(Fr(q['x']), Fr(q['y']), Fr(q['cos']), Fr(q['sin'])) for q in dd['squares']]

def poly(x, y, c, sn):
    return [(x + u * c - v * sn, y + u * sn + v * c) for (u, v) in ((Fr(-1, 2), Fr(-1, 2)), (Fr(1, 2), Fr(-1, 2)), (Fr(1, 2), Fr(1, 2)), (Fr(-1, 2), Fr(1, 2)))]

def chord(P, cy, axis):
    # axis 1: horizontal line y = cy ; axis 0: vertical line x = cy
    o = 1 - axis
    xs = []
    n = len(P)
    for i in range(n):
        A, B = P[i], P[(i + 1) % n]
        if (A[axis] - cy) * (B[axis] - cy) < 0:
            xs.append(A[o] + (cy - A[axis]) * (B[o] - A[o]) / (B[axis] - A[axis]))
    return (max(xs) - min(xs)) if len(xs) >= 2 else Fr(0)

def main():
    ok = True
    for which in ('archive', 'teamB'):
        sq = load(which)
        near = [q for q in sq if abs(q[3]) <= TAN164_LO * abs(q[2]) and abs(q[3]) <= abs(q[2])]
        near += [q for q in sq if abs(q[2]) <= TAN164_LO * abs(q[3]) and q not in near]
        tilt = [q for q in sq if q not in near]
        N = len(near)
        # cores: concentric axis squares of side s
        cores = [((x - s / 2, x + s / 2), (y - s / 2, y + s / 2)) for (x, y, c, sn) in near]
        P = [poly(*q) for q in tilt]
        worst = None
        for axis in (1, 0):
            lines = set()
            for l in range(4):
                for j in range(1, 40):
                    lines.add(l * s + d + h * Fr(j, 40))
            for Q in P:
                for v in Q:
                    if 0 < v[axis] < V: lines.add(v[axis])
            for c in lines:
                Nc = sum(1 for (cx, cy) in cores if (cy if axis == 1 else cx)[0] < c < (cy if axis == 1 else cx)[1])
                tot = sum((chord(Q, c, axis) for Q in P), Fr(0))
                sl = V - Nc - tot
                worst = sl if worst is None else min(worst, sl)
                if sl < 0: ok = False
        # PW general
        pw_ok = True; pw_max = 0
        for j in range(1, 201):
            b = d + h * Fr(j, 201)
            for axis in (1, 0):
                need = 0
                for l in range(4):
                    c = b + l * s
                    tot = sum((chord(Q, c, axis) for Q in P), Fr(0))
                    e = tot - gamma
                    if e > 0:
                        need += -((-e.numerator) // e.denominator)
                pw_max = max(pw_max, need)
                if need > 16 - N: pw_ok = False
        ok &= pw_ok
        print(which, 'N_near', N, 'tilted', len(tilt), 'RS min slack %.6f' % float(worst),
              'PW max need', pw_max, '<= 16-N =', 16 - N, pw_ok)
    print('CONTROLS_C13R', 'PASS' if ok else 'FAIL')

if __name__ == '__main__':
    main()
