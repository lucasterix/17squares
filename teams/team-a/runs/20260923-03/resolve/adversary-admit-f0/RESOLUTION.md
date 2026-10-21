<!-- Materialized by the Team A spawner from the worker's structured final output (workflow run wf_707fb998-cb5). -->

# Objection resolution — resolve/adversary-admit-f0

- resolution: **repair**
- severity_if_defect: statement

## Derivation

# resolve/adversary-admit-f0: resolution of adversary-admit item 2 (guards and exit codes)

(The harness refused a REPORT.md write, so per the run rules this file is REPORT.txt.)

- Claim ID / family: TEAM-A-R02-ADMIT (candidate), the exact admission checker `admit_indep.py` (construction-track tooling). Objection resolved here: adversary-admit item 2, verdict REPAIRABLE, findings R-A, R-B, R-C, R-D.
- Object: commit 8cff644, teams/team-a/runs/20260923-03/admission-audit/admit_indep.py, sha256 004215ae53fb1ee41023ba2277fece9e8053306c8a23d7dc8243692ed49f3848. Copied verbatim with `git show` to object_8cff644/admit_indep.py; make_repaired.py re-checks the hash.
- Status: COMPLETE.
  - RESOLUTION = REPAIR: an explicit repair is supplied and proved sufficient.
  - Severity: statement. The claim's wording and the docstring's exit-code contract are false as written.
  - The load-bearing statement, "exit 0 implies an admissible packing, and with --require-improvement also L < U", is not affected. Its proof is re-derived below.
- Domain:
  - rational inputs in the master CANDIDATE_FORMAT, as the object's docstring specifies them;
  - squares a + R[-1/2,1/2]^2 with c^2+s^2 = 1 exactly;
  - the container [0,L]^2 is closed; interiors must be disjoint, and boundary contact is allowed;
  - nothing here concerns G, lower bounds or algebraic candidates.
- Dependencies:
  - None mathematical.
  - Reading U as E1's side uses E1 (inherited-exact).
  - The step "no separating axis => an overlap witness is found" (item-1 territory) uses the standard correctness of Sutherland-Hodgman clipping of convex polygons in exact arithmetic. It is needed only to rule out INTERNAL_INCONSISTENCY on valid input, never for exit-0 soundness.
  - No use is made of RP3/RP4, MP6/MP7, CM9, WP147, RC1, the admission prototype, TEAM-A-R01-STRUCT, RP4O1 or the fifteen-core closure.
- Code-use disclosure:
  - The object and two repaired copies were run as subprocesses. They are the program under test, so running them only observes their behaviour. None of their verdicts is used as mathematical evidence.
  - Ground truth comes from the resolver-written indep_cert.py, which imports nothing from the object. It uses different sufficient certificates: vertex containment, axis boxes and inscribed discs.
  - Read-only inputs: the adversary's B1100.json, M17 and mutation corpus, and the author's controls.

## The disputed step, as written

- Docstring:
  - values have "at most 4000 digits per part";
  - "malformed/deeply nested JSON are rejected";
  - exit 1: "every violation is listed with an exact ... witness";
  - exit 2: "invalid or unsupported input, or an internal inconsistency".
- claim.json: "Exit 1 carries, for each violation, an exact witness ... Exit 2 is never a verdict."
- Output field strictly_below_reference (line 471).

## R-A: a valid input gets exit 2. Confirmed and repaired

**Counterexample (exact, certified).**
- Family F_m:
  - square k (0..16) has centre (3/5 + 6/5 (k mod 5), 3/5 + 6/5 floor(k/5));
  - t_k = (k+1)/10^m, c = (1-t^2)/(1+t^2), s = 2t/(1+t^2), and L = 6;
  - so c^2+s^2 = 1 exactly, and every part has 2m+1 digits.
  - gen/F1100_feas.json is byte-identical to the adversary's B1100.json.
- Feasibility proof:
  - The support function of Q_k in the directions e1 and e2 is w_k = (|c|+|s|)/2.
  - Since 0 < t <= 17/10^m, |c|+|s| = (1+2t-t^2)/(1+t^2) < 1+2t < 6/5, so w_k < 3/5.
  - Hence Q_k lies in the box a_k + [-w_k, w_k]^2, which lies inside its own grid cell [6i/5, 6(i+1)/5] x [6j/5, 6(j+1)/5] of [0,6]^2.
  - Distinct cells have disjoint interiors, so the packing is admissible.
  - indep_cert checks this exactly: 0 vertices outside the walls, and all 136 pairs box-separated.
