# REPORT — TEAM-B-R01-WP147 (s_17 >= 147/32), producer `wpoint`

Provenance: transcribed verbatim by the Team B spawner from the producer's final reply in the
WP147 workflow (report `.md` writes are blocked for subagents). Supersedes the earlier draft
article `WP_THEOREM.tex` (kept byte-identical as frozen provenance of the master review; it
still \input's wp_results_*.tex and contains a ceiling section — it is NOT WP147 evidence).
The standalone proof is `WP147_PROOF.tex`.

## Producer summary

WP-1 is repaired and the 147/32 certificate passes the repaired verifier. On the unchanged certificate (sha256 `b91dc884…588f`) `wp_verify_v2.py` prints VERIFIED with all 2048 top-level tasks complete, 749,512 nodes and 0 failures. All 72 regression controls behave as required. WP147 (s_17 ≥ 147/32) is still a candidate: the non-author audits and master review are pending.

**Files** (all in `teams/team-b/runs/20260922-01/wpoint/`, LF endings)
- New:
  - `wp_verify_v2.py` (sha256 `67d20201…f068`)
  - `wp_recheck_v2.py` (`f36ca933…fb8a`)
  - `tests/test_v2_controls.py`, `tests/v2_controls_result.json`, `tests/v2_controls_output.txt`
  - `certs/v2_replay_WP_L1176_256.{json,txt}`, `certs/v2_recheck_WP_L1176_256.{json,txt}`
  - `WP147_PROOF.tex`, `make_manifest_wp147.py`, `MANIFEST_WP147.json`, `claim_previous_TEAM-B-R01-WP.json` (the old claim record)
- Changed: `claim.json` (now WP147), `checkpoint.json`.
- Unchanged and still byte-identical to commits 58f2fd1/d1b700c: `wp_verify.py`, `wp_recheck.py`, the certificate, `tests/neg_W0_up.txt`.
- Do not commit `certs/fail_C1180X_it1.json`. It is a 104 MB discovery dump.

**Replay** (run from the repo root, prefix `teams/team-b/runs/20260922-01/wpoint/`)
| Command | Expected output |
|---|---|
| `wp_verify_v2.py <prefix>certs/WP_L1176_256.txt --procs 10` | 2048/2048 complete, 0 missing; nodes 749512, closed 374871, empty 909, split 373732, failures 0; VERIFIED; exit 0; 64.9 s |
| `wp_recheck_v2.py <same cert> --procs 10` | 512/512 complete; nodes 521940, closed 260479, empty 747, split 260714; VERIFIED; exit 0; 70.7 s |
| `tests/test_v2_controls.py` | last line `ALL CONTROLS OK` (72/72) |
| `make_manifest_wp147.py --check` | `MANIFEST OK` |

**Regression controls, each rejected for the right reason**
- **WP-1 cases:** the frozen v1 still accepts `--grid 0`, `--grid -1`, `--tgrid 0` and `--maxfail 0`. The frozen recheck still accepts `--grid 0` and `--grid -1`. So the controls do detect the defect. v2 and recheck_v2 reject all of them as `invalid-option` (exit 2), and 17 further guard cases.
- **Empty grid:** `build_tasks(grid=0)` refuses it, and `decide()` refuses an empty task list.
- **Early stop and interruption:** `--node-budget 50` gives `incomplete-traversal` (exit 3). The interrupt hook and a real CTRL_BREAK both give `interrupted` (exit 3), and the JSON log never ends as VERIFIED.
- **Worker failures:** an exception in a worker and a worker that dies both give `worker-failure`.
- **Accounting:** 10 synthetic cases (missing, duplicate or unknown task, wrong box, unfinished stack, broken tree identity) are rejected; the sanity case (all tasks complete) is accepted.
- **Bad input files:** 12 malformed certificates, including `1_0`, `+1`, `1.0` and non-ASCII, are rejected. Five files fail the exact checks (zero weight, point outside, L < 3/2, total ≥ 17 W0, broken invariance).
- **Mathematical negatives, each rejected by a failing box:**
  - the empty certificate with default options;
  - W0 raised by 0.5%;
  - the heaviest orbit reduced to weight 1;
  - the points scaled to L' = 1200/256 > U (this one must fail because of E1).

## Report

- **Claim / family:** TEAM-B-R01-WP147 (queue WP147, task B-20260923-003), B-WP weighted unavoidable points. Producer `wpoint`. Certificate first committed in 58f2fd1; the new files still need the spawner commit.
- **Status:** candidate, exact-replayed by the producer.
- **Domain:** all admissible packings of 17 closed unit squares in [0,L]² (PROBLEM.tex), with free rotations, boundary contact allowed and disjoint interiors. No assumed angles, contacts, symmetry or closeness to E1.
- **Statement:** s_17 ≥ 147/32 = 4.59375.

**Proof** (`WP147_PROOF.tex`, standalone with no `\input`; compiles in 8 pages with no warnings)
1. **Weight principle (Lemma 2, Thm 3).** A packing at L < L' is dilated to L', and each enlarged square is replaced by the concentric closed unit square inside its interior. The infimum gives s_17 ≥ L'.
2. **Symmetry reduction (Lemmas 5–6).** It acts on single squares only, not on packings, and keeps angle signs. It reduces the problem to centres in [0,L'/2]² and half-angle τ in [0, √2−1].
3. **Containment (Lemmas 7–8).** r(τ) is nondecreasing only up to √2−1. Placements with τ above √2−1 are not tracked, so the TM overshoot is handled on the required interval, as the master asked.
4. **Clipping (Lemma 9).** The clip uses the exact floor of r(t0), rounding down. It covers boxes that straddle √2−1 and boxes that lie wholly above it.
5. **Membership test (Lemma 10).** One fixed maximizing corner per inequality, and an exact decision of each quadratic maximum.
6. **Traversal (Lemmas 11–12).** No sure weight is counted twice, and completed traversals cover every tracked placement.
7. **Soundness (Prop. 13).** It holds under the complete-task acceptance rule.

The certificate data are K=14, Lint=75264, W0=10⁹, 1848 points and total 16,973,646,912 = 17·W0 − 26,353,088.

**Reproduction:** see the table above. The geometric kernel of v2 has a Python AST identical to the frozen v1. Only the option guards, input validation and task accounting changed, and the node counts equal the master's replay.

**Adversarial checks**
- The controls are listed above. `wp_recheck_v2.py` is written by the same author, so it is not an independent audit.
- **Attack first:**
  - Lemma 9, the clip inside the overshoot and at straddling boxes;
  - Lemma 11, the sure weight passed down to children after clipping;
  - whether the acceptance rule in `decide()` can accept anything other than all N tasks complete.

**Coverage and gap**
- The bound moves from 4.5625 to 4.59375.
- Still open: s_17 in [147/32, U].
- The proof trusts Python 3.12 integer execution; there is no Lean formalization.
- It needs the wp147-adv audit, the Team A cross-audit and master review.
- The ceiling witness and the 1178/256 certificate are not used and are not part of this claim.

## Spawner replay (Team B spawner machine, 2026-09-23; 4 processes, machine shared)

| Command (repo root) | Result |
|---|---|
| `python -B teams/team-b/runs/20260922-01/wpoint/wp_verify_v2.py teams/team-b/runs/20260922-01/wpoint/certs/WP_L1176_256.txt --procs 4` | 2048/2048 complete, 0 missing; nodes 749512, closed 374871, empty 909, split 373732, failures 0; VERIFIED (75.8 s) |
| `python -B teams/team-b/runs/20260922-01/wpoint/wp_recheck_v2.py <same> --procs 4` | 512/512 complete; nodes 521940; VERIFIED (77.2 s) |
| `python -B teams/team-b/runs/20260922-01/wpoint/tests/test_v2_controls.py` | 72/72 controls behaved as required; ALL CONTROLS OK |
| `python -B teams/team-b/runs/20260922-01/wpoint/make_manifest_wp147.py --check` | MANIFEST OK (after restoring the producer's `tests/v2_controls_result.json`, which the control run rewrites with new timing fields) |
| `python -B teams/team-b/runs/20260923-01/wp147-adv/wp_adv_check.py research/master/wp-review-20260923/inputs/WP_L1176_256.txt --procs 4 --json <tmp>` | independent non-author checker: 864/864 DONE, nodes 738338; VERIFIED (102.7 s) |

Node counts equal the master's `default_replay.json` (749,512). Not committed: the
100 MB discovery dump `certs/fail_C1180X_it1.json` and discovery search state
(`.gitignore`; preserved on `codex/team-b-wip` where under 5 MB).

