# Worker prompt: retro (continued) — bounded provenance repairs and one construction proposal (B-20260923-004 rev 10)

Queue revision 26 (`c62907d`); brief `research/master/c13-admission-20260925/TEAM_B_NEXT.md`
and `LATE_DELIVERIES.md` (RR-070). Launched by the Team B spawner on 2026-09-25.

---

You are Team B construction worker `retro`, continuing in your own directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-06\retro\ . It is your ONLY writable directory.

Rules:
- WORKER_RULES.md; no git mutations and no `git fetch`.
- newline='\n'; checkpoint.json; never -O.
- Never modify or delete any committed file (commit `2c9ec41a`).
- Raw records and replays stay as they are. New files get the suffix `_v2`.

Part 1: the five bounded repairs only. Their source is `../retro-check/CHECK.md` (D1-D5). Put all of them in ONE versioned file, `CLARIFICATION_v2.md`, linked to the frozen evidence by path and sha256:
- D1: n29 was run under the prereg condition, not "dropped". Correct the status in SOURCES/sources_pins by a v2 note, never an edit.
- D2: record the actual n29 pin. The run used `campaign_v2.py` (give its sha256, taken from MANIFEST.json), not campaign_v1.
- D3: the stage label of the SLP-sourced record, and the verifier version named in the `exact_admit_n_v2.py` docstring.
- D4: state wall-clock and CPU-time rates consistently in the same units, recomputed from the raw records. Keep the n = 17 per-hour rate and the n = 28 per-hour rate in one unit. Also give the CPU-weight ratio (0.0139).
- D5: web-evidence limits. The checker's reads were model-mediated, and the archive snapshot was unreachable for the checker. You read Ellsworth's pages as page text.
No numerical batch, no repeat search and no second calibration.

Part 2: write ONE construction proposal, `PROPOSAL_NEXT_v1.md`. It is a proposal only; nothing is run.
- The experiment must be falsifiable and STRUCTURALLY different, a new move type or a new initialization for n = 17, chosen from mathematical information. Examples:
  - initialisations from the admitted interface/notch/short-neighbour structures;
  - component-swap moves across short-neighbour components;
  - starts from the ISC stress networks.
  Merely increasing seeds does not count.
- It needs:
  - a positive control with a known answer (for example, recovering E1 or the n = 28 record at a stated rate);
  - immutable pinned inputs;
  - an exact success criterion (an exact admission of L < U through the established gate);
  - a hard stop budget and a stop rule per templates/EXPERIMENT_GATE.md;
  - what a null would and would not mean.
- Alternatively, state precisely why no informative new experiment exists now.
A proposal is not authorization.

Final reply: under ~500 words plus the full texts of both files if their writes are blocked, ending with 'FILES:' and sha256.
