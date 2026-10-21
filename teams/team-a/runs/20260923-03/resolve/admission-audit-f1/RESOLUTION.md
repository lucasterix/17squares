<!-- Materialized by the Team A spawner from the worker's structured final output (workflow run wf_eec18441-e2f). -->

# Objection resolution — resolve/admission-audit-f1

- resolution: **repair**
- severity_if_defect: statement

## Derivation

# resolve/admission-audit-f1: resolution of objection A8 (return codes) raised by admission-audit

(The harness refused a REPORT.md write, so per the run rules this file is REPORT.txt.)

- **Item:** A8, the return codes of the admission prototype. The auditor rated it REPAIRABLE.
- **Object (immutable):** master 00050cf, research/master/open-search-20260923/verify_rational_packing.py (sha256 f81c4eabb5a64bf99849250db3e05117586bf17b873157c4ab4af9edc6c4904a), main() lines 160-179.
- **Documented codes (CANDIDATE_FORMAT.md):**
  - Exit 0: the requested checks passed.
  - Exit 1: a geometric violation, or a feasible packing that fails the requested strict improvement.
  - Exit 2: invalid or unsupported input, or a bad comparison configuration.
- **Resolver:** I did not write the prototype, the audit or its controls.

**RESOLUTION: repair.**
- The objection is correct. I32 exits with code 1. This is an exact counterexample, established from the source text and confirmed by running the program.
- Repair R1 is written out below and proved sufficient (C1).
- R1 changes no 0/1 verdict on any input where the original returns normally. On the 75-file control corpus it changes only I32 (1 -> 2).

**Severity: statement.** The documented exit-code contract is false as written. No false exit 0 occurs, and no geometric verdict or mathematical claim is affected.

**Labels:** C0(i) and C1 are PROVED relative to the Python semantics F1-F5 below. C0(ii) and the depth thresholds are COMPUTED.

**Dependencies:** none of RP3/RP4, MP6/MP7, CM9, WP147, RC1, TEAM-A-R01-STRUCT, RP4O1 or the fifteen-core closure. The prototype is the object of the audit, not a dependency. Items A1-A6 (the meaning of exit 0) are not re-audited here; R1 leaves them unchanged (C1(d)).

## Python semantics used (F1-F5)

- **F1:** An exception that no handler catches ends the interpreter with status 1. The exception is SystemExit, which exits with its own code.
- **F2:** `except (C1..Ck)` catches an exception e iff type(e) is a subclass of some Ci. `except Exception` catches every subclass of Exception.
- **F3:** Checked with issubclass (probe P1):
  - RecursionError < RuntimeError < Exception, and MemoryError < Exception.
  - Neither of them is a subclass of ValueError, KeyError, TypeError, OSError or ZeroDivisionError.
  - JSONDecodeError and UnicodeDecodeError are subclasses of ValueError.
- **F4:** sys.exit(n) exits with status n.
- **F5:** argparse's parse_args either returns, or exits with 2 through error(). It exits with 0 only through the help action. With allow_abbrev, a unique prefix of a long option selects that option.

## C0: the counterexample (confirmed)

Let B32 be the I32 bytes: 200000 bytes, all '[', sha256 7725b1ee...43c8e3d. Both claims hold with and without --require-improvement.

**(i) The original never exits 0 on B32, on any Python.**
- main returns 0 only at line 174. That line is reached only if json.loads at line 168 returns.
- B32 is not a JSON text: an array must close with a matching ']', and B32 has none. So json.loads raises.
- The exception is either in the tuple at line 170, giving return 2, or it escapes, giving status 1 by F1.

**(ii) On CPython 3.14.6 here, the original exits 1.**
- Probe P2 (standard library only, fresh process): json.loads(B32) raises RecursionError.
- By F3 no class in line 170's tuple matches it. Neither main nor line 179 has another handler, so F1 gives status 1.
- Confirmed by running a verbatim copy: exit 1, with "RecursionError: Stack overflow ... decoding a JSON array".
- The contract requires 2 for invalid input.

**Sharper instances, from my own exact inputs:**
- **D1:** '['*200000 + ']'*200000. This is grammatical JSON but not an object. The original exits 1.
- **D2:** an admissible packing wrapped in deep nesting.
  - The packing is the 17-square axis-aligned grid at L=5. make_inputs.py proves it feasible with Fraction: 1/2 <= x, y <= L-1/2, and |dx| >= 1 or |dy| >= 1 for all 136 pairs.
  - A top-level "note" is nested 200000 levels deep.
  - At depth 1000 (D3) the original exits 0. At depth 200000 it exits 1 without the flag, reporting an admissible packing with the "violation" code.
- **Corrupted reference:** reference_U.json is replaced by '['*200000. The D4 grid passes the geometry, then reference() raises RecursionError, and the original exits 1. The contract says 2.

**Scope of the defect.** The try block can raise OSError, ValueError (including the 4300-digit limit on str/int conversion), KeyError, TypeError, RecursionError and MemoryError. Of these, only RecursionError (JSON nesting in the candidate or the reference) and MemoryError escape the tuple. Line 173's print is also outside the try.

**Depth thresholds (COMPUTED, depend on platform and stack):**
- With the C scanner, the first RecursionError comes at 116211 levels unclosed and at 116215 levels balanced.
- With the pure-Python scanner, it comes at about 500 levels.
- This is consistent with the auditor's observation that nesting up to 100000 levels gives a ValueError.

## Repair R1 and proof of sufficiency

R1.patch replaces only main(); every byte before `def main():` is unchanged.
- Inside the try, after the original lines 167-169, it adds:
  - text = json.dumps(out)
  - code = the original expression from lines 174-175
