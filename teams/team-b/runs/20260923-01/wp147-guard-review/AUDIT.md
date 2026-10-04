# AUDIT: wp147-guard-review, a non-author review of the WP-1 repair

Team B run 20260923-01, reviewer `wp147-guard-review`. I did not author the verifier, its
repair or the certificate. The object is the producer `wpoint`'s WP-1 repair for claim WP147
(queue task B-20260923-003), in `teams/team-b/runs/20260922-01/wpoint/`. The objection is WP-1
in `research/master/wp-review-20260923/REPORT.md` and `cli_objection.json`.

## Verdicts

- **WP-1 repair: SOUND.** I found no input, option, file or process event that makes
  `wp_verify_v2.py` or `wp_recheck_v2.py` print `VERIFIED` or exit 0 unless every top-level
  task is complete.
  - Across 62 own controls and 72 re-run producer controls, every invalid, incomplete or
    certainly false input was rejected.
  - Seven minor non-soundness items (N1 to N7 below) are recommended fixes or rewordings.
    None of them is needed for soundness.
- **Proof completeness:**
  - `WP147_PROOF.tex` is **COMPLETE** as far as this review covers it (standalone, no ceiling,
    accounting guarantees stated), with two wording nits (N4, N7).
  - `WP_THEOREM.tex` is **INCOMPLETE**: it is the unchanged draft, not standalone, and it
    contains a ceiling section. It is superseded, and it must not be used as WP147 evidence
    (see Task 4).
- **Positive replay:** confirmed.

## Identity of the reviewed bytes

The wpoint directory is untracked in HEAD `8740f56`. The v2 files are not committed yet, so
all hashes below are of LF working-copy bytes.

| File | sha256 |
|---|---|
| `wp_verify_v2.py` | `67d20201549a0e4d6aa48c2908c87d029b149b91eef8fc05caa2e73aba18f068` |
| `wp_recheck_v2.py` | `f36ca9336fdc1e784589fb8eee1982ebd3f55f53e7a15748c22ef4f45c4ffb8a` |
| `certs/WP_L1176_256.txt` | `b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f` |
| `wp_verify.py` (v1) | `30cd14c9…6f836` |
| `WP_THEOREM.tex` | `5bc3db8d…3a23` |

- The certificate hash equals `research/master/wp-review-20260923/PROVENANCE.json` and the
  committed blobs in `58f2fd1` and `d1b700c`.
- v1 `wp_verify.py` equals the `58f2fd1` blob.
- `WP_THEOREM.tex` equals the `d1b700c` blob.

The spawner must commit these exact bytes. Later audits must cite that commit.

## Task 1: line-by-line review of the guards (`wp_verify_v2.py`)

### Kernel identity

`init_globals`, `rlow` and `process_box` have `ast.dump` identical to v1; I checked this
myself. The `solve_task` loop differs from v1 only in three places:
- the node-budget check at the top of the loop;
- the split counter;
- the returned status dictionary.

Every branch decision is the same, so the box sequence is unchanged. The replay confirms this
with the same node counts.

### Option validation

| Option | Validation |
|---|---|
| `--nsq`, `--procs`, `--grid`, `--tgrid`, `--maxfail`, `--node-budget`, `--test-interrupt-after` | `positive_int`: strict ASCII `-?[0-9]+`, value ≥ 1 |
| `--procs` | also ≤ 61 |
| `--minw` | `Fraction`, must be > 0 (rejects `nan`, `inf`, `1/0`, `0/1`, `-0`) |

- Argparse errors go through `GuardedParser.error`, which prints `invalid-option` and exits 2.
- Abbreviated and repeated options are converted by the same type function, so they are
  validated too. Controls O02 to O05 and O17 confirm this.
- `--nsq` only chooses the stated n. The conclusion "total < nsq·W0 and every square ≥ W0 ⇒
  s_nsq ≥ L'" is true for every nsq ≥ 1.
- `--minw` can only cause give-ups, and a give-up is a failure.

### Certificate integers

- The file must be ASCII.
- Every token must be a plain decimal integer.
- 0 ≤ K ≤ 1024, Lint ≥ 1, W0 ≥ 1, n ≥ 0, and there are exactly 4+3n tokens.
- Before any traversal: w ≥ 1, points inside the container, points distinct, all 7
  non-identity D4 images present with equal weight, total < nsq·W0, √2−1 < TM < 1,
  2·Lint ≥ 3·2^K.

