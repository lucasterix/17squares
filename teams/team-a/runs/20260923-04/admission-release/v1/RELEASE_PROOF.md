# Release theorem for verify_rational_packing_v1.py (team-a-admission-v1)

Label: PROVED relative to the stated Python semantics and to the inherited Team A audit
verdicts A1-A6 (SOUND, not master-accepted); the geometry and comparator code is
byte-identical to the audited prototype. Scope: exact admission tooling only; nothing
here bears on lower bounds, on G or on OPT.

## Setting

- Program P1 = `verify_rational_packing_v1.py` (sha256 in SHA256SUMS), run by CPython 3.11
  or later (tested 3.14.6), any argv, any candidate bytes F, any state of its directory.
- Unit square i: Q_i = a_i + R_i [-1/2,1/2]^2 with a_i = (x_i, y_i), columns u_i = (c_i, s_i),
  v_i = (-s_i, c_i), c_i^2 + s_i^2 = 1 exactly. Container [0,L]^2 closed. Admissible:
  every Q_i in the container, interiors pairwise disjoint, boundary contact allowed.
- Language 𝓛: rules 1-6 of CANDIDATE_FORMAT_v1.md. For F in 𝓛, [[F]] = (L, (x_i, y_i,
  c_i, s_i)) read in array order, numerals in base 10.
- U: the unique real root of PL_c (archive/legacy_workspace/root_exact3.py, sha256
  e09308b6...) in the open interval (9351/2000, 11689/2500); U is E1's side (admission-audit
  R5, inherited-exact E1). U is irrational (admission-audit R3).
- Python facts used: (F1) an uncaught exception ends the interpreter with status 1;
  (F2) `except Exception` catches every Exception subclass (ValueError, KeyError, TypeError,
  OSError, ZeroDivisionError, RecursionError, MemoryError, UnicodeDecodeError, JSONDecodeError);
  (F3) `json.loads` calls `object_pairs_hook` for every decoded object with unescaped
  names, `parse_float` for every number token with a fraction or exponent, and
  `parse_constant` for NaN/Infinity/-Infinity; a leading U+FEFF is a JSONDecodeError;
  (F4) argparse's `parse_args` returns or exits with status 2 unless a help/version action
  exists; P1 has neither (add_help=False) and no abbreviations (allow_abbrev=False);
  (F5) the int/str digit limit affects only decimal conversions int<->str, never
  comparisons or arithmetic of ints and Fractions.

## Theorem V1

(a) If P1 exits 0, then F is in 𝓛, every reader that maps JSON objects to name/value
    maps and reads numerals in base 10 obtains the same tuple [[F]], and [[F]] is an
    admissible packing of 17 unit squares in [0,L]^2. With `--require-improvement`,
    additionally L < U.
(b) If P1 exits 1, then F is in 𝓛 and either P1 printed FAIL with exact data (a vertex
    outside the box, or a pair with no weakly separating edge normal, so the interiors
    meet), or `--require-improvement` was given and [[F]] is admissible with L > U.
(c) Every other normal termination of `main` is exit 2. On F in 𝓛, exit 2 arises only from
    an environmental failure (memory, I/O) or a wrong reference configuration, never from
    the size of an exact number.

## Proof

1. Control flow. After `parse_args` (F4), `main` returns only through `return 2` (the
   exception handler, or a failed print) or `return code`. `code` is assigned only after
   `reference_identity()`, `read_bytes()`, `load_candidate()`, `verify()` and `json.dumps`
   have all returned, and `code` is 0 exactly when the result is PASS and (without the
   flag, or the comparison is 'less'); otherwise 1. Any Exception inside the `try` is
   caught (F2) and gives 2; the handler's print is guarded. BaseExceptions outside
   Exception are not raised by the code in the `try` (no `sys.exit` there; signals are not
   normal returns). This gives (c)'s first sentence and the exit-code dichotomy.
