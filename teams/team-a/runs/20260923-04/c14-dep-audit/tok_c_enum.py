"""tok_c_enum.py -- c14-dep-audit: third, independently written exhaustive check of
C14-TOK (c) ("no token changes both indices") and of the intersection statement
(claim.json (g) = FOURTEEN Prop. enum (ii) = xaudit (h)).  Standard library, exact integers.

Model (necessary conditions only, FOURTEEN Lemma counts, re-derived in this worker's report):
  generic phases a1 < a2, b1 < b2; 14 tokens; at (a1,b1) the tokens occupy 14 distinct cells of
  {0..3}^2 (2 holes); column index drop delta_i = k_i(a1)-k_i(a2) in {0,1}, row drop
  eps_i in {0,1} (an index is nonincreasing and drops by at most 1 between generic phases,
  since a2-a1 < h < s); at each of the four phase pairs the 14 cells are distinct and inside
  {0..3}^2.  No order constraint is imposed (weaker model = superset of patterns).
Checks on every admissible two-phase pattern:
  (c)  no token has delta_i = eps_i = 1;
  (h)  if K(a1) != K(a2) and Lambda(b1) != Lambda(b2) then K(a1)&K(a2) and
       Lambda(b1)&Lambda(b2) are nonempty (as multisets).
With the argument "anydrop" the drop may be any integer >= 0 (a superset model, the one
used by the producer's and the auditor's unordered enumerations).
Run from anywhere:
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-04/c14-dep-audit/tok_c_enum.py
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-04/c14-dep-audit/tok_c_enum.py anydrop
Expected last lines (see REPORT.txt for the recorded outputs).
"""
from collections import Counter
import sys
from itertools import combinations, product

ANY = len(sys.argv) > 1 and sys.argv[1] == "anydrop"

CELLS = [(k, l) for k in range(4) for l in range(4)]


def valid_drops(tokens, axis):
    """All drop vectors on one axis (entries in {0,1}, or {0..index} with ANY) with
    distinct cells after the drop; returned as tuples."""
    out = []
    ranges = [range(0, (t[axis] + 1) if ANY else 2) for t in tokens]
    for vec in product(*ranges):
        cells = set()
        ok = True
        for (k, l), d in zip(tokens, vec):
            c = (k - d, l) if axis == 0 else (k, l - d)
            if c[axis] < 0 or c in cells:
                ok = False
                break
            cells.add(c)
        if ok:
            out.append(vec)
    return out


def missing(cells, axis):
    cnt = Counter(c[axis] for c in cells)
    return Counter({j: 4 - cnt[j] for j in range(4) if 4 - cnt[j] > 0})


patterns = both = vc = vh = 0
for holes in combinations(CELLS, 2):
    toks = [c for c in CELLS if c not in holes]
    dcols = valid_drops(toks, 0)
    drows = valid_drops(toks, 1)
    for dm in dcols:
        for em in drows:
            c22 = [(k - dm[i], l - em[i]) for i, (k, l) in enumerate(toks)]
            if len(set(c22)) != len(c22):
                continue
            patterns += 1
            if any(dm[i] and em[i] for i in range(len(toks))):
                vc += 1
            c11 = toks
            c21 = [(k - dm[i], l) for i, (k, l) in enumerate(toks)]
            c12 = [(k, l - em[i]) for i, (k, l) in enumerate(toks)]
            K1, K2 = missing(c11, 0), missing(c21, 0)
            L1, L2 = missing(c11, 1), missing(c12, 1)
            if K1 != K2 and L1 != L2:
                both += 1
                if not (K1 & K2) or not (L1 & L2):
                    vh += 1
ok = (vc == 0 and vh == 0)
print(f"TOK_C_ENUM{' anydrop' if ANY else ''} {'PASS' if ok else 'FAIL'} (patterns={patterns}, both_change={both}, "
      f"violations_c={vc}, violations_h={vh})")
