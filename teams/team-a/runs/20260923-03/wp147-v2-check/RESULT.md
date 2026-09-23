<!-- Materialized by the Team A spawner from the worker's structured final output (workflow run wf_49015aa4-1b1). -->

# Result — wp147-v2-check

## Summary

I checked Team B's WP147 document v2 and wp_verify_v2_1.py at commit 5849d32. I authored none of these files and ran Team B's programs only as objects under attack, on copies checked by sha256. The document has only cosmetic defects (item 1 REPAIRABLE), the verifier change affects liveness only (item 2 SOUND), and the manifests are correct (item 3 SOUND). 147/32 < U, so E1 is not excluded. WP147 stays a candidate that still needs the Team A kernel audit and master review.

- Item 1 (document): the diff has 7 changes. Each maps to RW-1..RW-5, to the producer's two precisions P1 and P2, or to a non-mathematical edit (title, version paragraph, abstract, section label). None touches the 26 theorem, lemma, proposition, proof or equation environments, which are byte-identical; the certificate identity and the pinned premise are also unchanged. A scripted LaTeX structure check passed; there is no TeX engine, so the document was not compiled. I recomputed the orbit counts (227x8 + 8x4), the total weight and the inline hashes myself. P1 (the give-up width is a positive exact rational) and P2 (an exception after the VERIFIED line only makes the exit code nonzero) are both TRUE against the code. Two cosmetic findings, F1 and F2.
- Item 2 (verifier diff): 22 top-level definitions have identical AST, including decide, the geometric kernel and the option guards. traverse and main are identical once the liveness edits are undone. Nothing in the diff changes the acceptance rule. All nine false-acceptance cases plus the tenth are rejected with exit 2. On 17 rows v2 and v2_1 give identical exit code, VERIFIED line and reason. Killing one worker (SIGKILL three times, SIGTERM once) and a group SIGINT all end quickly with exit 3 and no VERIFIED line. Pinned v2 hung in 2 of 2 runs of the same kill scenario, which reproduces the liveness defect L1 on macOS. A full v2_1 run on the real certificate with 2 processes gave VERIFIED, exit 0, in 232 s, with the same counts as the pinned v2 record.
- Item 3 (manifests): all 9 entries of the v2 manifest match their blobs. All 17 pinned files are byte-identical between 65d74da and 5849d32. The 3 external master files match at 00050cf. None of the 314 changed paths is pinned. One cosmetic note, M1.

## Overall

SOUND for mathematics and acceptance. Item 1 is REPAIRABLE for cosmetic wording only (F1, F2), item 2 is SOUND, and item 3 is SOUND with the cosmetic note M1. The v2 document may replace v1's wording once F1 is fixed (F2 is optional). WP147 stays a candidate until the Team A kernel audit and master review are done. 147/32 < U, so E1 is not excluded.

### 1. WP147_PROOF.tex (65d74da) vs WP147_PROOF_v2.tex (5849d32) — REPAIRABLE

All 7 changes map to RW-1..RW-5, to P1/P2, or to a non-mathematical edit (title, version paragraph, abstract wording, the sec:reduction label). No theorem, lemma, proposition or proof environment changed: all 26 are byte-identical. The certificate identity and the pinned premise are unchanged. The scripted LaTeX structure check passed (no TeX engine here). The RW-5 facts were recomputed independently. P1 is TRUE: the code parses the width as an exact Fraction and requires it positive, --minw 1/3 is accepted, and 0, -1/3, 1/0, nan and inf are rejected. P2 is TRUE: when the log directory was made read-only mid-run, both versions printed VERIFIED and exited 1. The only defects are the cosmetic findings F1 and F2.

Repair / gap: F1: the title silently drops 'independent audits pending', which is neither an RW repair nor a precision and is still true. Fix: restore '(status: \emph{candidate}, independent audits pending)'. F2: P2's 'only makes the exit code nonzero' omits that a traceback is printed and the log stays at RUNNING; its example needs a log file that becomes unwritable during the run. Fix: '(an exception after it, for instance when the --log file, written at the start, can no longer be written at the end, makes the exit code nonzero, prints a traceback and leaves the log record at RUNNING)'. Neither affects any inference.

### 2. wp_verify_v2.py vs wp_verify_v2_1.py: liveness only, acceptance unchanged, nine cases, worker kill — SOUND

The diff has 12 changes: signal handling in worker_init, the new bounded_shutdown/_exited helpers, the shutdown call in traverse, a log record after decide, the os._exit path, plus docstring, VERSION and imports. 22 definitions have identical AST, including decide, solve_task, process_box and the option guards. traverse and main are AST-identical once the liveness edits are undone, and EXIT_OK is returned only right after the VERIFIED print. By my own argument, killing workers happens only after a rejection is already certain, and decide() uses only the collected results, so the verdict cannot change. A 53-row dynamic run had no unexpected result: the 9+1 false-acceptance cases were rejected with exit 2; v2 and v2_1 agreed on 17 rows; SIGKILL at 4, 8 and 15 s, SIGTERM and a group SIGINT all ended with exit 3 and no VERIFIED line; pinned v2 hung in 2 of 2 kill runs (L1 reproduced). A full v2_1 run on the real certificate with 2 processes gave VERIFIED, exit 0, with identical counts.

Repair / gap: Residual liveness-only note: multiprocessing's own exit-time join is unbounded if a worker could survive SIGKILL. Not a soundness issue. v2_1 is still not pinned WP147 evidence.

### 3. MANIFEST_WP147_v2.json hashes; pinned 65d74da files unchanged — SOUND

All 9 v2 manifest entries match their 5849d32 blobs in sha256, size and LF-only flag. The pinned-manifest reference is correct and MANIFEST_WP147.json is byte-identical. All 17 pinned files are byte-identical between 65d74da and 5849d32 and match their pinned hashes. The 3 external master files match at 00050cf. None of the 314 changed paths is pinned.

Repair / gap: M1 (cosmetic): REPORT_WORDING_V2.md (added) and checkpoint.json (modified) are in neither manifest, although the v2 note says everything else is pinned; neither file is evidence. Fix: list REPORT_WORDING_V2.md, or reword the note to 'every other evidence file'.

