#!/opt/homebrew/bin/python3
"""rc1-audit, items 1-2: RC1's construction executed on a contact-rich ACTUAL packing (E1).

Author: Team A run 20260923-03 worker rc1-audit.  Own code, stdlib only; no producer code
is imported or run.  This is a CONTROL experiment, not an improvement search: every side
L' used below for the positive runs is > U (certified by an own exact comparator), so
nothing here bears on s_17 < U.

What it does.  E1 (archive/legacy_workspace/candidate_data.json, 60-digit decimals of the
exact algebraic packing at U; Team A run-01 audit: within 4.94e-60 of the exact data) is
fed through the construction in the proof of RC1, made quantitative (Lemma RC1-Q of
REPORT.txt):
    lambda = L'/U,  S_i = lambda*a_i + R_i Q,  then rational rounding of the centres and of
    the circle parameter t_i = s_i/(1+c_i) (c = (1-t^2)/(1+t^2), s = 2t/(1+t^2)).
RC1-Q predicts: pair gaps >= (lambda-1) - 2*delta, wall margins >= (lambda-1)/2 - delta,
where delta bounds the point displacement.  The resulting 17 rational squares are then
checked EXACTLY by an own checker (vertices, strict containment in (0,L')^2, strict
separation of every one of the 136 pairs on one of the 4 edge normals), which alone
certifies them; the E1 decimals are not trusted for that conclusion.

Runs:
  A  L' = V = 11689/2500                     (positive; expected PASS, strict)
  B  L' = ceil(U*10^20)/10^20 (> U, certified) (positive; expected PASS, strict)
  M1 mutation: skip the dilate-and-shrink step (lambda := 1), round E1 at L' of run B
     (expected FAIL: E1's contacts are not opened, rounding creates overlaps/wall hits)
  M2 mutation: L' = 4.67553009360455 < U (15-digit truncation of U), same construction
     (lambda < 1; expected FAIL. A PASS here would be a claimed improvement and would
      require a separate audit before any statement is made.)
  R  for M1 and M2: Lemma RC1-A (penetration repair) with eps = exact worst violation,
     centres scaled by 1/(1-2 eps) + 10^-50; expected: strict packing, side > U.
Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/rc1-audit/rc1_construct_control.py
Exit code 0 iff A and B pass (sides > U), M1 and M2 fail, and both RC1-A repairs pass
strictly with sides > U.  float() is used only for printed / JSON display values.
"""
from fractions import Fraction as F
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))

PL_DESC = [4775, -190430, 3501307, -39318012, 300416928, -1640654808, 6502333062,
           -18310153596, 32970034584, -18522084588, -93528282146, 350268230564,
           -662986732745, 808819596154, -660388959899, 358189195800, -126167814419,
           26662976550, -2631254953]          # checked == reference_U.json by ref_U_sturm.py
LO, HI = F(9351, 2000), F(11689, 2500)


def peval_desc(c, x):
    r = F(0)
    for a in c:
        r = r * x + a
    return r


SIGN_LO = (peval_desc(PL_DESC, LO) > 0) - (peval_desc(PL_DESC, LO) < 0)
assert SIGN_LO == -1 and peval_desc(PL_DESC, HI) > 0


def compare_U(r):
    """sign-based comparator (validity: ref_U_sturm.py C5/C6: unique simple root in (LO,HI))"""
    if r <= LO:
        return 'less'
    if r >= HI:
        return 'greater'
    v = peval_desc(PL_DESC, r)
    if v == 0:
        return 'equal'
    return 'less' if (v > 0) - (v < 0) == SIGN_LO else 'greater'


def U_interval(bits):
    a, b = LO, HI
    while b - a > F(1, 2 ** bits):
        m = (a + b) / 2
        if compare_U(m) == 'less':
            a = m
        else:
            b = m
    return a, b


def rnd(x, k):
    """nearest rational with denominator 10^k"""
    return F(round(x * 10 ** k), 10 ** k)


def build(E1, Uapprox, Lp, k, shrink=True):
    """RC1 construction: dilate by lambda, keep unit squares, round to 10^-k."""
    lam = Lp / Uapprox if shrink else F(1)
    sq = []
    for q in E1:
        x, y, c, s = q
        t = s / (1 + c)                      # c > 0 for every E1 square (checked)
        tp = rnd(t, k)
        cp = (1 - tp * tp) / (1 + tp * tp)
        sp = 2 * tp / (1 + tp * tp)
        sq.append((rnd(lam * x, k), rnd(lam * y, k), cp, sp))
    return sq