### Task accounting (`build_tasks`, `decide`)

- `build_tasks` refuses grid or tgrid < 1. It checks that the breakpoints run from 0 to H and
  from 0 to T_M and are nondecreasing, so the closed boxes cover D. It requires N ≥ 1.
- `decide` returns True only if all of the following hold:
  - there are no problems;
  - `missing == 0`;
  - `tasks_complete == N`;
  - `N ≥ 1`;
  - `failures == 0`;
  - `error is None`.
- A task counts as complete only when:
  - its id is in range and not a duplicate;
  - its echoed box is the same;
  - its status is `'complete'`;
  - `nodes = closed + empty + split` and `closed + empty = split + 1`;
  - `left_on_stack == 0`.
- The second identity holds exactly when the depth-first stack is empty: the stack holds
  1 + split − leaves boxes.

### Early exits

| Path | Result |
|---|---|
| Give-up | `fails` is non-empty, so the status is `'failed'` |
| Too small to split (`<2` units) | failure, then break |
| Node budget | `'budget-exhausted'` |
| `nfail ≥ maxfail` in `traverse` | a failing task is already in `results` |
| Worker exception or `BrokenProcessPool` | `worker-failure` |
| Signal (handler) or `KeyboardInterrupt` | `interrupted` |
| Any other exception in `main` | traceback, exit 1, no `VERIFIED` line |

Every `NOT VERIFIED` code maps to a nonzero exit code (`EXIT_FOR`), and exit 0 is reached only
on the `VERIFIED` path.

### Minor findings (none gives a false acceptance)

- **N1.** Under the default Windows code page (cp1252), an option value that cp1252 cannot
  encode crashes the error path.
  - Example: `--grid ٣` (U+0663). `print()` raises `UnicodeEncodeError`, so the run exits 1
    with a traceback and no reason line.
  - It is still rejected; only the reason code and exit code are wrong (control O01).
  - With `PYTHONIOENCODING=utf-8` it prints `invalid-option` and exits 2.
  - Fix: `sys.stdout.reconfigure(errors='backslashreplace')`, or print `ascii(message)`.
- **N2.** On option errors, `--log` is left untouched, because argparse exits before the
  first `write_log`. A stale `VERIFIED` record from an earlier run at the same path survives
  (control P3). The docstring says the file "is overwritten with status RUNNING at start",
  which does not hold for option errors.
  - Rule: acceptance must be judged by the final stdout line together with exit code 0,
    never by a log alone.
  - Fix: remove or overwrite the log before parsing.
- **N3.** The log is written before the certificate is read. `--log CERT` therefore
  overwrites the certificate with JSON, and the run is then rejected as
  `malformed-certificate` (control P4). This is a foot-gun, not an acceptance.
- **N4.** An interrupt that arrives after the last task result is not reported, and the run
  prints `VERIFIED`.
  - This holds both for a real signal during the final `cf.wait` and for
    `--test-interrupt-after N` with N equal to the task count (control P5: `VERIFIED`, exit 0,
    all 2048 tasks complete).
  - It is harmless, because acceptance rests on N complete results computed by workers that
    ignore signals.
  - The docstring and Prop. 13 claim "no interrupt occurred", which is stronger than what the
    code enforces. The soundness proof does not need that clause, so it should be reworded.
- **N5.** If `write_log` fails after the `VERIFIED` line (for example, the log directory
  disappears), stdout says `VERIFIED` but the exit code is 1. This errs on the conservative
  side. Writing the log before printing would make the two agree.
- **N6.** Items in `wp_recheck_v2.py`:
  - `--grid` and `--procs` use `int()` (accepts `1_0`, `+5`) followed by a ≥ 1 check;
    harmless.
  - The two tiling checks are `assert` statements, which vanish under `-O`; they hold by
    construction anyway.
  - Its τ-split has no minimum-width guard. For K ≥ 25, a box of τ-width 1 whose spatial
    sides are between 4 and 2^(K−22) units wide is re-pushed unchanged, so the run does not
    terminate. This is a liveness problem only (the run never prints `VERIFIED`) and does not
    affect K = 14.
- **N7.** The acceptance list in the proof reads "total < 17W0", while the code checks
  total < nsq·W0. These agree for the claim, since nsq = 17 is the default. Prop. 13 correctly
  states n = nsq.

