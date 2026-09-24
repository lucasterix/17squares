# Exact rational candidate format, release v1 (team-a-admission-v1)

This file supplements the frozen master `CANDIDATE_FORMAT.md` (00050cf, sha256
d734ea97...); that file stays unchanged. The geometry section of the frozen file
(vertices, closed half-planes, separating axes of both squares, both orders,
touching allowed) is unchanged in v1. What changes is what the file must look
like, what the exit codes mean, and how U is fixed.

## Accepted files (anything else: exit 2, no verdict)

1. Bytes are UTF-8 without a byte order mark.
2. Strict JSON: no member name may repeat inside one object, at any depth, compared
   after unescaping (`"x"` and `"x"` collide). No JSON number with a fraction
   or exponent, and no NaN or Infinity, anywhere in the file (also not in notes).
   JSON integers anywhere have at most 4300 digits (the parser's default limit), and
   nesting deeper than the parser can read is rejected.
3. The top level is an object with members `L` and `squares`. Other top-level
   members (for example `note`) are allowed, never used, and listed in the output
   field `undocumented_top_level_members`.
4. `squares` is an array of exactly 17 objects. Each has exactly the members `x`,
   `y`, `cos`, `sin`, and no other member (no `theta`, no `note`, no `id`).
5. Each of `L`, `x`, `y`, `cos`, `sin` is either a JSON integer (not `true` or
   `false`) with at most 4000 digits, or a string that fully matches the ASCII
   grammar `-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?` with at most 4000 digits in the
   numerator and in the denominator. Non-reduced fractions and `-0` are allowed;
   leading zeros, `+`, spaces, decimals, exponents, `_` and non-ASCII digits are not.
6. `L > 0`, and `cos^2 + sin^2 = 1` exactly for every square.

A file that passes 1-6 denotes one tuple (L, (x_i, y_i, cos_i, sin_i)) for every
reader that maps objects to name/value maps and reads numerals in base 10
(Theorem R of resolve/admission-audit-f0).

## Exit codes

- 0: every vertex lies in [0,L]^2 and every pair of squares is weakly separated on
  an edge normal of one of them (interiors disjoint, contact allowed); with
  `--require-improvement` also L < U exactly.
- 1: a geometric violation (the first one found is reported with its exact data),
  or, with `--require-improvement`, a feasible packing with L >= U.
- 2: no verdict: an input outside 1-6, an unreadable path, a wrong reference
  configuration (see below), an argument error, or any other exception.
  There is no `-h/--help` action and no option abbreviation, so no argument
  string gives exit 0 without a verification. A path that starts with `-` is
  passed after `--`.

## The reference U

U is the unique real root in the open interval (9351/2000, 11689/2500) of the
degree-18 integer polynomial PL_c of `archive/legacy_workspace/root_exact3.py`
(sha256 e09308b6...). The coefficients and the interval are embedded in the
program. The digest printed with every verdict (`U_definition_sha256`) is the
sha256 of the compact text

    {"coefficients_descending":[4775,-190430,3501307,-39318012,300416928,-1640654808,6502333062,-18310153596,32970034584,-18522084588,-93528282146,350268230564,-662986732745,808819596154,-660388959899,358189195800,-126167814419,26662976550,-2631254953],"isolating_interval":["9351/2000","11689/2500"]}

which is `f719157810f2b09aaa462dc6b5cebe623538eaaa27a96e00d59f95dc2c7a5eae`
(`printf '%s' '<text>' | shasum -a 256`). The program refuses to run (exit 2) if
its embedded constants do not match this digest. A `reference_U.json` beside the
program is optional; if present it must be byte-identical to the master file
(sha256 5442c892...), otherwise exit 2. Its contents never enter a verdict.

## Output fields added in v1

`input_sha256` (as before), `undocumented_top_level_members`, `reference_U`
(coefficients, interval, digests, sibling status), `U_definition_sha256`,
`program_sha256`, `release`. A rejection prints `geometry: INPUT_REJECTED` (or
`NO_VERDICT` for an exception outside the input classes) with `error_type` and
`error`. All exact numbers are printed in full; long exact gaps no longer turn a
verdict into exit 2.

## Cross-check

`crosscheck_v1.py CANDIDATE.json [--require-improvement]` runs this program and
the independent checker `admit_indep_R2.py` and prints two separate verdicts
(feasibility, L versus U). Exit 3 means the two checkers disagree. Known policy
difference: admit_indep_R2 tolerates the per-square metadata members `i`, `id`,
`label`, `name`, `note`, which v1 rejects; such a file gives exit 3. Candidates
must not carry per-square metadata.

## Requirements

Python 3.11 or later (tested with CPython 3.14.6), standard library only. The
programs contain no `assert`, so `python -O` does not change them; still, do not
use `-O` in this project.
