# Claim or experiment — adversary-struct (non-author audit of TEAM-A-R01-STRUCT)

- Claim ID / approach family: audit of TEAM-A-R01-STRUCT (A-STRUCT): Lemma W1-W5, Theorem X, Corollary K, Proposition G
- Producer and immutable base commit: object at `70ac1e45082a32f0c9485edf8f0bd673492f723f`,
  `teams/team-a/runs/20260922-01/structural-alternative/` (worktree copy identical: `git diff 70ac1e4 HEAD` on that path is empty)
- Auditor: Team A run 20260923-01 worker `adversary-struct` (not the author)
- Status: COMPLETE (audit). Verdict: SOUND as necessary conditions, with one repaired textual gap (Theorem X(5)) and two wording/scope notes; see `AUDIT.md`.
- Exact domain: as in the object: fifteen-core class (cor:packing hypotheses) at `L <= V = 11689/2500`, core side
  `s = 3937/4000` (and `s' = 12303/12500` where stated), fifteen unsigned tilts `<= 1/64` rad, missing row `r` constant
  after transposition; interiors disjoint, boundary contact allowed; open cores, open chords (`int Q ∩ line`); generic
  phases exclude every phase at which a probe equals a core endpoint.
- Exact statement audited: STRUCT.md Lemma W1-W5, Theorem X (1)-(5), Corollary K (a)-(c), Proposition G (with margin
  and wall-gap remark), and the exact tests of STRUCT.md section 4.
- Dependencies: TKPG (thm:tokens, chord profile, cor:packing, lem:gaps with `E subset [0,L]`; inherited audited).
  No use of TA1, SC1, R, RP3, RP4 (Team-A-audited, not master-accepted), MP6/MP7 (unaudited), or TEAM-A-R01-RP4O1.

## Log
- [start] Read WORKER_RULES, AGENTS, PROBLEM, STATUS, PROTOCOL, claims.json, templates, PLAN, BRIEF, FAMILIES,
  run-01 OBJECTION_LEDGER, STRUCT.md, author REPORT.md, claim.json.
- Read the audited inputs the object depends on: `archive/packing17_proof_7pc6f5x7/responses/master-parallel-20260922/TOKEN_STRUCTURE.tex`
  (thm:tokens, chord profile, cor:packing, lem:gaps with `E subset [0,L]`, cor:pin, thm:twoparameter),
  family-C report (definition of `R`, N1, `s'` witness), master r2 report (PAIR-WITNESS data), run-01 core-row-geometry
  report (NCORE_r1). Witness data are taken from those primary files, not from `struct_lemma.py`.
- Disclosure: I read `struct_lemma.py` (lines 190-215, 432-500, only to see which witness data it uses) and the numbers in
  `struct_tests.json` (for comparison only). I did not import or run the producer's code; all my checks are my own
  `Fraction` code in this directory.
- [analytic pass 1] Own derivations of W1, W2, W3, W4, W5, Theorem X (1)-(5), Corollary K, Proposition G written
  (see AUDIT.md). No load-bearing defect found so far; one textual gap (Theorem X(5) strictness) with a one-line repair.
- [result 1, COMPUTED_RIGOROUS + PROVED] `check_W.py` -> `check_W.json`: all 15 constants/identities exact; W2 rounding safe
  (exact bound at t=1/64 exceeds sigma0 by >= 1.207e-4); exact touching pair shows W2 is sharp to 1.214e-4; 80,000 exact
  pairs with |Dy|<=d, |Dx|<sigma0, tilts<=1/64 (and transposed): none has disjoint interiors; W3/W5 bookkeeping for all r;
  Y4 extra length 7821/160000 at r=3; W1 exactly tight (axis-parallel wall square). ALL_PASS.
- [result 2, COMPUTED on grids; proofs analytic] `check_W4_K_G.py` -> `check_W4_K_G.json`: on 165 / 18,424 / 969 kappa
  (producer grid, own fine grid with delta0-spaced pairs, scale s'): W4-recursion infeasibility <=> Corollary K violation
  (skip or consecutive jumps < delta0) on every grid point; Prop G holds for EVERY nondecreasing kappa (not only admissible);
  own case table (AUDIT.md section G) contained in the recursion's intervals; X(5) classical-full-set containment holds;
  worst free gap component exactly d - iota. Margin at s: > 98607/12500000 > iota. At s' the margin is iota'+eps' with
  eps' < 0 (still > 0, not > iota'). Corollary K sharp: skip 0->2 realized by abstract disjoint s-cores, impossible for
  actual squares (W2). ALL_PASS.
- [result 3, COMPUTED_RIGOROUS] `replay_witnesses.py` -> `replay_witnesses.json`: every producer number reproduced exactly
  (395871/134560000; 47563/6728000 with certificate 47563/6720000; 306160099/38809000000; 5179048971/659181620000);
  each violation holds for every Cor-K-admissible kappa on a 25-point grid; NEW control NCORE_r1 (run-01 R_core eps near
  miss) violates Theorem X for every grid kappa by >= 1.209e-2 (certificate x = 1.97454, full column 1 + row-r core 2).
