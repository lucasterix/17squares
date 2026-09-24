<!-- Materialized by the Team A spawner from the worker's structured final output. -->

# Objection resolution — xaudit-c14-orbit20 finding 0 (LOST)

- resolution: **repair**
- severity_if_defect: statement

## Derivation

# Resolver report: xaudit-c14-orbit20, finding 0 (TEAM-A-R04-C14O20-LOST, item L2)

The harness refused a REPORT.md write, so the report is REPORT.txt.

**Resolution: REPAIR.**
- The L2 wording is false as written. It fails at 4 of the 8 witnesses, including one H1H1 witness.
- Below are an exact counterexample and a repaired wording, proved by exact computation.
- Severity: statement (a numeric detail of a diagnostic claim). There is no proof gap, and no exclusion or dependent claim changes.
- Label of the repaired L2: COMPUTED_RIGOROUS (exact Fractions) over the 8 witness points.

**Scope.**
- The claim is diagnostic (family A-14, relaxation R14 ^ X14, orbit si 20, holes {(1,1),(2,2)}) and excludes nothing.
- Its setting is CONDITIONAL on C14-TOK.

## 1. The disputed step

Two wordings are in dispute:
- **"14 pairs per H1H1 witness":** claim_lost.json, ORBIT20.md row L2 and REPORT.txt line 41.
- **"fails on 14 pairs" at each of the 8 coupled witnesses:** RESULT.md/RESULT.json line 59.

The objects are the 8 coupled const-0 witnesses:
- H1H1 mm_mapD, mp, pm, pp;
- H2H2 mm, mp_mapH, pm, pp.

The copies in c14-orbit20/witness_in/, in 20260923-01/c14-shards/const-0/witness/ and at commit 0b065d6 are identical by sha256.
- They are relaxation points, not packings.
- Core centres are read as A-square centres; the core is centred (C14X §1.0).

## 2. Re-derivation of Lemma S1

Take two closed unit squares with disjoint interiors, tilts ≤ 1/64 and D = c' − c.
- By the separating-axis theorem for polygons, some edge normal n of one square (the owner) has |n·D| ≥ h(n) + h'(n) = 1/2 + (|n·u'| + |n·v'|)/2 ≥ 1.
- The owner has a representative angle |ψ| ≤ 1/64. Its normals give:
  - |n·D| ≤ |Dx| + |Dy|/64, or
  - |n·D| ≤ |Dy| + |Dx|/64.
- Hence g := max(|Dx| + |Dy|/64, |Dy| + |Dx|/64) − 1 ≥ 0.

S1 is therefore a valid necessary condition. "Fails" means g < 0, and a witness has 91 A-A pairs.

## 3. Exact recount

l2_count.py is my own code; it uses Fractions only and imports nothing from the producer or the auditor.

**Layout.** The layout is determined from the data: T0x, T0y, T1x, T1y, then the 14 sorted cells "kl" as (x, y).
- Every centre lies in its Fix box [ks + s/2, ks + d + s/2] × [ls + s/2, ls + d + s/2].
- The alternative x…x, y…y reading fails that test (asserted).

**Counts.** No pair has g = 0, so the strict and non-strict counts agree.

| Orbit | mm | mp | pm | pp |
|---|---|---|---|---|
| H1H1 | 14 | 14 | 13 | 14 |
| H2H2 | 13 | 14 | 11 | 13 |

The total is 106 pair-instances, and the range is 11–14.

**Pairs behind the differences.**
- H1H1 pm vs pp: pair 01-10 satisfies S1 at pm, with g = +792947247511745484908096457974701316947/91691039006623459028174250163273097216000 ≈ +0.00865.
- H2H2 pm vs mm/pp: pairs 02-12 and 20-21 satisfy S1 at pm (g ≈ +4.16e-4). Both are violated at mm and pp (g ≈ −3.9e-5).
- Exact near misses that satisfy S1: 10-20 at H2H2 mm (+2.95e-5) and at H2H2 pp (+1.38e-5).

**Consistency check under symmetry.** S1 is invariant under the 8 isometries of [0,V]².
- mapD is the exact image of H1H1 pp under (x,y) → (y,x).
- mapH is the exact image of H1H1 mp under (x,y) → (V−x, V−y).
- The counts agree in both cases.

My counts equal the auditor's. The producer's own wit_analyze.log shows the same counts; I read it for information only.

## 4. Certified counterexample

- **w20_H1H1_pm_coupled.json:** exactly 13 violating pairs. This refutes "14 per H1H1 witness".
- **w20_H2H2_pm_coupled.json:** exactly 11. This refutes "14 at each of the 8".
- **H1H1 pm, H2H2 mm and H2H2 pp:** 13 each.

## 5. Repair

Replace the L2 clause in claim_lost.json, RESULT.md/RESULT.json, ORBIT20.md row L2 and REPORT.txt line 41 with:

> "L2 sharp A-A separation (Lemma S1) fails at every coupled witness, on 11-14 of the 91 A-A pairs: 14 at H1H1 mm, mp, pp and H2H2 mp; 13 at H1H1 pm and H2H2 mm, pp; 11 at H2H2 pm. The pair 12-21 fails at all 8 by 0.0127-0.0133, and so do chain pairs, e.g. 00-01 at all 8 by 0.0106-0.0114."

**Why the repair holds.**
- Each count is a finite exact computation from the exact rational witness coordinates.
- l2_ranges.py asserts the ranges exactly:
  - 12-21: every amount lies strictly in (127/10000, 133/10000);
  - 00-01: every amount lies strictly in (106/10000, 114/10000).
- "Fails" is justified by Lemma S1 (§2).
- This matches the auditor's proposed repair; I derived it independently.

## 6. Impact

- No dependent file uses the number 14 (grep over runs 03 and 04).
- KILL (iii) needs only that aa:12:21 is violated at every coupled witness. This is re-confirmed at all 8.
- L1 and L3–L5 are not in dispute and were not re-derived.

## 7. Negative control on E1

- Input: E1 (archive/legacy_workspace/candidate_data.json, decimals read as exact rationals).
- The 10 squares with min(|sin|, |cos|) ≤ 1/65 satisfy S1 on all 45 pairs; the minimum is g = 0, at 4 touching pairs.
- Result: "E1 S1 CONTROL PASS". Nothing here excludes any packing.

## 8. Replay

Run from teams/team-a/runs/20260923-04/resolve/xaudit-c14-orbit20-f0/:

- `/opt/homebrew/bin/python3 l2_count.py ../../../20260923-03/c14-orbit20/witness_in` → prints the counts above and ends with "L2 RECOUNT DONE".
- `/opt/homebrew/bin/python3 l2_ranges.py ../../../20260923-03/c14-orbit20/witness_in` → "L2 RANGES OK".
- `/opt/homebrew/bin/python3 e1_s1_control.py /Users/lucas/Documents/ChatGPT/maths/17squares-team-a` → "E1 S1 CONTROL PASS".

File hashes are in SHA256SUMS.txt.

**Disclosure.**
- I read the producer's log, and const-0's witness_check.py and c14x_verify.py (for the variable layout), for information only.
- I re-derived the layout from the data.
- I imported and ran no producer or auditor code.

## 9. Remaining gap

- None for this item once the wording is replaced.
- LOST remains diagnostic.
- C14 exclusions remain CONDITIONAL on C14-TOK.
- The si-20 tiling is partial.
- G is unresolved.
