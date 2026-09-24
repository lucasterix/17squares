<!-- Materialized by the Team A spawner from the worker's structured final output (wf_8aad1c6b-831). -->

# Objection resolution: resolve/xaudit-area-scope-f0

- resolution: **repair**
- severity_if_defect: proof-gap

## Derivation

# Resolver xaudit-area-scope-f0: objection O1 (xaudit-area-scope) on TEAM-A-R06-UG, corollary (ii)

(The harness refused REPORT.md, so the report is REPORT.txt in teams/team-a/runs/20260924-06/resolve/xaudit-area-scope-f0/.)

- Claim: TEAM-A-R06-UG, corollary (ii) only.
- Objection: xaudit-area-scope, verdict GAP, item O1. The written proof of (ii), "take s' slightly above (L-1/sqrt2)/4; all the constraints hold for L < 4+1/sqrt2", fails for small L. The adversary's instance is L=3, s'=3/5, where h'=0. Their proposed repair is s' in (max((L-r)/4, L/5), min(L/4, (L+r)/5, 1)) with r=1/sqrt2.
- Inputs: uncommitted working-tree files at worktree HEAD 156abe70. sha256 prefixes: area-scope/REPORT.txt 4f2a35ae, claim_ug.json 07308fa3, as_ug.py 83f6ec12, xaudit-area-scope/REPORT.txt 52344c9e, xa_ug.py 4a036339. These match the adversary's pins.
- Resolver: xaudit-area-scope-f0, neither author nor adversary. The checker is my own code; I did not import or run as_ug.py or xa_ug.py.
- STATUS: RESOLVED BY REPAIR.
  - The written step is false; the exact counterexample is confirmed.
  - The statement of corollary (ii) is true.
  - The repair interval is proved sufficient. It is exactly the admissible set cut by s'<1.
  - After the repair, corollary (ii) is PROVED. There is no coverage change.
- Conventions: closed unit squares in [0,L]^2 with disjoint interiors; boundary contact is allowed. A probe counts only if it lies in an OPEN interior and in the OPEN container (0,L)^2. The width is w = |cos t| + |sin t|, and r = 1/sqrt2.

## 1.1 Lemma A (PROVED): the admissible set is an explicit interval
The hypotheses are d' = L-4s' > 0, 2d'^2 < 1, h' = s'-d' > 0, 2h'^2 < 1 and 5s' > L.
- Since h' = 5s'-L, the conditions h' > 0 and 5s' > L are the same.
- For x > 0, 2x^2 < 1 holds iff x < r.
- d' > 0 iff s' < L/4, and d' < r iff s' > (L-r)/4.
- h' > 0 iff s' > L/5, and h' < r iff s' < (L+r)/5.

Hence s' is admissible iff s' lies in I(L) = (max((L-r)/4, L/5), min(L/4, (L+r)/5)). QED

## 1.2 The written step: the objection is valid, with a sharpened boundary
Write s' = (L-r)/4 + e. Then d' = r-4e and h' = (L-5r)/4 + 5e.
- **L < 5r.** For every e in (0, (5r-L)/20] we get h' <= 0. So the whole nonempty window ((L-r)/4, L/5] is inadmissible, and "slightly above" fails.
  - s' = L/5 lies in this window iff L < 5r, and it has h' = 0.
  - At L=3, s'=3/5: 3/5 > (3-r)/4 because 25/2 > 9, and h' = 0. I checked this exactly, together with 199 exact samples from the window.
- **L >= 5r.** The step is valid for e in (0, min(r/4, (9r-L)/20, (4+r-L)/4)).
  - At L = 5r itself, s' = r+e gives h' = 5e > 0. I checked this exactly in Q(sqrt2).
  - Erratum: the step fails exactly for L < 5/sqrt2, not for L <= 5/sqrt2 as the objection says.

## 1.3 Lemma B (PROVED): the repaired interval is nonempty exactly when L < 4+r
Set l1 = (L-r)/4, l2 = L/5, u1 = L/4, u2 = (L+r)/5, u3 = 1. For every 0 < L < 4+r, the interval (max(l1,l2), min(u1,u2,u3)) is nonempty.

Each gap u_j - l_i is affine in L. Its values at the two ends are:

| Gap | At L=0 | At L=4+r |
|---|---|---|
| u1-l1 | r/4 | r/4 |
| u2-l1 | 9r/20 | (2r-1)/5 > 0 |
| u3-l1 | 1+r/4 | 0 |
| u1-l2 | 0 | (4+r)/20 |
| u2-l2 | r/5 | r/5 |
| u3-l2 | 1 | (1-r)/5 > 0 |

