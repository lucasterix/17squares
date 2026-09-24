#!/usr/bin/env python3
"""Exact event-tie census for all catalogue rows (ext461-indep item 2).

In row (a,b,t,B), t = p/q, the capture-edge lines of site s = (x,y)/D are
alpha = alpha_s +- B/2 and beta = beta_s +- B/2 with
  alpha_s = (C X + S Y)/R, beta_s = (-S X + C Y)/R, X = x/D - L/2, Y = y/D - L/2,
  C = q^2-p^2, S = 2pq, R = q^2+p^2.
Two different lines of the same family coincide only if
  (i)  alpha_s = alpha_s'  (s != s'):  C dx + S dy = 0, |dx|,|dy| <= N = L*D;
       with C' = C/g, S' = S/g (g = gcd) the integer solutions are m(S',-C'),
       so a tie needs max(|C'|,|S'|) <= N; same criterion for beta;
  (ii) alpha_s' - alpha_s = B:  C dx + S dy = B R D, needing B*R*D integral
       (same for beta).
If neither criterion can hold, every row's arrangement has 4*#sites pairwise
distinct event lines: every arrangement vertex is a simple crossing of one
alpha-line and one beta-line.  (Domain edges are slanted unless S = 0.)
"""
import json
import sys
from fractions import Fraction as Fr
from math import gcd


def main():
    c = json.load(open(sys.argv[1]))
    D = c['coordinate_denominator']
    N = int(Fr(c['L']) * D)
    same_line_possible = []
    abut_possible = []
    axis_rows = []
    min_ratio_den = None
    for k, row in enumerate(c['entries']):
        a, b, t, B = map(Fr, row)
        p, q = t.numerator, t.denominator
        C, S, R = q * q - p * p, 2 * p * q, q * q + p * p
        if S == 0:
            axis_rows.append(k)
            continue
        g = gcd(C, S)
        m = max(abs(C // g), abs(S // g))
        min_ratio_den = m if min_ratio_den is None else min(min_ratio_den, m)
        if m <= N:
            same_line_possible.append(k)
        if (B * R * D).denominator == 1:
            abut_possible.append(k)
    out = {'rows': len(c['entries']), 'N': N,
           'rows_with_axis_parallel_core (S=0)': axis_rows,
           'rows_where_same_line_tie_possible': same_line_possible[:50],
           'n_same_line_possible': len(same_line_possible),
           'rows_where_abutting_tie_possible': abut_possible[:50],
           'n_abut_possible': len(abut_possible),
           'min_over_rows_of_max(|C/g|,|S/g|)': min_ratio_den,
           'conclusion': ('NO_EVENT_TIES_IN_ANY_ROW' if not same_line_possible and not abut_possible
                          and not axis_rows else 'TIES_POSSIBLE_IN_LISTED_ROWS')}
    print(json.dumps(out, indent=1))
    if len(sys.argv) > 2:
        open(sys.argv[2], 'w').write(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
