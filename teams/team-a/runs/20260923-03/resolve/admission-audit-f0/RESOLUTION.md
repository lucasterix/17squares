<!-- Materialized by the Team A spawner from the worker's structured final output (workflow run wf_eec18441-e2f). -->

# Objection resolution — resolve/admission-audit-f0

- resolution: **repair**
- severity_if_defect: statement

## Derivation

# Objection resolution: admission-audit finding A7 (input guards of the exact admission prototype)

(The harness refused a REPORT.md write, so this text is in REPORT.txt.)

- **Claim:** TEAM-A-R02-A7GUARD (candidate, see claim.json).
- **Object of audit:** master 00050cf, `research/master/open-search-20260923/verify_rational_packing.py` (sha256 f81c4eab...c4904a; the same bytes at ba22bc4). I read it with `git show`. I read the auditor's evidence I30-I35 without changing it.
- **Resolution:** REPAIR. Severity: statement. No geometric step and no comparator step is affected.
- **Domain:** byte strings F given to the prototype P, or to the repaired P'. Format as in CANDIDATE_FORMAT.md. Runtime is CPython 3.14.6 (json, re, int, Fraction, unicodedata).
- **Dependencies:**
  - admission-audit A1-A5 (Team-A-audited SOUND, not master-accepted), used only for what a PASS means geometrically.
  - E1, used only through the V-control.
  - None of RP3/RP4, MP6/MP7, CM9, WP147, RC1, TEAM-A-R01-STRUCT, RP4O1 or the fifteen-core closure.

## What the step can mean

P reads the bytes, sets D = json.loads(F) (line 168), runs verify(D) (lines 111-157) and exits with code 0, 1 or 2. Its output binds the verdict to input_sha256 and prints L and the pair witnesses. It never prints the square coordinates.

The format document does not say:
- what a repeated member name means;
- which digit characters are allowed;
- whether other members may appear.

Two readings of the step:
- **(S-parse)** Exit 0 implies that the tuple pi(F), produced by CPython's json and by rational(), consists of 17 exact rational unit squares with L > 0, and that this tuple is the one that passed the geometric checks.
- **(S-file)** Exit 0 implies that F itself denotes an admissible packing: every reading of F that is consistent with the document gives the same tuple, and that tuple is admissible.

## Step 1. S-parse holds as written (PROVED)

The only PASS return is line 151, which comes after all the guards. So on an exit-0 path:
- D is a dict.
- D['L'] and D['squares'] exist. Otherwise a KeyError gives exit 2.
- L > 0.
- squares is a list of exactly 17 entries.
- Each row is a dict holding x, y, cos and sin. `row['x']` raises TypeError on a list, a string or a scalar, and raises KeyError when the key is missing; both give exit 2.
- rational() returns only in two cases:
  - an exact int (bool is excluded, since `type(True) is bool`);
  - a string that fully matches `-?\d+(/[1-9]\d*)?`. It gives +-N/D, with N and D read in base 10 using each digit's Unicode decimal value. D >= 1 because its first digit is ASCII 1-9.
- No float is ever formed.
- c^2+s^2 = 1 holds exactly.

The caught exceptions give exit 2. RecursionError (item A8) gives exit 1 and never exit 0.

Runtime checks:
- **Part A**, exhaustive over all 1114112 code points: `\d` matches exactly the Unicode Nd characters (760 code points). Each of them has one decimal value in 0..9, and int() and Fraction() both use it. With re.ASCII, `\d` matches only 0-9.
- **Part B**, all 960799 strings of length at most 7 over {-, /, 0, 1, 7, U+0663, U+FF11}: on the 160155 strings of the prototype grammar, Fraction(s) equals my own base-10 evaluator.

## Step 2. S-file fails for P: certified counterexamples with duplicate names

CPython keeps the last duplicate: its default parse equals an explicit last-wins hook on every file below. A first-wins reader is equally consistent with the document.

P exits 0 (no flag) on all five files. In each case the last-wins reading is admissible (my exact certificate: all vertices in [0,L]^2, and every pair weakly separated on an edge normal). The first-wins reading is not, with the exact witness shown:

| File | First-wins reading | Exact witness |
|---|---|---|
| I30 | L = 4 | square 4 has the vertex (5,0) |
| I31 | square 0 equals square 4 | the point (9/2, 1/2) is interior to both |
| D1 (mine) | the V-control, preceded by "L": "23/5"; first-wins L = 23/5 < U | the vertex y = 116889813/25000000 > 23/5 |
| D2 (mine) | square 0 first lists square 5's values, so square 0 equals square 5 | the point (99284683/25000000, 270424259/100000000) is interior to both |
| D3 (mine) | like I31, but the second name is escaped as `x` | the duplicate is visible only after unescaping |