Every entry is >= 0, and no gap is 0 at both ends, so every gap is > 0 on the open range (0, 4+r).
- At L = 4+r we have l1 = 1 = u3. So an admissible s' < 1 exists iff 0 < L < 4+r.
- A second erratum in the objection: d' > 0 comes from s' < L/4, not from s' > (L-r)/4. The repair is unaffected.

## 1.4 Corollary (ii) from Theorem UG, re-derived for every admissible (L, s')
- **Probe count.** In one dimension, d'+ks' lies in (0,L) exactly for k = 0..3, because d'-s' = -h' < 0 and d'+4s' = L. Likewise ks' lies in (0,L) exactly for k = 1..4, because 4s' < L < 5s'. So each phase has 16 probes, and the total count is at most 16 per phase.
- **UG1.** The union of the four lattices is X x X with X = {0,d'} + s'Z, whose gaps alternate between d' and h'. Some lattice point lies within max(d',h')/sqrt2 < 1/2 of the square's centre. That point is in the inscribed open disc, hence in int Q, hence in (0,L)^2.
- **UG2.** If w < 1/s', the open axis-parallel square of side 1/w lies inside int Q. An open interval longer than s' meets every coset of s'Z, so every phase gets a probe.
- **Theorem UG.** Counting over the four phases gives 64 >= 4a + 17 - a, so a <= 15.
- **Corollary (ii).** For L < 4+r, take s' from Lemma B. Axis-parallel squares have w = 1 < 1/s', so at most 15 of them are axis-parallel.

The adversary's alternative repair is also valid: for L < 5r no 17-packing exists by area, since 25/2 < 17, and for L >= 5r the original step works (1.2).

Corollary (i) is untouched: s' = 99213/100000 lies in I(V).

## 1.5 Proposed replacement text for corollary (ii)
"The admissible set is (max((L-r)/4, L/5), min(L/4, (L+r)/5)). Its intersection with (-inf,1) is nonempty iff L < 4+r, since each of the six affine gaps is >= 0 at L=0 and at L=4+r. The choice 'slightly above (L-r)/4' is valid only for L >= 5r."

claim_ug.json's statement needs no change.

## 2. Reproduction
- Command: `cd teams/team-a/runs/20260924-06/resolve/xaudit-area-scope-f0 && PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 uf_check.py`
- Expected last line: `UF CHECK PASS`. The run takes about 3 s.
- Arithmetic: Fraction plus exact Q(sqrt2); signs are decided by squaring. No floats.
- Log: uf_check.log. sha256: uf_check.py cec9cc24..., uf_check.log 1291199b....

What each section checks:
- [1] Lemma A, transcription consistency on 104 values of L and 15647 values of s'.
- [2] The written step: counterexamples below 5r, validity at L = 5r.
- [3] Lemma B: the six endpoint signs, and l1 = u3 at L = 4+r.
- [4] Samples only: 969 rational L in (0, 4+r), the closest within 1e-24 of 4+r. In each, the midpoint s' < 1 is exactly admissible, with 16/16/16/16 probes and 64 distinct points.
- [5] Corollary (i) at V; also V < 4+r.

## 3. Negative controls
- **E1** (exact data, L = U < V < 4+r): 10 squares have cos = 1 and sin = 0 exactly, and 10 have w < 1/s'. Both counts are <= 15, so E1 is not excluded.
- **Sharpness.** An exact admissible packing at L = 4+r, verified in Q(sqrt2) by a separating-axis test: 16 axis-parallel squares with cuts 0, 1, 2+r, 3+r, plus one 45-degree square centred at (2+r/2, 2+r/2). So the strict inequality L < 4+1/sqrt2 is necessary.
- **Mutation tests.** The checker correctly rejects:
  - overlapping squares;
  - a cross gap narrower than r;
  - any s' <= 1 at L = 4+r;
  - a 1x2 rectangle posing as a unit square.

## 4. Coverage and remaining gap
- **Resolved:** UG1, UG2, Theorem UG and corollaries (i) and (ii) are PROVED, the last after the repair. The claim stays a candidate pending master review.
- **Coverage:** none at L <= V. F15 dominates.
- **Bounds unchanged:** 461300/99853 < s_17 <= U. G is unresolved, and E1 is never excluded.
