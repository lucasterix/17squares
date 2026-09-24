"""bit-audit: consistency check of the counts in BIT_COMPLEXITY.tex (493b301e)
against the frozen construction of ROTATION_ARCS.tex Thm 8 (bcaef021).
Exact integers only; explicit raises; never run with -O.

Per open sector: at most 8m+4 lines (frozen line 435), C(8m+4,2) pairs,
8m+4 rows per pair, each nonzero row with at most 4 roots, so R <= 4(8m+4)
events, at most 2R+1 candidates (roots and cell samples), each tested against
8m+4 rows.  At most m+1 open sectors (frozen lines 405-409).
Checked for m = 0..200 against the explicit constants of the earlier partial
read (ADDENDUM_ITEM7_v2.md at ca2dd007, Q1):
  sign queries           <= 16640 (m+1)^5
  merge-sort comparisons <= 7168 (m+1)^4 ceil(log2(m+2))
  event polynomials      <= 256 (m+1)^4
plus the fixed-angle endpoint work: 2 endpoints x pairs x rows <= 2*32*8 (m+1)^4.
Replay: python counts_check.py ; last line COUNTS_CHECK PASS.
"""
from math import comb


def clog2(n):
    return (n - 1).bit_length() if n > 1 else 0


def main():
    worst = {'queries': 0, 'comparisons': 0, 'polys': 0, 'endpoint_ops': 0}
    for m in range(201):
        lines = 8 * m + 4
        sectors = m + 1
        pairs = comb(lines, 2)
        R = 4 * lines
        cand = 2 * R + 1
        queries = sectors * pairs * cand * lines
        comps = sectors * pairs * R * clog2(R)
        polys = sectors * pairs * lines
        endpoint_ops = 2 * sectors * pairs * lines
        if queries > 16640 * (m + 1) ** 5:
            raise AssertionError(('queries', m))
        if comps > 7168 * (m + 1) ** 4 * max(1, clog2(m + 2)):
            raise AssertionError(('comparisons', m))
        if polys > 256 * (m + 1) ** 4:
            raise AssertionError(('polys', m))
        if endpoint_ops > 512 * (m + 1) ** 4:
            raise AssertionError(('endpoint', m))
        worst['queries'] = max(worst['queries'], queries / (m + 1) ** 5)
        worst['comparisons'] = max(worst['comparisons'], comps / ((m + 1) ** 4 * max(1, clog2(m + 2))))
        worst['polys'] = max(worst['polys'], polys / (m + 1) ** 4)
        worst['endpoint_ops'] = max(worst['endpoint_ops'], endpoint_ops / (m + 1) ** 4)
    print({k: round(v, 2) for k, v in worst.items()})
    print('COUNTS_CHECK PASS')


if __name__ == '__main__':
    main()