## Task 2: controls

### The producer's controls, re-run

`producer_controls_copy.py` is the producer's `tests/test_v2_controls.py` with only the
directory and output paths changed (the diff is in its docstring). The result was **72/72 OK,
ALL CONTROLS OK**; see `logs/producer_controls_output.txt` and
`logs/producer_controls_result.json`. The frozen v1 still false-accepts the four WP-1 cases,
so the controls do detect the defect.

### My own controls (`guard_controls.py`)

The record is in `logs/guard_controls_result.json`: 62 controls, 61 as expected. The one
deviation is O01, which is N1 above.

**O: option attacks (35 controls)**
- These inputs are all rejected as `invalid-option` (exit 2):
  - `1_6`, U+0663, `--grid 16 --grid 0`, the abbreviations `--gri/--maxf/--tg 0`;
  - `--minw 1/0 | 0/1 | -0 | 1e-7x | ''`;
  - `--grid '' | 0x10 | +16`, `--procs 1e1 | 100`, `--nsq 17.0`, `--foo`, `--node-budget -5`;
  - a missing certificate argument;
  - recheck_v2 with `--grid 0/-1/x` or `--procs 0/62`.
- Legal options on the WP-1 certificate `1 10 1 0` are rejected for the right mathematical
  reason:
  - `--grid 1 --tgrid 1`, `--maxfail 5`, `--minw 100000`, `--minw 1e-30`,
    `--maxfail 1000000 --node-budget 3000`, `--grid 40 --tgrid 3` and `--nsq 1000` all give
    `failing-box`;
  - `--node-budget 1` gives `incomplete-traversal` (exit 3).
- `--nsq 1` on the positive certificate gives `exact-check-failed`.

**C: certificate files (17 controls)**
- Rejected as `malformed-certificate`:
  - truncation after the last full line, truncation at half the bytes, a zero-length file,
    a header-only file;
  - a UTF-8 BOM, a NUL byte inside a token, K = 1025.
- Rejected as `exact-check-failed`:
  - truncation inside the last token (the D4 check fails);
  - a duplicated point, a duplicated whole orbit;
  - a D4 orbit outside the container;
  - a single weight lowered by 1;
  - a set invariant under both axis reflections but not under the diagonal swap;
  - total exactly 17·W0 (a centre point added);
  - Lint + 1;
  - zero or negative weights on a whole orbit.

**M: certainly false inputs, each rejected as `failing-box`**

In each case there is either an explicit exact witness or a side L' > U.
- **M1.** Take W0' = 1003999657. There is a contained closed square with cos = 15/17,
  sin = 8/17 and centre (54021/17408, 170235/69632). Its exact (Fraction) weight is
  1003999656 < W0'. W0' is only 0.39997% above W0, a sharper test than the producer's 0.5%.
  - v2: `failing-box`.
  - recheck_v2: `failing-box` (box weight 1003999589).
- **M2.** Lower one D4 orbit (8 points; point (12608, 16320) of weight 125102488) by
  2,000,009. This reduces [0,1]² from 1004000017 to exactly 999999999 = W0 − 1.
- **M3.** Keep the same integers but set K = 13, so L' = 147/16 > U. The square [0,1]² then
  has exact weight 0.
- **M4.** Scale the points by 57/56 to L' = 1197/256 > V > U (no rounding ties; D4 invariance
  is re-checked). Dilate the exact rational E1 packing at V
  (`lp-branch/e1_rational_at_V.json`) by 1197·2500/(256·11689). This gives 17 closed unit
  squares that are exactly contained and pairwise disjoint (separating-axis test in
  `Fraction`). Their exact weights sum to less than 17·W0, and the lightest weighs 0.

**P: process-level controls**
- **P1.** A real `taskkill /F` of one pool worker during the positive v2 run gives
  `worker-failure` (exit 3).
- **P2.** The same for recheck_v2 gives `worker-failure` (exit 3).
- **P3, P4, P5.** These are N2, N3 and N4 above.

### Minimal-weight search

`find_min_squares.py` finds explicit squares by an exact axis-aligned sweep plus a float-guided
rotated search (discovery only); every reported weight is exact.
- The lowest weight found is 1003999656 (+0.39997% over W0).
- The corner square [0,1]² weighs 1004000017.
- No square found has weight < W0. The certificate has only about 0.4% slack.
- Record: `logs/min_squares_1176.json`.

