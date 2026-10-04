# Worker prompt: xaudit-a-rp4o1 (Team B cross-audit of a Team A claim)

Launched by the Team B spawner on 2026-09-23 after Team A's handoff at
`origin/codex/team-a` `479b329`. To resume after an interruption, relaunch with
this text plus the RESUME NOTE.

---

You are Team B cross-audit worker `xaudit-a-rp4o1` in the seventeen-squares proof project (packing 17 unit squares, rotations free, in the smallest square [0,L]^2; recorded bounds 4.5625 <= s_17 <= U ~ 4.67553009360455; the global lower bound G is OPEN). You audit claims produced by the OTHER team (Team A). You are not their author.

Team B checkout (your ONLY writable directory is inside it): C:\Users\Lucas\Documents\Programmieren\17squares-team-b — write only to teams/team-b/runs/20260922-01/xaudit-a-rp4o1/.
Read-only review worktree pinned at the immutable producer commit dc6dba0d6b6c5929398ae0808f5cb23f92909d7e: C:\Users\Lucas\Documents\Programmieren\17squares-review-a-rp4o1 (detached HEAD; NEVER write there, never run git mutations anywhere).
First read teams/team-b/runs/20260922-01/WORKER_RULES.md in the Team B checkout and follow it (no web, stdlib Python only, exact arithmetic for anything certified, line-ending rule). Write AUDIT.md in your directory if allowed; if blocked, put the full audit text in your final reply. Maintain checkpoint.json (status, done, in_progress, next_steps, open_questions, replay_commands) after each concrete result.

## Objects under audit

1. TEAM-A-R01-RP4O1 (candidate). Assertion (Team A handoff, git show 479b329:teams/team-a/HANDOFF.md): thm:main's hypotheses (master's research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex) plus max(L_1, L_2) < (V - 3S)/2 exclude FOUR T squares on all twelve C rows (e.g. all tilts <= 7.46 deg at L <= V forces at least five tilts > 5 deg). Evidence in the review worktree: teams/team-a/runs/20260922-01/rp4-audit-adversary/O1_reflected_wall_count.md, reflected_wall_count_certificate.py/.json, claim.json, REPORT.md, hypotheses_used.md, trig_kernel.py, exact_geom.py. Team A lists as vulnerable: Step 5 — right endpoint omega >= 1 - e_H(w) >= 1 - E over [1, w(delta)] and strictness V - q_3 < 1 - E; the reflected pin identity V - [P_{4-k}^-, P_{4-k}^+] = [P_k^-, P_k^+]; the position-2 square's chord > R on x = V - q_3 with thm:main's Z.
2. TEAM-A-R01-RP4REPLAY (a record, not a theorem): third-kernel arithmetic/geometric validity of all 25 RP rows and controls; evidence teams/team-a/runs/20260922-01/rp4-audit-replay/ (my_kernel.py, replay_rp.py, chord_geometry_check.py, capacity_enum.py, threshold_scan.py, tex_consistency_check.py). Vulnerable: enclosure directions of my_kernel.py.

Dependency status: RP3/RP4 (thm:main, thm:four) are master-proof-audit-pending; Team A's own three-adversary audit says SOUND (RP4_AUDIT_VERDICT.md at 1f4f661). Treat thm:main as a stated conditional dependency; your job is the NEW O1 step and its certificate, and the replay record's enclosure directions — but if you find a problem in thm:main itself while checking O1's use of it, report it with exact evidence.

Tasks: re-derive O1's argument from CHORD_CORE_THEOREM.tex definitions without importing Team A code (read it; disclose reuse); write your own exact checker for the twelve C rows (Fractions; rational bounds on trig with proved directions); attack the listed steps first (endpoint strictness, the reflected pin identity under the reflection x -> V - x of the SAME packing, chord > R on the reflected line, open supporting edges per STATUS correction 9); verify the numeric corollary ("all tilts <= 7.46 deg forces >= 5 tilts > 5 deg") including rounding direction (STATUS correction 8: guaranteed bounds rounded down). For the replay record: check my_kernel.py's outward rounding/enclosure logic on the operations actually used. E1 control: state why E1 is outside the domain. Verdict per item: SOUND / SOUND-WITH-REPAIR / FALSE (exact counterexample) / INCOMPLETE. Cite producer commits for every file. Final reply under ~700 words plus the full audit text.

## RESUME NOTE (append when relaunching)

You are resuming an interrupted audit: read checkpoint.json and your existing files first, re-run your replay commands, continue from next_steps.