- For D1 and D2 the last-wins reading is the V-control itself. Its tightest pair (3,13) has gap 187271975535131/12530477884825000000.
- On D2, P prints the same output as on the V-control except input_sha256. I checked this by running a copy of P, for information only. So S-file is false for P.
- There is no false improvement here: every last-wins L is 5 or V, both above U.
- Interior test: int(a + R_theta Q) is the set of z with |(z-a).u| < 1/2 and |(z-a).v| < 1/2.

The other sub-findings are not value ambiguities (PROVED):
- **Unicode digits and leading zeros (I34, I35).** Each Nd character has exactly one decimal value, and a leading zero does not change a base-10 value. A reader therefore either rejects the file or reads the same value. I34 and I35 parse to exactly the canonical grid tuple. I34's bytes are ASCII (the digit arrives through the escape `١`), so the check has to act on decoded strings.
- **Unknown members (I33).** An unknown member has no meaning in the format, so every reader agrees on the tuple. It can still contradict the data: honouring theta = 1/2 would put a vertex at y <= 1/2 - (23/48 + 7/8)/2 = -17/96 < 0. This uses cos t >= 1 - t^2/2, and sin t >= t - t^3/6 for t >= 0.
- **Encoding (remark).** P accepts UTF-16 (D4) and a UTF-8 BOM (D5). The first character of a JSON text is ASCII, so the encoding and byte order are determined and the decoded text cannot differ between readers.

## Step 3. Repair (repair.patch; verify() is unchanged)

- **R1:** `json.loads(raw, object_pairs_hook=unique_pairs)` rejects a repeated decoded name in any object at any depth (exit 2).
- **R2:** rational() adds `re.ASCII`. Leading zeros stay allowed.
- **R3:** the output field `undocumented_members` lists extra members at the top level and in each square.

**Theorem R (PROVED).** Let P' be P with R1-R3. Suppose P' exits 0. Then:
1. Every object has distinct decoded names. The CPython decoder calls the hook on every object with decoded names, and the hook raises on any repeat.
2. All 69 numerals are ints or ASCII strings in `-?[0-9]+(/[1-9][0-9]*)?`. Part B shows this is exactly the prototype grammar restricted to ASCII.
3. Consequently every reader that maps objects to name->value maps and reads the numbers in base 10 gets the same tuple [[F]], and [[F]] is the tuple P' checked. The reason is that every selection policy coincides when each name occurs once.
4. [[F]] passed the unchanged checks A1-A3, and A4-A5 as well with the flag (then L < U).
5. Every undocumented member is listed in the output.

**Conservativity.** On any F with no repeated name and no non-ASCII numeral, P' gives P's exit code and P's output plus one field. Otherwise P' never exits 0.

**Part G (information only), P and P' on 80 files in 2 modes (160 runs each):**
- The exit codes differ only on I30, I31, I34, D1, D2 and D3 (12 runs change to exit 2).
- I33 keeps exit 0 and reports theta. I35, D4 and D5 keep exit 0.
- All P* and V* controls keep an identical output.
- I32 keeps exit 1 (that is item A8).

**Optional hardening (not needed for Theorem R).** `strict_guard.py` adds four rules: UTF-8 without BOM, no floats anywhere, no leading zeros, and rejection of undocumented square members. It accepts all 37 P* and V* files and rejects all 43 I* and D* files. On the files it accepts, its parse equals the prototype-model parse.

## Verdict

The auditor's REPAIRABLE verdict is confirmed.
- A7 is valid for S-parse.
- A7 fails for S-file, with certified counterexamples.
- R1-R3 is proved sufficient and conservative.
- Of the sub-findings, only duplicate names creates a value ambiguity.
- Until R1-R3 is applied, an exit-0 certificate is a statement about CPython's last-wins parse, not about the file.

Nothing changes 4.5625 <= s_17 <= U. G stays unresolved, and E1 is never excluded: the V-control passes under both P and P'.

**Replay:** `sh teams/team-a/runs/20260923-03/resolve/admission-audit-f0/replay.sh` takes about 45 s; its last line is `RESULT: ALL CHECKS PASS`. The producer code is never imported; it runs only as a subprocess, for information. Hashes are in SHA256SUMS.txt.

**Remaining gap:**
- The master must apply R1-R3, or restate the certified statement as referring to CPython's parse.
- A8 is untouched.
- This resolution needs a non-author audit.
