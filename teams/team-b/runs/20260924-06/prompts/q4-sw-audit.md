# Worker prompt: q4-sw-audit — non-author software audit of the root's FREE-SQUARE-Q4 prototype (B-20260924-010 rev 2)

Queue revision 18 (master `10e8a54`; input commit `c73df17`; brief
`research/master/research-checkpoint-20260924-07/TEAM_B_NEXT.md` item 1). Launched
by the Team B spawner on 2026-09-24, after the original analytic verdict of
`rotarc-audit` (`../rotarc-audit/AUDIT.md`). To resume, relaunch with this text plus
the RESUME NOTE.

---

You are Team B auditor `q4-sw-audit`. You did NOT author the object (the master did). Do not build a duplicate general solver.

Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-06\q4-sw-audit\ .

Rules:
- Read teams/team-b/runs/20260923-01/WORKER_RULES.md and teams/team-b/runs/20260924-02/WORKER_RULES_ADDENDUM_rev7.md.
- No git mutations. Read master files with `git show origin/main:research/master/free-square-q4-20260924/<file>` and copy them into `inputs/` with sha256 recorded.
- Stdlib Python, exact arithmetic (Fractions), explicit raises, never -O, newline='\n', checkpoint.json.
- Write AUDIT.md if allowed, else the full text in your final reply.

Objects:
- `solver.py`, `rational_poly.py`, `controls.py`, `check_positive.py`;
- `controls/*` (seven controls with results and stdout);
- `CONTROL_SUMMARY.json`, `POSITIVE_CHECKS.json`, `DENOMINATOR_GUARD_CHECK.json`;
- `GATE.md`, `CENTRE_BOX.md` (the proved constant-normal centre-box extension), `REPORT.md`, `MANIFEST.json`.

The underlying theorem is ROTATION_ARCS.tex Thm 8 (FREE-SQUARE-Q4) at a0ae5580. Our analytic verdict: SOUND as a finite procedure; item 7 SOUND-WITH-REPAIR.

Audit the concrete code against the theorem:
1. Sector completeness: support sign sectors, parallel-line boundaries, chart endpoints / q = +-1 wrap, quarter-turn symmetry.
2. Extreme-point pair completeness: every pair of independent support lines, including walls and centre-box sides, in dimension 0 and 1 chambers.
3. All OR conditions: each obstacle's full disjunction of 8 separating axes (moving-owned and fixed-owned) retained at every candidate; no early pruning that loses a branch.
4. Degeneracies:
   - root multiplicities and coincident representations of the same root;
   - isolated roots (tangential double roots);
   - Sturm sequences evaluated at endpoints that are themselves roots;
   - constant or identically zero rows;
   - mixed-row degree cancellations (FF/RR/FR);
   - determinant-zero endpoints;
   - denominators vanishing at candidate angles (the added guard: is it sufficient?);
   - gcd handling;
   - degenerate centre boxes (zero width, a point).
5. Exactness: no float anywhere in a decision; the INCONCLUSIVE-on-cap semantics (a cap never returns infeasible).
6. Independently derive each of the seven controls with your OWN analytic oracle and your OWN code: do not import solver.py or rational_poly.py, and do not rely on the expected-status list. The master's own positive checks share its polynomial sign kernel.
7. Run the supplied controls with ONE process and a hard 60-second wall timeout per control (for example `subprocess.run(..., timeout=60)`). No larger case after a cap.
8. At most five additional targeted degeneracy instances, each with an analytic answer derived by you, each under the same 60-second cap. The gate allows one extra negative target beyond the named controls; state which instance is that one.
   - Candidates are in `../rotarc-audit/AUDIT.md`, proposal FSX-P1 (C1+ strip at a sector endpoint with FR determinant zero, C1−, C2 irrational endpoints, C3 zero-dimensional set, C3−).
   - Check its expected answers yourself before using them.
   - The FSX-P1 solver itself is SUPERSEDED by the root prototype and must not be built.

For each item give one of:
- SOUND;
- SOUND-WITH-REPAIR (exact repair);
- FALSE (exact failing input, reproduced under the cap);
- INCOMPLETE (the precise missing step).
Every objection needs an exact input or a proof. Software admission is the master's decision.

Report per control/RESULT_REVIEW.md: validity stage, gain versus accepted scopes (none claimed), remaining gap, and a proposed decision. No global cover and no solver enlargement.

Final reply: under ~700 words, plus the full audit text.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first; never rerun a control that already hit its cap.