2. Reference. `reference()` returns only if the sha256 of the canonical text of the
   embedded constants equals the pinned digest, the sibling `reference_U.json` is absent
   or byte-identical to the pinned file (and content-equal), lo < hi, PL(lo)PL(hi) != 0
   and the Sturm count V(lo) - V(hi) = 1. The triple (p, lo, hi) is built from the
   embedded constants only; a sibling file can only raise. The constants are PL_c and
   (9351/2000, 11689/2500) (checked literally against the archive by test S9 and by the
   master run_checks archive pin). By Lemma C (resolve/admission-audit-f2), for rational
   L the unchanged `compare_reference` returns 'less', 'equal', 'greater' exactly when
   L < U, L = U, L > U; 'equal' never occurs because U is irrational.
3. Parse. On a path to `code`: the bytes decoded as strict UTF-8 without BOM (F3); every
   object had distinct unescaped names (hook); no JSON float/exponent/NaN/Infinity occurs
   anywhere (hooks); `verify` then requires a dict with `L` and `squares`, a list of 17
   dicts whose key set is exactly {x, y, cos, sin}, and `rational()` returns only for a
   JSON int (type exactly int, so not bool) with |value| < 10^4000, or a string fully
   matching the ASCII grammar with parts of at most 4000 digits, evaluated as
   +-int(num)/int(den), den >= 1. Then L > 0 and c^2 + s^2 = 1 exactly. Hence F is in 𝓛.
   Since every object's names are distinct, every name/value reader selects the same
   value for each name, and the base-10 value of an ASCII numeral is unique; so all such
   readers obtain [[F]], which is the tuple P1 checked (Theorem R of admission-audit-f0,
   applied to the smaller language 𝓛).
4. Geometry. The wall loop and the 136-pair loop of `verify` are byte-identical to the
   prototype. By A1-A3 (admission-audit ADMISSION_LEMMA; re-derived in f0 and f3):
   every vertex in the closed box implies the convex square is in the box; a pair with an
   edge normal n of either square and gap max(min B - max A, min A - max B) >= 0 has
   disjoint interiors (open projections are disjoint); if no edge normal of either
   square separates, the interiors meet (separating-axis theorem for convex polygons).
   So PASS gives an admissible packing and FAIL gives an exact violation. With step 2
   this proves (a) and (b).
5. Digit limit. `json.loads` runs under the interpreter default limit (4300 >= 4000
   digits), so every JSON integer allowed by 𝓛 converts, whatever PYTHONINTMAXSTRDIGITS
   says; then the limit is set to 0 (unlimited), so the string numerals (at most 4000
   digits per part by the explicit length check, which precedes `int()`), every exact
   margin and gap can be converted and printed; the caller's limit is restored in
   `finally`. By (F5) no decision depends on the limit. Hence on F in 𝓛 no ValueError
   from the digit limit occurs, which is (c)'s second sentence.

QED.

## Conservativity with respect to the frozen prototype (COMPUTED, not needed above)

For F in 𝓛 on which the prototype (with its committed sibling reference) returns
normally, both programs compute the same tuple, the same geometry and the same
comparison, so v1 gives the same exit code and the same output plus the added keys
(`undocumented_top_level_members`, `reference_U`, `U_definition_sha256`, `program_sha256`,
`release`). `corpus_check.py` confirms this on the 75-file admission-audit corpus in both
modes: exit codes differ exactly on I30-I35 (the A7/A8 files, now exit 2), and outputs
coincide on all prototype keys elsewhere.

## Dependencies and remaining gap

- Inherited: A1-A6 audited SOUND by Team A (admission-audit; resolvers f0-f3), not
  master-accepted; E1 (inherited-exact) only for reading U as E1's side.
- Not used: WP147, CM9, F15, RC1, any C14/C13/RD/H16/S1/S2/W+ candidate.
- The cross-checker's second program (admit_indep_R2, candidate TEAM-A-R02-ADMIT) is a
  safety net; Theorem V1 does not depend on it.
- Pending: the Stage-2 non-author diff/acceptance check of this release, and master
  acceptance. Finite tests (test_verifier_v1.py, mutants_v1.py) are evidence for the
  implementation, not a proof; the proof is above.