- Validity: every part has at most 2201 digits, below the documented 4000.
- Observed: the object reports INTERNAL_ERROR, "ValueError: Exceeds the limit (4300 digits) for integer string conversion", and exits 2.
- Mechanism (digit_mechanism.py, my own formula):
  - For m = 1100, all 544 pair gaps |d.n| - h_i(n) - h_j(n) have 4396-4402 digits.
  - str(tight[0]) at line 324 is built unconditionally, so it exceeds 4300 digits whichever pair is tightest.
  - The wall margins have only 2202 digits.
  - For comparison, the gaps have 4296-4302 digits at m = 1075 and 4237-4242 digits at m = 1060.
- The same failure hits valid INFEASIBLE inputs, giving 2 instead of 1:
  - F1100_wall: 3 certified wall violations;
  - F1100_overlap: centres at distance 9/10, certified by the inscribed discs of radius 1/2;
  - F1100_belowU: L = 467/100 < 9351/2000 < U, with 8 certified wall violations.
- F1999_feas (3999-digit parts) also gets exit 2.
- --witnesses and --require-improvement on F1100 also give exit 2.

**Inventory (static_str_sites.py, 54 conversion sites).**
- Parse phase:
  - int(num) and int(den) run only after the 4000-digit length guard;
  - line 97 applies str() to ints that json.loads already produced under the same limit;
  - line 161 formats a value only while raising InputError;
  - so under any limit of at least 4000, a valid input parses.
- After parsing:
  - str(L) at line 456 applies to at most 4000-digit parts;
  - the int() calls at lines 342 and 363 are applied to a Fraction or an int, not to a string;
  - the other formatting sites are constants or exception messages.
- The only sites that can exceed the limit are lines 227, 228, 316, 320, 321, 323 and 324. All are inside the try at lines 457-466, which maps the error to INTERNAL_ERROR with exit 2.
- No decision reads a string. The exit code depends only on whether geo["violations"] is empty and on cmp, and cmp comes from Fraction comparisons.