## Task 3: positive replay

`logs/pos_v2_replay.{txt,json}` records the run: certificate sha256 `b91dc884…588f`, exact
checks PASS, and `VERIFIED`, exit 0, in 87.6 s (the machine was shared).

| Measure | Value |
|---|---|
| Top-level tasks | 2048 |
| Returned | 2048 |
| Complete | 2048 |
| Missing | 0 |
| Nodes | 749512 |
| Closed | 374871 |
| Empty | 909 |
| Split | 373732 |
| Failures | 0 |

Both tree identities hold:
- 374871 + 909 + 373732 = 749512
- 374871 + 909 = 375780 = 373732 + 2048

Control P5 is a second complete v2 run (`VERIFIED`, 42.8 s). The numbers equal the producer's
record and the master's v1 default replay (749,512 nodes, 374,871 closed, 909 empty).

## Task 4: the proof documents

**`WP_THEOREM.tex` has not been completed.** It is byte-identical to the `d1b700c` draft.
- It still `\input`s `wp_results_lower.tex`, `wp_results_ceiling.tex` (which inputs
  `wp_results_ceiling_witness.tex`) and `wp_results_structural.tex` (which inputs
  `wp_results_structural_numbers.tex`).
- It contains the section "The ceiling of the method", with Theorem ceiling and the W1192
  witness.

It is not listed in `claim.json` or `MANIFEST_WP147.json`. It must be labelled a superseded
draft and must not count as WP147 evidence.

**`WP147_PROOF.tex` is the replacement.**
- It has no `\input` or `\include`. It compiles with pdflatex to 8 pages with no warnings or
  undefined references (built in `%TEMP%\tb_tex_guard`).
- It uses no ceiling: the abstract and the "Not used" paragraph say so explicitly.
- It states the accounting guarantees that the code enforces: the positivity guards, strict
  parsing, the exact checks, N ≥ 1 and tiling, the id, box, status and identity requirements,
  failures = 0, and reason-coded rejection with a nonzero exit code (Section "Complete-task
  accounting"; Prop. 13).

I also checked Lemma 10 against the code:
- the corner choice for F1 to F4, from the partial-derivative signs for t ∈ [0,1);
- the expansions of q1 to q4 and the integer coefficients (A, B, C);
- the scalings of the endpoint, vertex-position and B² > 4AC tests.

All of these match. The clip (Lemma 9) uses r(t0) only when t0 ≤ √2−1, where r is monotone;
boxes that straddle or exceed √2−1 are handled as stated. Nits: N4 and N7.

## Remaining gap and scope

- This review covers the guards, accounting, controls and replay. It is not the analytic
  audit of the continuum decision; that is `wp147-adv`, together with the Team A cross-audit
  and master review.
- The trusted base is CPython 3.12 integer execution; there is no Lean formalization.
- WP147 stays a candidate until the reviewed bytes are committed and the remaining audits
  pass.

## Replay

Run from the repository root with Python 3.12, standard library only.

```
python teams/team-b/runs/20260922-01/wpoint/wp_verify_v2.py teams/team-b/runs/20260922-01/wpoint/certs/WP_L1176_256.txt --procs 10
   # VERIFIED; 2048/2048 complete; nodes 749512 closed 374871 empty 909 split 373732 failures 0; exit 0
python teams/team-b/runs/20260923-01/wp147-guard-review/producer_controls_copy.py
   # 72/72 ... ALL CONTROLS OK (writes logs/producer_controls_result.json here)
python teams/team-b/runs/20260923-01/wp147-guard-review/find_min_squares.py teams/team-b/runs/20260922-01/wpoint/certs/WP_L1176_256.txt teams/team-b/runs/20260923-01/wp147-guard-review/logs/min_squares_1176.json
   # min exact weight 1003999656; "squares with exact weight < W0: 0" (~50 s)
python teams/team-b/runs/20260923-01/wp147-guard-review/guard_controls.py
   # 61/62 as expected; the only deviation is O01 (N1, still a rejection); ~3 min
```

The large generated C-series inputs were deleted after the run. They are regenerated
byte-identically by `guard_controls.py --only C`, and their sha256 hashes are in the results
JSON. The M-series inputs are kept in `gen/`.