- The except tuple becomes `except Exception`. The handler prints INPUT_REJECTED with error_type, inside an inner `try/except Exception: pass`, and then returns 2.
- After the try, print(text) runs inside a guard that returns 2 on failure, and then main returns code.

**C1.** Scope:
- It holds for every argv accepted by parse_args, every candidate file and every reference file.
- It assumes normal interpreter termination: no signal, no OS kill, no fatal error, and the handler's constant-size operations complete.

The claims:
- **(a)** If the original's lines 167-169 and 173 complete, R1 exits with the same status.
- **(b)** If a tuple exception is raised in lines 167-169, both programs exit 2.
- **(c)** If any other Exception is raised there or at line 173 (in particular RecursionError at any depth, from the candidate or the reference, or MemoryError), the original exits 1 and R1 exits 2.
- **(d)** R1 creates no new path to 0 or 1. It exits 0 iff verify returned PASS, and also 'less' under the flag, which is exactly the original condition.
- **(e)** Consequently, under R1:
  - 1 means FAIL, or PASS with the flag set and a comparison other than 'less';
  - 2 means that an Exception was raised.
  This is the documented contract.

**Proof.**
- **(a)**
  - The try body starts with lines 167-169 verbatim, so it computes the same `out`.
  - json.dumps is the same call the original makes at line 173. `out` holds only str, int, bool, list and dict, so the call can raise at most MemoryError, which the original does not catch either.
  - `code` is the same expression. The 'strict_improvement_over_reference' key is read only when the result is PASS (short-circuit), and PASS results contain it (line 155).
- **(b), (c)** Every exception class involved is a subclass of Exception (F3), so the handler is entered (F2). The inner guard ensures that `return 2` runs, and F4 then gives status 2. Exceptions outside Exception cannot come from the try:
  - KeyboardInterrupt comes only from signals.
  - SystemExit comes only from sys.exit, which none of json, fractions, re, hashlib, pathlib or the producer's functions calls.
  - GeneratorExit stays inside the generator's own frame.
- **(d)** After parse_args, main's only returns are `return 2` (twice) and `return code`. `code` is set only after verify returns and the output is serialized.

QED.

**Boundary:** signals, OS kills, C crashes and CPython's status 120 (failed stdout flush) are not returns from main and are never 0 or 1.

**Checks (COMPUTED):**
- On I32, D1 and D2 (both flag settings) and on the corrupted reference: the original exits 1, R1 exits 2.
- D3 and D4 still exit 0.
- Across the 75 controls x 2 modes, the original, R1 and R12 differ only at I32.
- E1 is not excluded. P01 (the V-control), P02 (Team B's exact E1 at V, commit 49d4f23) and P09 (Team A's rational E1 at L=46755301/10^7) exit 0, and exit 1 under --require-improvement.

**On the auditor's wording:** "catch RecursionError and any parse exception" is enough only if the catch also covers:
- the reference load inside verify,
- MemoryError,
- the output at line 173.

`except Exception` over the whole try body, plus the output guard, covers all three.

## S1 (supplementary, same item, not part of the objection): argv exit 0 without verification

- **The problem:** in the original and in R1, the arguments '-h', '--help' and the prefixes '--h', '--he', '--hel' make argparse print usage and exit 0 without reading any file (checked for '-h' and '--he'). A candidate file whose path is literally one of these strings would therefore get exit 0.
- **Repair R2 (R2.patch):** ArgumentParser(add_help=False, allow_abbrev=False). Then '-h' and '--he' exit 2 (checked).
- **Alternative:** put `--` before the path.
- **Result:** under R1+R2, exit 0 implies a verified PASS for every argv.
- **For information:** the Team A candidate checker admit_indep.py also exits 0 on '-h' and '--he'.

## O2 (completeness, not a contract defect)

- S2_bigden_L6.json is an admissible packing at L=6 with exact feasibility. Squares 0 and 1 are shifted by 1/3^4600 and 1/7^2600, and every input part has at most 2199 digits.
- The gap of pair (0,1) has a denominator of at least 10^4300, so str() of that gap raises the 4300-digit ValueError.
- The original, R1 and R12 all exit 2 on it; admit_indep.py exits 2 with INTERNAL_ERROR.
- This is never a false 0 or 1, but it rejects an admissible packing in the documented format. Suggested fix: decide first, then serialize the output with a raised digit limit, or document a size bound.

## Reproduction

Run `sh teams/team-a/runs/20260923-03/resolve/admission-audit-f1/replay.sh` (about 1 minute). It ends with:
- PROBE OK
- prefix unchanged: True
- INPUTS OK
- EXITCODES OK
- SHA256SUMS OK
- REPLAY OK

Hashes:
- R1.patch: 8bbc8cf4...527a89
- R2.patch: f8d118f2...e058e2
- patched_r1: c8146631...908f61
- patched_r12: b2b60856...c61df72
- The full list is in SHA256SUMS.txt.

**Disclosure:**
- I ran the producer's program only on verbatim copies, to confirm C0 and to test the repair. Nothing was imported from it, and its output is not geometric evidence.
- admit_indep.py was run for information only.
- The auditor's controls were read and not modified.

## Remaining gap

- R1 (plus R2) is a proposal. Master must apply it and update CANDIDATE_FORMAT.md to read "Exit 2: ... or any exception before a verdict".
- Tests to add: I32, D2, the corrupted reference, and '-h' (under R2).
- Not addressed here: A7, A9 and A10 (separate objections), and A1-A6 (not re-audited).
- The bounds are unchanged (4.5625 <= s_17 <= U), G is unresolved, and E1 is not excluded.