- [result 4, COMPUTED_RIGOROUS] `e1_control_audit.py` -> `e1_control_audit.json`: Team B rational E1 at V re-verified as an
  admissible packing (17 squares, containment, 136 SAT pairs); 10 near-axis squares (E1 outside the class); W1 and W2 hold
  on all near-axis squares / 19 pairs (min separation 1.00001495 >= sigma0). Same on E1 decimals.
- [final] All four checkers re-run after refactor (K_violation moved into kernel.py): ALL_PASS x4. AUDIT.md written.

## Proof or certified construction

All verdicts rest on my own derivations in `AUDIT.md` sections 1-7 (analytic, PROVED). The label for each piece:
- W1, W2, W3, W4, W5, Theorem X (1)-(4), Corollary K (a)-(c), Proposition G: PROVED (own re-derivation; agrees with
  STRUCT.md). Theorem X (5): the written proof has a strictness gap. It is repaired in AUDIT.md section 5 (PROVED).
- Strengthenings found by the audit (PROVED, AUDIT.md section 7): (S1) Proposition G holds for every nondecreasing
  `kappa`, so Corollary K is not needed for it. (S2) At the official scale every fat interval satisfies
  `|A_j ∩ M| > iota`, where `M` is the missing set. This includes the wall-gap case, via `(w+f)/2 >= 1`.
- COMPUTED_RIGOROUS: the exact replays (item 8, plus NCORE_r1) at the declared `kappa`. COMPUTED (a grid sample of the
  continuum of `kappa`, labelled as such): robustness over all Cor-K-admissible grid `kappa`, W4 <=> Cor K on grids.
  Analytic robustness over all `kappa` is argued for PAIR-WITNESS and NCORE_r1 in AUDIT.md section 8.
Direction: actual packing in the class => Lemma W => Theorem X / Cor K / Prop G. Nothing here is a packing. Nothing
excludes the class.

## Reproduction

From the worktree root (Python 3.14 standard library, `fractions.Fraction`; no network; floats only in printouts):

| command | output file | expected last line | runtime |
|---|---|---|---|
| `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/adversary-struct/check_W.py` | `check_W.json` | `ALL_PASS check_W` | about 60 s |
| `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/adversary-struct/check_W4_K_G.py` | `check_W4_K_G.json` | `ALL_PASS check_W4_K_G` | about 40 s |
| `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/adversary-struct/replay_witnesses.py` | `replay_witnesses.json` | `ALL_PASS replay_witnesses` | about 12 s |
| `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/adversary-struct/e1_control_audit.py` | `e1_control_audit.json` | `ALL_PASS e1_control_audit` | under 1 s |

`kernel.py` is the shared exact kernel: interval algebra, W3/W5/W4 recursions, chords, fat intervals from the chord
function, and exact SAT. `e1_control_audit.py` reads Team B's file with read-only `git show 49d4f23:...` and records
its sha256. The random sampling in `check_W.py` (seeded) is a counterexample search, and every decision in it is exact.
Continuum statements are proved analytically, not by the samples.

## Adversarial checks

- Independent kernel. Nothing imported from the producer (disclosure in the log above). Witness data come from their
  primary files.
- Negative controls:
  - E1 (Team B rational packing at `V`, re-verified admissible) is outside the class, with 10 near-axis squares.
    The class-free W1 and W2 hold on it.
  - PAIR-WITNESS, N1, the `s'` witness, the thm:negative square and NCORE_r1 all violate Theorem X for every
    admissible grid `kappa`.
- Vulnerable steps named by the author (STRUCT.md section 6), all resolved by proof in AUDIT.md:
  - (i) W2 case (a): section 1.
  - (ii) probe order equals spatial order: section 4.
  - (iii) closure: section 4. No limit is needed; `kappa` is locally constant at generic phases.
  - (iv) the Prop G case list against the recursion: section 7, own table, checked against the recursion on 19,558
    grid `kappa`.
  - (v) chord `>= 1` on lines through open cores, and the conventions of lem:gaps: section 5.
  - (vi) the `Y_4` chain broken at row `r`: section 3.
- Objections: O1 (Theorem X(5) strictness) REPAIRED by an explicit proof. O2 (claim.json calls N1 a witness; it is a
  near miss; `X_4` should be defined by the explicit formula) is wording only. O3 (the "margin > iota" is official
  scale only; at `s'` it is `iota' + eps' < iota'`) is scope only. None is load-bearing after the repair.

## Coverage gained and exact remaining gap

This audit gains no new exclusion. It establishes that TEAM-A-R01-STRUCT survives a non-author adversarial audit as a
set of exact necessary conditions, pending master review. What X adds beyond TA1 + SC1 + `R` is in AUDIT.md
section 11: budgets on `X_4 \ (classical full set)`, on `X_3` and on `Y_4`, Corollary K, and `|A_j ∩ M| > iota`.
Remaining gap: Theorem X excludes nothing by itself, and `F <= D` survives. That `R ∧ X` is strictly stronger than `R`
is shown only at `s'`. At the official scale it needs a certified tiling of `R ∧ X` (A-JX `joint-x-decide`) or an
`R ∧ X` witness. G is unresolved, and the certified bound stays 4.5625.
