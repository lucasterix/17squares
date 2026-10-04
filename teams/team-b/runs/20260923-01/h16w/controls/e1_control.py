"""E1 / E1V negative control for H16W and Corollary M3 (Team B worker h16w, run 20260923-01).

H16W(w1) concerns fifteen squares of width <= w1 plus one arbitrary square; Corollary M3(w1)
says every packing with L <= V has at least three squares of width > w1.  The known packings
E1 (L = U < V; archive/legacy_workspace/candidate_data.json, 60 digits), E1V (exact rational,
L = V; runs/20260922-01/lp-branch/e1_rational_at_V.json) and squares_E1V of
runs/20260922-01/struct-extremal/e1v_certificate.json must therefore have at least three squares
of width > w1 for every certified w1; then no fifteen of their squares are narrow, and H16W
says nothing about them (vacuous).  E1V is re-verified as an admissible packing by the own
exact checker h16w_exact.py (squares only).
usage (repository root):
  python teams/team-b/runs/20260923-01/h16w/controls/e1_control.py
expected last line: E1 CONTROL PASS
"""
import json
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import h16w_exact as X

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..', '..'))
V = F(11689, 2500)


class ControlError(Exception):
    pass


def need(c, m):
    if not c:
        raise ControlError(m)


def main():
    w1s = [F(1), F(1029, 1000), F(5479, 5000)]
    # E1 (60-digit decimals; widths computed exactly from the recorded decimals)
    d = json.load(open(os.path.join(ROOT, 'archive', 'legacy_workspace', 'candidate_data.json'), encoding='utf-8'))
    ws = [abs(F(q['cos'])) + abs(F(q['sin'])) for q in d['squares']]
    for w1 in w1s:
        n = sum(1 for w in ws if w > w1)
        need(n >= 3, 'E1: fewer than 3 squares wider than %s' % w1)
    print('  E1 (L = U): %d squares; widths > 5479/5000: %d; all others width %.12f..%.12f'
          % (len(ws), sum(1 for w in ws if w > F(5479, 5000)),
             float(min(ws)), float(max(w for w in ws if w <= F(5479, 5000)))))
    # E1V rational at V
    p = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260922-01', 'lp-branch', 'e1_rational_at_V.json')
    d = json.load(open(p, encoding='utf-8'))
    L = F(d['L'])
    need(L == V, 'E1V: L != V')
    sq = [(F(q['x']), F(q['y']), F(q['cos']), F(q['sin'])) for q in d['squares']]
    X.check_config(L, sq, [])
    ws = [X.width(q) for q in sq]
    for w1 in w1s:
        need(sum(1 for w in ws if w > w1) >= 3, 'E1V: fewer than 3 wide')
    print('  e1_rational_at_V.json: exactly admissible at L = V (own checker); squares of width > w1: %s'
          % {str(w1): sum(1 for w in ws if w > w1) for w1 in w1s})
    # squares_E1V
    p = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260922-01', 'struct-extremal', 'e1v_certificate.json')
    d = json.load(open(p, encoding='utf-8'))
    sq = []
    for q in d['squares_E1V']:
        c, s = X.cs_of_tau(F(q['half_angle_tangent']))
        sq.append((F(q['cx']), F(q['cy']), c, s))
    X.check_config(V, sq, [])
    ws = [X.width(q) for q in sq]
    for w1 in w1s:
        need(sum(1 for w in ws if w > w1) >= 3, 'squares_E1V: fewer than 3 wide')
    print('  e1v_certificate.json squares_E1V: exactly admissible at L = V (own checker); squares of width > w1: %s'
          % {str(w1): sum(1 for w in ws if w > w1) for w1 in w1s})
    print('  => H16W is vacuous on E1/E1V (no fifteen narrow squares); M3 holds for them.')
    print('E1 CONTROL PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
