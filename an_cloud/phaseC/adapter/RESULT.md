# RESULT c3-adapter (final, 30 Sep 2026, 02:45 CEST)

Dir: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/C/c3-adapter
(README_ADAPTER.md = German handover for the cloud; STATE.md = log).
No packing below U was found or computed, so there is no ALERT.
Wall clock: 00:51 → 02:45. CPU ≈ 0.62 CPU-h of the 1 CPU-h cap, all at nice 15, one heavy process at a time.

## Gate report

C3:
- **leaf types designed = YES.** `excluded_semi` and `excluded_g10`, formats in README §3.
- **adapter+patch = YES.**
  - `leaf_ext.py`.
  - `bnb_certify_ext.patch`: 69 lines. It applies with `patch -p1` to cloud head 0c45776 and turns bnb_certify.py SHA
    3098d0a2… into 389b0a93….
  - Optional `bnb2_ext.patch`: bnb2.py SHA 1a15bc0c… → 28580923….
  - `install_c3.sh` checks the hashes before and after patching.
- **binding (stale cert refused) = YES.** Refused: NS1/NG1 (a stale record from another node), NS2/NG1b (stale
  certificate content), NS4/NG3 (the node changed after certification), NS3/NG2 (a tampered box; `--build` also lists
  it in `ext_stale`).
- **tests pos/NC = 14/14 and 24/24.**
  - SEMI 6: the a3a E1 box as index and as tree status, plus the a3a native bnb2 trees id/ma/mx/r90.
  - g10 8: the Burns bnb2 root, M2, Cantrell, Burns with a free rattler (drop and split), M2 with 3 free rattlers (drop,
    and split into 8 pieces), and B2's whole Burns bnb2 tree of 46 leaves.
  - Plus the bnb2 hook test, 4/4.
- **rattler range fix = YES.**
  - The automatic mode tries drop first (sub-packing lemma), then a sign split (each piece ≤ 45.0006°, one chain per
    piece).
  - Burns with a free rattler closes both ways; M2 with 3 rattlers closes both ways.
  - The one-window control (NG9) is refused by check_chain ("B0 angle range too long").
- **README = YES** (German, README_ADAPTER.md).

## What was built

- **`leaf_ext.py`** covers the certifier side and the producer side.
  - Certifier side:
    - canonical class list and binding hash;
    - deterministic export of both certificate types, with byte-wise re-export from the replayed node;
    - record, file and binding checks;
    - subprocess calls of the checkers, each with exit code, JSON verdict and SHA-256;
    - `cert/ext_report.json`.
  - Producer side:
    - a3a search, r = 3/100 first, then 17/500;
    - the g10 chain producer;
    - ancestor-chain reuse via bipartite matching (it only proposes; exact containment decides);
    - post-hoc index for residual leaves;
    - an optional bnb2 hook with loose cost gates, which verifies each certificate before claiming the leaf.
- **`vendor/`** holds copies of:
  - the a3a checker (paths A and B, JS path C);
  - the g10 checker check2;
  - g10_contain_exact.py;
  - the g10 engine;
  - e1_exact.json, SHA pinned.

  The only change to these copies is the E1 path (`vendor/PATH_PATCHES.diff`). The vendored copies give verdicts
  identical to the originals.
- **`vendor/g10engine/g10_leaf_producer.py`** is new: the automatic rattler handling full → drop → split.

## Key numbers

| Test | Result |
|---|---|
| Final run (02:22–02:43, final code) | pos 14/14, NC 24/24, exit 0, children CPU 500 s |
| Hook test | 4/4, 34 s |
| Run 1 (code before self-review) | pos 14/14, NC 24/24, hook 4/4 |

**PG6.** B2's Burns bnb2 tree (46 leaves) is certified by the patched bnb_certify:
- 19 lib leaves in 3 groups, with the same min surpluses as B2: 4201083984, 7508914025, 48638643399;
- 15 empty;
- 12 `excluded_g10`: 8 by their own chain and 4 (depths 35, 36, 38, 45) by reuse of the root chain;
- STATUS PASS, residual 0.

**Rattlers.**

| Case | drop | split |
|---|---|---|
| Burns, free rattler (±0.15, any angle) | 16 squares, 3.1 CPU-s | 2 pieces, 8.3 CPU-s |
| M2, 3 free rattlers | 14 squares, 3.5 CPU-s | 8 pieces, 54 CPU-s |

**Constants.**
- U_hi = upper end of U's isolating interval; U < U_hi = T − 4.84e-17 < T.
- The exact sign change of P_L on the interval is re-checked (`leaf_ext.py pin`).

## Claims

1. **Theorem S (excluded_semi): no packing with L < U realises the node.**
   - BEWIESEN modulo SEMI-E1 C(i)/x(i), the E1 data and Kleddamag.
   - Proof: a3a handover Theorem 6 plus the binding lemma.
   - Instances VERIFIZIERT-EXAKT: paths A and B agree.
2. **Theorem G (excluded_g10): no packing with L ≤ U_hi realises the node.**
   - BEWIESEN modulo the g10 library T1–T6 and T9 (TIGHT+CHAIN), the correctness of check_chain and containment, and
     Kleddamag.
   - Instances VERIFIZIERT-EXAKT.
3. **Sub-packing lemma (dropping classes is sound)** and the split-cover lemma: BEWIESEN (trivial). The cover is checked
   in exact integers.
4. **Adapter behaviour.** Stale, tampered and changed-node certificates are refused, as are wrong labels, enlarged boxes,
   a missing core square, n = 2, a wrong assignment, a tampered chain, a missing piece, a split gap, the rattler in one
   window, L_min too low or too high, a localisation chain, a missing certificate and a missing binding. This is
   VERIFIZIERT-EXAKT: 24/24 with exit codes and reasons.
5. **The 0.02 enlargement of the a3a E1 box is correctly accepted.** The x-allowance of square 8 is +0.03 at r = 3/100,
   so this is a mistaken NC idea, not a checker fault. The NC now uses 0.05. VERIFIZIERT-EXAKT.
6. **Own g10 chains of sub-boxes can fail where the ancestor's chain contains them.** 4/12 Burns leaves at default
   rounds 10 and max_nodes 150. The failure is FLOAT (engine behaviour); the containment is VERIFIZIERT-EXAKT.
7. **The first hook gate (2.0°) never fires on ±1° nodes.** The window of such an axis class is 2·2·atan(53/6000) =
   2.02°. BEWIESEN (arithmetic); the fix is tested.

## Open issues

- tbnb_certify.py is not patched; step 2c uses bnb2.
- Not run on the cloud's Linux.
- No real 2c (`bnb2_e1p`) residual node exists yet.
- The global 2c cost from the E1-pattern root is unmeasured.
- No independent (cross-model) review of leaf_ext.py and the patches yet.
- The SEMI radius policy (3/100 vs 17/500) is the cloud's decision. Both are accepted and logged per leaf.
- The JS path is optional (`C3_SEMI_JS=1`), not the default.

## Files

- **Handover:** leaf_ext.py, bnb_certify_ext.patch, bnb2_ext.patch, install_c3.sh, README_ADAPTER.md, MANIFEST.sha256.
- **vendor/:** a3a, g10check, g10contain, g10engine, data.
- **tests/:**
  - scripts: run_tests.py, test_bnb2_hook.py;
  - final results and logs: results_all.json, results_hook.json, log_all.txt, log_hook.txt;
  - prelim/: earlier runs;
  - runs/: all test run dirs, including certificates and reports.
- **work/code:** the cloud code with both patches applied, for testing only.
