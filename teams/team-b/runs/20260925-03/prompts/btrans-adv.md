# Adversary prompt: btrans-adv — non-author check of btrans (B-20260925-013)

Queue revision 33. Runs only after `btrans` has exposed its concrete statements.

---

You are Team B adversary `btrans-adv`. You authored neither BOUNDARY_TRANSFER.tex nor the btrans work.

Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260925-03\btrans-adv\ .

Rules:
- WORKER_RULES.md; no git mutations and no `git fetch`.
- Own exact code (Fractions), explicit raises, never -O, newline='\n', checkpoint.json.
- Write AUDIT.md if allowed, else put the full text in your final reply.

HARD LIMITS, the remainder of the shared assignment cap:
- Elapsed deadline **2026-09-25T04:54:00Z** (the shared clock started at 04:09:56Z, when the author was launched). Check `date -u` at the start and before every step.
- At most 60 CPU-seconds.
- At most 2 processes.
- If the deadline hits, checkpoint and list the unfinished checks as PENDING.

Check the btrans work in `teams/team-b/runs/20260925-03/btrans/`.
1. For EVERY non-SOUND finding of btrans on the wall-frame theorem and the edge penalty:
   - Is a counterexample genuine and inside the hypotheses (closed squares, contacts allowed, container, boundary centres including collinear ones)?
   - Is the missing step really missing?
   - Is the repair correct?
2. Spot-check one item btrans marked SOUND, by your own derivation. Prefer the subtraction direction with collinear boundary centres, or the strict edge-length cap below two.
3. The step-2 statement:
   - quantifiers and domain are stated;
   - the proof is complete, or the exact counterexample is checked with your own exact code;
   - the packing control is legal and nonvacuous;
   - there is no hidden E1-at-U exclusion, no b <= 4 assumption, and no uniform boundary sum assumed;
   - the claimed new information beyond area and perimeter is real.
4. Nothing is overclaimed: no scalar bound, no k = 7 claim.

Verdict per finding: CONFIRMED / REJECTED (with reason) / NEEDS-REPAIR. Report in under 500 words, ending with 'FILES:' and sha256.