def verts(q):
    x, y, c, s = q
    return [(x + (e * c - d * s) / 2, y + (e * s + d * c) / 2)
            for e, d in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


def check_packing(sq, Lp):
    """exact: returns (ok_strict, min_wall_margin, min_pair_gap, worst_pair)"""
    assert len(sq) == 17
    for (_, _, c, s) in sq:
        assert c * c + s * s == 1
    V = [verts(q) for q in sq]
    wall = min(min(px, py, Lp - px, Lp - py) for vs in V for (px, py) in vs)
    gmin, worst = None, None
    for i in range(17):
        for j in range(i + 1, 17):
            best = None
            for (_, _, c, s) in (sq[i], sq[j]):
                for (nx, ny) in ((c, s), (-s, c)):          # unit normals (c^2+s^2 = 1)
                    pa = [nx * px + ny * py for (px, py) in V[i]]
                    pb = [nx * px + ny * py for (px, py) in V[j]]
                    g = max(min(pb) - max(pa), min(pa) - max(pb))
                    best = g if best is None or g > best else best
            if gmin is None or best < gmin:
                gmin, worst = best, (i, j)
    return (wall > 0 and gmin > 0), wall, gmin, worst


def main():
    data = json.load(open(os.path.join(ROOT, 'archive/legacy_workspace/candidate_data.json')))
    E1 = []
    for q in sorted(data['squares'], key=lambda d: d['i']):
        E1.append(tuple(F(q[k]) for k in ('x', 'y', 'cos', 'sin')))
    assert all(q[2] > 0 for q in E1), 'every E1 square has cos > 0 (t = s/(1+c) is safe)'
    Ul, Uh = U_interval(260)
    Um = (Ul + Uh) / 2                       # |Um - U| < 2^-260
    V = F(11689, 2500)
    LB = F(-((-Uh * 10 ** 20).__floor__()), 10 ** 20)     # ceil(U*10^20)/10^20 via Uh
    runs = [('A', V, 14, True, True), ('B', LB, 34, True, True),
            ('M1', LB, 34, False, False), ('M2', F('4.67553009360455'), 34, True, False)]
    report = {}
    allok = True
    for name, Lp, k, shrink, expect in runs:
        cmpres = compare_U(Lp)
        lam1 = Lp / Um - 1
        sq = build(E1, Um, Lp, k, shrink)
        ok, wall, gap, worst = check_packing(sq, Lp)
        good = (ok == expect)
        allok &= good
        row = {'L_prime': str(Lp), 'L_prime_vs_U': cmpres, 'rounding_denominator': f'10^{k}',
               'dilate_and_shrink': shrink, 'strict_packing': ok, 'expected': expect,
               'lambda_minus_1_approx': float(lam1),
               'min_wall_margin_approx': float(wall), 'predicted_wall_floor_approx': float(lam1 / 2),
               'min_pair_gap_approx': float(gap), 'predicted_pair_floor_approx': float(lam1),
               'worst_pair': worst}
        report[name] = row
        print(f"{'OK ' if good else 'BAD'} run {name}: L'={float(Lp):.22g} ({cmpres} than U), "
              f"strict packing={ok} (expected {expect}); lambda-1~{float(lam1):.4e}, "
              f"min wall~{float(wall):.4e} vs (lambda-1)/2~{float(lam1/2):.4e}, "
              f"min pair gap~{float(gap):.4e} vs lambda-1~{float(lam1):.4e} at pair {worst}",
              flush=True)
        if name in ('M1', 'M2'):
            # Lemma RC1-A (penetration repair): eps = worst violation measured EXACTLY on
            # edge normals / walls; centres scaled by lam2 > 1/(1-2 eps) give a strict packing
            # in [0, lam2*L']^2.  The repaired side is then compared with U.
            eps = max(F(0), -wall, -gap)
            lam2 = 1 / (1 - 2 * eps) + F(1, 10 ** 50)
            sq2 = [(lam2 * x, lam2 * y, c, s) for (x, y, c, s) in sq]
            L2 = lam2 * Lp
            ok2, wall2, gap2, worst2 = check_packing(sq2, L2)
            cmp2 = compare_U(L2)
            allok &= ok2 and cmp2 == 'greater'
            row['repair_RC1A'] = {'eps_approx': float(eps), 'repaired_side_vs_U': cmp2,
                                  'repaired_strict_packing': ok2,
                                  'repaired_side_minus_U_approx': float(L2 - Um),
                                  'min_wall_approx': float(wall2), 'min_gap_approx': float(gap2)}
            print(f"    RC1-A repair of {name}: eps~{float(eps):.4e}, repaired side - U ~ "
                  f"{float(L2 - Um):.4e} ({cmp2} than U), strict packing={ok2}, "
                  f"min wall~{float(wall2):.3e}, min gap~{float(gap2):.3e}", flush=True)
        if name in ('A', 'B'):
            allok &= (cmpres == 'greater')
            # the certificate itself (exact rationals) for runs A and B
            with open(os.path.join(HERE, f'rc1_control_{name}.json'), 'w') as fh:
                json.dump({'note': 'RC1 construction applied to E1; CONTROL at L\' > U, not an improvement',
                           'L': str(Lp),
                           'squares': [{'x': str(a), 'y': str(b), 'cos': str(c), 'sin': str(s)}
                                       for (a, b, c, s) in sq]}, fh, indent=0)
    with open(os.path.join(HERE, 'rc1_control_summary.json'), 'w') as fh:
        json.dump(report, fh, indent=1)
    print('RESULT:', 'ALL AS EXPECTED' if allok else 'UNEXPECTED OUTCOME')
    return 0 if allok else 1


if __name__ == '__main__':
    sys.exit(main())
