<!-- Materialized by the Team A spawner from the worker's structured final output (wf_3f011623-a15). -->

# Objection resolution — resolve/h16w-f1-review-f0

- resolution: **repair**
- severity_if_defect: statement

## Derivation

# Resolution h16w-f1-review-f0: item 4, "No remaining flat tau_3 > 2.9416"

The auditor's finding is correct. It is resolved by a repair. Severity is "statement": a summary file states a decimal bound stronger than the proof gives. No proof, certificate or .tex theorem is affected.

## Object
- Team B release TEAM-B-R02-H16W at c49fc63. It contains fa952bce (checked with merge-base --is-ancestor).
- Scope: teams/team-b/runs/20260923-01/h16w/, teams/team-b/HANDOFF.md and teams/team-b/registry.json.
- The current origin/codex/team-b head (8a2edb9e) has no diff against c49fc63 on these paths.

## Dependency
- M3 is what the release proves: at least three widths > 21/20 at L <= V. Width is strictly increasing in the unsigned tilt on [0, 45 deg], so this is equivalent to tau_3 > t(21/20).
- M3 is a candidate. Team A audited it SOUND (xaudit 8603ff1) and found the release transfer SOUND. It is not master-accepted.
- This resolution does not certify M3. It only fixes how M3 is written as a decimal.
- It does not depend on WP147, RC1 or the admission prototype.

## Facts, from my own git show/grep at the commits
**The only asserted flat "> 2.9416" in scope** is h16w/REPORT.md:11: "at least 3 squares of width > 21/20, i.e. tau_3 > 2.9416 deg". Team B's checkpoint.json:50 already lists it as a to-do.

**Outside the scope, and immutable:**
- rev8-notes.md:15, a historical prompt.
- The subject line of commit cfe8ee4.

**Same kind of problem:**
- HANDOFF.md:23 and registry.json:155 write "t(21/20) = 2.941575 deg".
- claim.json:50 writes "= 2.941575... deg".

**Places that understate what M3 excludes:**
- REPORT.md:111 lists "complement with tau_3 > 2.94 deg" as open.
- claim.json:45 remaining_gap says "tau3 > 2.94 ... untouched".

**Acceptable as written:** approximations (≈), quoted or negated forms, and conditional forms. A wider grep for any lower bound on tau_3 found no other one in scope.

## Exact value of t(21/20) (PROVED, COMPUTED_RIGOROUS)
**Closed form.**
- Put m = tan(t/2). Then 20(1+m^2)(w - 21/20) = -(41m^2 - 40m + 1).
- So w = 21/20 exactly when m = (20 ± sqrt359)/41.
- The smaller root m* satisfies 0 < m* < sqrt2 - 1 = tan(pi/8). Hence t(21/20) = 2 atan m*, which lies in (0, pi/4).

**Route B (closed form).**
- sqrt359 enclosed with isqrt.
- atan enclosed by its alternating series.
- pi enclosed by Machin's formula, with the bounds used in the safe direction.
- Result: t(21/20) is in [2.941574936492, 2.941574936493] deg.

**Route A (independent of the closed form).** For each decimal d, enclose w(d deg) using Machin bounds for pi and alternating Taylor bounds for sin and cos, and use that w is increasing.

**Both routes agree:**
- t(21/20) > 2.94, 2.9415, 2.94157, 2.941574 and 2.94157493 deg.
- t(21/20) < 2.94157494, 2.941575, 2.94158 and 2.9416 deg.

**Consequences:**
- (i) "tau_3 > 2.9416" and "tau_3 > 2.941575" are each strictly stronger than M3. The tilt band (t(21/20), 2.9416] is not excluded by any cited result.
  - This is an overstatement, not a refutation. No packing in that band is known, so there is no counterexample packing.
- (ii) "t = 2.941575" is false as an equation; it is only correct as rounding to 6 decimals.
  - Read as a truncation, "2.941575..." has a wrong digit: the true digits are 2.9415749...
  - The inequality "< 2.9416" in claim.json:50 still holds.
- (iii) M3 implies tau_3 > 2.9415 and tau_3 > 2.94157.
- (iv) M3 implies tau_3 > 2.94. So listing {tau_3 > 2.94} as open names more than is really open. This errs in the safe direction but is inaccurate.

## Repair (each replacement proved sufficient)
1. **REPORT.md:11.**
   - Replace "i.e. tau_3 > 2.9416 deg".
   - With "i.e. tau_3 > t(21/20) = 2 arctan((20 - sqrt359)/41) in (2.94157, 2.94158) deg; safe decimal tau_3 > 2.9415 deg".
   - The first form is equivalent to M3; the second follows from (iii).
2. **HANDOFF.md:23 and registry.json:155.**
   - Replace "= 2.941575" with "~ 2.941575" or "in (2.94157, 2.94158)", both backed by the enclosure.
   - The adjacent "safe 2.9415" is already correct.
3. **claim.json:50.** Replace "= 2.941575..." with "= 2.9415749..." or "in (2.94157, 2.94158)". Both are true because 2.941574 < t < 2.941575.
4. **REPORT.md:111.**
   - Replace the open set with {L <= V: tau_1 > 9 deg, tau_2 > t(5479/5000), tau_3 > t(21/20)}, inside or outside C14, as in H16W_limits.tex lines 77-79.
   - This is exactly what CM9 (tau_1 > 9), H16-R3 (tau_2 > t(5479/5000)) and M3 together leave open within L <= V.
   - F15 adds nothing, because t(21/20) > 1/64 rad.
   - Scope: tilt conditions only. It does not say that bounds on L such as EXT461 are absent.
5. **claim.json:45 remaining_gap.** Mark it superseded by remaining_gap_as_repaired, which states the same set.

The cfe8ee4 subject line and rev8-notes.md cannot be edited; record them as superseded.

**Why this is enough:**
- After replacements 1-5, no text in scope claims a tau_3 bound above t(21/20). Every remaining decimal is an approximation, a quoted or negated form, or a bound implied by M3.
- The certificate and proof files are unchanged; byte identity with cfe8ee4 was established by the reviewer's Task 1, which I did not repeat.
- So the SOUND verdict transfers fully once these summary lines are fixed. Until then, only the summary layer at REPORT.md:11 overstates M3.

## Negative control
- E1 (L = U < V), read from the 60-digit decimals as exact rationals, has 7 squares with width > 21/20, each by more than 0.349.
- So E1 satisfies M3 and every repaired wording. The repairs only weaken or restate claims, so they cannot exclude E1.

## Replay (from the worktree root)
- /opt/homebrew/bin/python3 teams/team-a/runs/20260924-05/resolve/h16w-f1-review-f0/t_bounds.py. Expected last line: T21_20 PASS. sha256 ae6077aa...809c.
- /opt/homebrew/bin/python3 teams/team-a/runs/20260924-05/resolve/h16w-f1-review-f0/e1_control.py. Expected last line: E1 CONTROL PASS. sha256 29678b68...b8d.
- Arithmetic is Fraction and isqrt only. No producer or reviewer code was used.

## Remaining gap
- Team B, which owns these paths, must apply the edits.
- M3 is still a candidate awaiting master review.
- The harness refused the full .md write, so the full report is in REPORT.txt; REPORT.md points to it.