**Repair RA1 (the adversary's one-line fix).**
- The fix inserts sys.set_int_max_str_digits(0) right after parsing.
- My rebuilt copy is byte-identical to the adversary's admit_indep_repairA.py (sha256 579f9cdf...).
- Proof of sufficiency (fresh CLI process, default limit 4300):
  - Parsing is unchanged.
  - After parsing the limit is 0, which disables the check, so no conversion can raise ValueError.
  - ZeroDivisionError is impossible. The divisors are 2; len(C) >= 3; fp-fq with fp and fq of strictly opposite sign; and nonzero leading coefficients.
  - InternalInconsistency is impossible, by (i)-(iv) below.
  - So a valid input gets exit 0 or 1, unless memory runs out.
- Decisions are unchanged, because the limit gates only int<->decimal-string conversion.
- The four consistency facts behind "InternalInconsistency is impossible":
  - (i) Wall margins. The vertex x-coordinates are x + (ec - ds)/2, whose minimum is exactly x - (|c|+|s|)/2.
  - (ii) Pair gaps. The vertex projections span a.n +- h(n), so max(min pj - max pi, min pi - max pj) = |d.n| - h_i - h_j.
  - (iii) No witness for a separated pair. If some gap is >= 0, the open projections are disjoint, so no point is strictly inside both squares. strictly_inside is exact membership in the open square, because u and v are exactly orthonormal.
  - (iv) A witness for an overlapping pair. If all four gaps are < 0, the separating-axis theorem says the interiors meet. Clipping then gives K = Q_i ∩ Q_j with positive area. The vertex average lies in int K: if it were on the boundary, a supporting functional would put every vertex on one line.
- Caveats of RA1, new here:
  - (a) In-process reuse. The limit stays 0, so a second run() accepts a JSON integer of more than 4300 digits under an ignored key (exit 0), where a fresh process gives exit 2 (section C).
  - (b) Environment. Under PYTHONINTMAXSTRDIGITS=640, valid inputs with 641-4000-digit parts exit 2 at parse. F400_feas (801-digit parts) shows this for both the object and RA1 (section B).

**Repair R2 (repaired/admit_indep_R2.py, sha256 6549fc62fe51cdc2ac2f1db82a45b90248b61260867ac4032f398611796687ae).**
- How it works:
  - run() saves the caller's limit;
  - it parses under sys.int_info.default_max_str_digits (4300, which is at least MAX_DIGITS);
  - _run sets the limit to 0 after parsing;
  - finally restores the caller's limit;
  - a catch-all returns 2 INTERNAL_ERROR, so run() never raises.
- Proof of sufficiency:
  - The set of accepted inputs is the object's default set, a function of the input bytes alone.
  - After parsing, the RA1 proof applies.
  - After the restore, main's json.dumps sees only strings and small ints.
- The repaired docstring says exit 2 means invalid input, an internal inconsistency, or an environmental failure, and never a pass; a valid input never gets exit 2 from the digit limit. This is true by the proof.
- Scope: single-threaded use.

**Exit-0 soundness, re-derived (object, RA1 and R2 alike).**
- Exit 0 requires every support margin to be >= 0, so each square lies in [0,L]^2.
- Exit 0 also requires every pair to have an edge normal with gap >= 0, so the interiors are disjoint.
- With --require-improvement it also requires cmp == "less", from the exact Sturm comparator, which the repairs do not touch.

## R-B: the "deeply nested" wording is false as written. Repaired by rewording

- Counterexample: gen/N_deep_50000.json is the certified-feasible grid plus a top-level note nested 50000 deep. It gets exit 0, which is geometrically correct.
- Proof that ignored values cannot alter a verdict:
  - load_candidate returns only L, the tuples built from x, y, cos and sin, and key names;
  - compare and check_geometry read only L and the tuples;
  - so ignored values can only cause a rejection inside json.loads.
- Repair: new docstring text in R2.
  - Rejected anywhere: floats, exponents, NaN, duplicate keys, bad UTF-8, malformed JSON, nesting beyond the parser, and JSON integers longer than 4300 digits.
  - Rejected wherever a number is required: bool, null, lists, objects, decimals, and parts longer than 4000 digits.
  - Ignored values are not inspected further.
  - "Every numeric value" becomes "each required value".
- Verified in section D: 9 cases x 2 programs, all as predicted:
  - nesting depth 50000 gives 0, and depth 10^6 gives 2;
  - a nested required x gives 2, and nested square metadata gives 0;
  - a 4300-digit note integer gives 0, and a 4301-digit one gives 2;
  - a 4001-digit L gives 2;
  - a float note gives 2, and a duplicate key in the note gives 2.

## R-C: "each violation is listed" is false as written. Repaired

- Counterexample: the author's V13 (all centres equal). The exact count is 0 wall violations plus 136 disc-overlap pairs, 136 in all. The object lists 40 (the [:40] slice at line 478).
- Repair: R2 removes the slice.
- Proof that the list is complete and every entry is witnessed:
  - The loops visit all 17x4 sides and all 136 pairs, with no early exit.
  - A square not contained has a negative margin.
  - An overlapping pair has best gap < 0, by (iii).
  - Each witness is verified at line 225 or 287; otherwise the program exits 2, not 1.
- Verified: R2 lists 136 of 136 on V13, and all witnesses re-check exactly. On the F wall, overlap and belowU inputs it lists 3, 1 and 8, equal to the exact counts.

## R-D: valid as written. Optional field added

- strictly_below_reference means L < U, which is true on M17 and on F3_belowU (467/100 < 9351/2000 < U).
- No written statement calls it an improvement flag.
- R2 adds improvement = feasible AND L < U. Verified:
  - improvement is false on M17 and F3_belowU (both certified infeasible by a vertex beyond a wall);
  - with a toy reference root at 13/2: feasible L = 6 gives exit 0 with improvement true, and the wall case gives exit 1 with improvement false;
  - on the whole corpus, improvement == (feasible and less).

## Equivalence

- Section G: 165 corpus files x 2 modes = 330 cases, each run through the object, RA1 and R2.
- 0 differences in:
  - exit codes;
  - all fields except checker, checker_sha256 and improvement;
  - violation lists: object = RA1 = the first 40 entries of R2, and R2's length equals the count.
- The object's exit histogram: {0: 45, 1: 97, 2: 188}.

## Reproduction

- `sh replay.sh`, about 7 minutes on 2 cores, with Python 3.14.6 and the standard library only.
- Expected output:
  - make_repaired prints 004215ae / 579f9cdf / 6549fc62;
  - digit_mechanism prints 4396-4402 / 4296-4302 / 4237-4242;
  - run_resolution.py B C D E F A G H ends with TOTAL FAIL: 0.
- Logs: run_BCDEF.log, run_AG.log (the G section stopped on a KeyError in my driver, later fixed) and run_GH.log; results are in results_[A-H].json.
- gen/ is regenerated by the driver.
- Arithmetic is exact throughout, with no floats.

## Coverage gained and remaining gap

- Item 2 is resolved by REPAIR:
  - R-A: code repair, proved. RA1 suffices for a fresh CLI process at the default limit; R2 suffices in general.
  - R-B: rewording.
  - R-C: code repair, proved.
  - R-D: valid as written, with an optional field added.
- No false exit 0 exists in the object.
- Remaining:
  - the author or master must adopt R2 or equivalent edits and update claim.json's exit-1 and exit-2 wording;
  - master acceptance of TEAM-A-R02-ADMIT is still pending.
- No coverage of G. The bounds 4.5625 <= s_17 <= U are unchanged, and no packing below U is claimed.
