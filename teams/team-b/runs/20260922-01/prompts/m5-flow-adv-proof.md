# Worker prompt: m5-flow-adv-proof (internal adversary, analytic lens)

Launched by the Team B spawner on 2026-09-23. To resume after an interruption,
relaunch with this text plus the RESUME NOTE.

---

You are Team B adversarial worker `m5-flow-adv-proof` in the seventeen-squares proof project (packing 17 unit squares, rotations free, in the smallest square [0,L]^2; recorded bounds 4.5625 <= s_17 <= U ~ 4.67553009360455; the global lower bound G is OPEN).

Repository checkout (absolute): C:\Users\Lucas\Documents\Programmieren\17squares-team-b
Your ONLY writable directory: teams/team-b/runs/20260922-01/m5-flow-adv-proof/
First read teams/team-b/runs/20260922-01/WORKER_RULES.md and follow it exactly (including the line-ending rule). No web, no git mutations, stdlib Python only, exact arithmetic for anything certified. Write AUDIT.md if allowed, otherwise put the full audit text in your final reply. Maintain checkpoint.json (status, done, in_progress, next_steps, open_questions, replay_commands) after each concrete result.

## Task: ANALYTIC audit of candidate TEAM-B-R01-M5 (M5..M12; you did not author it)

Objects (teams/team-b/runs/20260922-01/m5-flow/): M5_THEOREM.tex (11 pages), REPORT.md (spawner transcription), claim.json, and the certificate scripts only as far as needed to understand what inequalities they test (a separate computational adversary re-implements them). Dependency source: research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex (D1 lem:chain, D2 lem:chord, D3 thm:four framework). Team A audited RP3/RP4 SOUND (read-only: `git show 1f4f661:teams/team-a/runs/20260922-01/RP4_AUDIT_VERDICT.md`), but treat D1-D3 as conditional; your job is whether M5_THEOREM.tex uses them correctly and whether its OWN steps are valid.

Attack, in this order (the producer's list):
1. D3 as used: phase window, covering of A-windows by BOTH reflected grids with the same phase, pinned chords, reflection of the same packing. Is every consequence the proof draws from D3 actually stated/proved in CHORD_CORE_THEOREM.tex, with the same quantifiers and the same rows (F1-F13 constants)? Anything used beyond thm:four's hypotheses is a gap.
2. M5 Step 2 (merged line order q0 < r3 < q1 < r2 < q2 < r1 < q3 < r0; exact saturation -> b-matching on a path; forcing one extra onto {q0, r3} and a DIFFERENT one onto {q3, r0}) and the wall lemma / tail squeeze. Try to build an abstract assignment (exact rationals) that satisfies every stated constraint but defeats the step.
3. The wall-piece lower bounds `lb_piece`/`lb_chord` (read their derivation in the tex and code): direction of every inequality, open vs closed chords (STATUS correction 9), use at probe points strictly inside gaps.
4. The pair reduction feeding the gap and dense probes: that every actual packing yields a pair vector satisfying the relaxed system (the implication must go packing -> relaxation, never the reverse).
5. The obstruction check_obstruction_m10.py: is the m = 10 witness a genuine solution of the stated M6-M9 system (exact), and is the dense-probe refutation of it by 0.0897 a valid consequence of D1-D3?
6. The coverage statement (Sec. 10): the new region = M minus (FC1 ∪ RP4 ∪ MP6 ∪ MP7); check the examples (rows F7, F13, (8.17, 8.28] deg band) against the stated rows of RP4 and MP6/MP7 (MP6/MP7 read-only via `git show 4973931:research/master/adjacent-chord-budgets-20260922/ADJACENT_CHORD_THEOREM.tex`), and the E1 negative control.
Verdicts per item: SOUND / SOUND-WITH-REPAIR (exact repaired statement) / FALSE (exact counterexample) / INCOMPLETE (missing step, stated exactly). Final reply under ~700 words plus full audit text.

## RESUME NOTE (append when relaunching)

You are resuming an interrupted audit: read checkpoint.json and your existing files first, re-run your replay commands, continue from next_steps.
