<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_04ce973d-921). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — c14-struct-decide

## Summary

Full report: teams/team-a/runs/20260923-01/c14-struct-decide/REPORT.txt. The harness refused REPORT.md, so the report was written to REPORT.txt. Proofs are in C14X.md (sections 0-6; no TeX engine, checked structurally).

# c14-struct-decide: family A-14, run 20260923-01, wave 3

- Inputs were read at f505750. Nothing is committed; the spawner commits.
- Claims (all candidates, all CONDITIONAL): TEAM-A-R03-C14X-W14, TEAM-A-R03-C14X-CONST, TEAM-A-R03-C14X-MOVE.
- Checks: exact replay by an independent verifier written by the same worker. No non-author audit yet.

## Domain
- Packings of 17 unit squares in [0,L]^2, L <= V = 11689/2500 (container enlarged to V).
- Exactly three unsigned tilts lie in (1/64, pi/4], covered as m = tan(t/2) in [1/128, 41422/100000] with both signs.
- Rotations are unrestricted, interiors disjoint, boundary contact allowed, chords open, phases generic.
- C14^c: the missing multisets K and Lambda are constant. C14^m: moving holes.
- The conditions t_max > 8.03 deg and t_mid > 1.28 deg are never used.

## Dependencies
- Candidate C14-TOK (c),(d),(e),(g). The auditor found it SOUND; it is not master-accepted.
- FOURTEEN Lemmas chord, core and gapm, re-derived; ell(1/64) - s >= 451/196608000 exactly.
- STRUCT W2, re-proved.
- Not used: RP3/RP4, MP6/MP7, STRUCT as a whole, RP4O1, O1R, SC1, TA1, FF1, C14-FOOT (ii), C14-LABELWIT.

## Proved results (C14X.md)

**Lemma W14.**
- With constant K and Lambda, the 14 tokens are fixed. Wall bounds plus the separating-axis argument give row and column difference chains.
- Tightest bounds come from longest paths, with closed forms.
- Where two holes weaken it: in a row, the chain runs only from each wall up to the hole. A row whose hole is in column 0 or column 3 loses its wall insets on that side.

**Theorem X14 and typing.**
- The guaranteed coverage c_g gives T chords in windows [j, j + V - c_g], with sum at most V - c_g.
- Each fat interval misses X4 and lies in a live component that meets a hole band.

**Prop G14.** An exact table of the X4 end covers for all 21 orbits (w14_struct.json).

**Central G_2 branch.**
- G_2 is dead with margin exactly eps iff K = {0,3} (in x) or Lambda = {0,3} (in y).
- It is removed by the closed form f >= sqrt2 - gamma > d, uniformly in the tilt.
- A second eps-level effect exists when G_2 is live: at 45 deg the LP margin is only 2e-6 to 5e-6 (the two m=2 poke windows force x + y = V). It is certified by depth-14 single-square tiling.

**Relaxation R14 ^ X14.**
- Rows: container, typing, sub-labels, poke windows, T-T separating axis, T-core separating axis. Each row has a proof of direction.
- Coupled mode adds shared core variables, W2 chain rows and linked window rows.

**Certificates.**
- Leaves are exact interval Farkas contradictions.
- Pair jobs are tiled over the F-domains of the single-square jobs.
- A sign-wise pigeonhole over labelled cells gives the exclusions.

**Lemma M (moving holes).** At most two cell-disjoint chains of one-step sliders. This gives 190 orbits, and the verifier's independent enumeration agrees.

## Verified results
Final verifier run: VERIFY PASS, 0 failures, 11,229,319 exact leaves.

**CONST: 13 of 21 orbits excluded (78 of 120 hole pairs).**
- {(0,0),(0,1)}, {(0,0),(0,2)}, {(0,0),(0,3)}, {(0,0),(1,2)}, {(0,0),(1,3)}, {(0,0),(2,2)}, {(0,0),(2,3)}.
- {(0,0),(3,3)}: the corner-diagonal central-G_2 branch.
- {(0,1),(0,2)}, {(0,1),(1,1)}, {(0,1),(2,1)}, {(0,1),(2,3)}, {(0,1),(3,1)}.

**MOVE: 95 of 190 patterns excluded.** 54 of them close by single-square certificates alone.

## Incident
The verifier caught a producer bug: an id()-keyed cache returned stale rows. It was fixed and every certificate was regenerated. An apparent speed-up from spatial branching was an artefact of this bug and is not claimed.

## Controls
- E1 at U and E1 at V each have 10 near-axis squares, so both are outside the class.
- An actual 14+2 configuration satisfies every row in both code paths, decoupled and coupled.
- Random separating-axis and poke tests pass.
- Hole cells are LP-feasible, so the relaxation is not vacuous.

## Gap
- Open constant orbits: {(0,0),(1,1)}, {(0,1),(1,0)}, {(0,1),(1,2)}, {(0,1),(1,3)}, {(0,1),(2,2)}, {(0,1),(3,2)}, {(1,1),(1,2)}, {(1,1),(2,2)}.
  - Two T squares in an interior hole next to the other hole ran past the time limits.
  - The decoupled-feasible pairs of {(1,1),(2,2)} close in coupled mode.
  - No triples were run.
- 95 moving patterns are open.
- Pending: TOK acceptance and a non-author audit.
- Nothing here proves G.

## Status: partial

### TEAM-A-R03-C14X-W14 — CONDITIONAL

Lemma W14 / Theorem X14 / typing / Prop G14. In every admissible packing at L<=V with exactly three tilts >1/64 and constant K,Lambda: there is a 2-cell hole set H; each occupied cell's core satisfies P-_kl<=p_kl<=P+_kl, Q-<=q<=Q+ (longest-path bounds of Fix + W1 + W2 chains, closed forms in C14X.md s1); vertical lines with c_g(x) guaranteed cores carry T chords in windows [j,j+V-c_g] with sum <= V-c_g; each fat interval A_i misses X4={c_g>=4} and lies in a live component (length >= sqrt2-gamma) meeting a hole band; same horizontally. G_2 is a dead component with margin exactly eps>=339/25000000 iff K={0,3} (x) or Lambda={0,3} (y). Lemma M: moving-hole token patterns = fixed tokens + <=2 cell-disjoint chains of one-step sliders + (2-#chains) fixed holes (190 orbits).

Domain: Admissible 17-packings in [0,L]^2, L<=V=11689/2500, interiors disjoint, boundary contact allowed, open chords, generic phases, exactly three tilts in (1/64,pi/4].

Replay: `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/c14-struct-decide/w14_struct.py (W14_STRUCT PASS); /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/c14-struct-decide/w14_patterns.py (W14_PATTERNS PASS)`

### TEAM-A-R03-C14X-CONST — CONDITIONAL

No admissible packing at L<=V with exactly three tilts >1/64 and constant missing multisets has its hole set, up to the 8 symmetries, in one of the 13 orbits {(0,0),(0,1)},{(0,0),(0,2)},{(0,0),(0,3)},{(0,0),(1,2)},{(0,0),(1,3)},{(0,0),(2,2)},{(0,0),(2,3)},{(0,0),(3,3)},{(0,1),(0,2)},{(0,1),(1,1)},{(0,1),(2,1)},{(0,1),(2,3)},{(0,1),(3,1)}. These are 78 of the 120 hole pairs and include the corner-diagonal central-G_2 branch. Certified by exact interval Farkas tiling of R14^X14 over tilt boxes, with sign-wise pigeonhole over labelled cells, checked by an independent verifier (VERIFY PASS, 0 failures). COMPUTED_RIGOROUS given the dependencies.

Domain: As W14 with constant K,Lambda; tilt parameter m=tan(t/2) in [1/128,41422/100000], both signs; C14's t_max>8.03 and t_mid>1.28 are not used.

Replay: `C14X_VERIFY_PROCS=6 /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/c14-struct-decide/c14x_verify.py (VERIFY PASS) ; /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/c14-struct-decide/c14x_summary.py`

### TEAM-A-R03-C14X-MOVE — CONDITIONAL

95 of the 190 moving-hole pattern orbits of Lemma M admit no admissible packing at L<=V with exactly three tilts >1/64 realising that pattern: 25 of the 80 one-chain orbits and 70 of the 110 two-chain orbits. 54 of them are excluded by single-square certificates alone. The list is closure_moving in certs/verify.json.

Domain: As CONST, with moving holes; relaxation keeps slider ranges (closures of bands).

Replay: `C14X_VERIFY_PROCS=6 /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/c14-struct-decide/c14x_verify.py (VERIFY PASS; closure_moving)`

### DECOUPLED-WEAKNESS — HEURISTIC

In orbit {(1,1),(2,2)}, two T squares at point tilts (42,44) and (44,44) deg in cell (1,2) are feasible in the decoupled LP relaxation (each T square sees the core anywhere in its box). They are infeasible in coupled mode, and the 8 coupled jobs of cells (1,2),(2,1) closed; 4 of them were verified in a scratch run. This is a float LP point test for the decoupled part, not a certificate.

Domain: Relaxation only (not packings)

### EPS-45 — HEURISTIC

Where G_2 is live next to a hole band (e.g. orbit {(0,1),(2,3)}), a 45 deg T square has point LP margin only 2e-6 to 5e-6 (binding rows: left and top m=2 poke windows forcing x+y=V up to eps). The margin persists in coupled mode. The single-square cells concerned are nevertheless certified at tiling depth 14; that certification is part of CONST.

Domain: Relaxation margins (float discovery)

## Remaining gap

Constant-hole orbits {(0,0),(1,1)}, {(0,1),(1,0)}, {(0,1),(1,2)}, {(0,1),(1,3)}, {(0,1),(2,2)}, {(0,1),(3,2)}, {(1,1),(1,2)} and {(1,1),(2,2)} (42 of 120 hole pairs) are open. Their decisive pairs, two T squares in an interior hole next to the other hole, exceeded the 20-minute (decoupled) and 40-minute (coupled) job limits. The decoupled relaxation is feasible for some pairs of {(1,1),(2,2)}, which coupled mode closes. Triples were not attempted. 95 of the 190 moving-hole pattern orbits are open, mostly because their pair jobs were not run before the deliberate stop. Everything is conditional on C14-TOK (candidate, not master-accepted) and needs a non-author audit of C14X.md. C14 is only the class with exactly three tilts > 1/64; G is untouched and E1 is outside the class.

## Adversary should attack

(1) The dependency on C14-TOK (e),(g) (fixed tokens under constant K,Lambda) and on (c),(d),(e) for Lemma M (C14X.md s6): the cell rules (i)-(iii) and the count giving #chains <= 2. (2) The typing lemma and the sub-labels (B3 and 'e j j''): exhaustiveness, and the claim that the next band is full and lies in X4. (3) The poke-window rows: the limit argument from X4 lines, the two-edge chord formula (needs p <= gamma*a*c < min(a,c)), and the side-normal identification. (4) Coupled rows: the W2 chain validity derived from box conditions only; the linked 'lc'/'hc' rows (the ordering of covering-core chords equals the window index m), which have no positive control. (5) Tilt enclosures: w unimodal with the sqrt2 enclosure, f decreasing, MMIN=1/128 < tan(1/128), MMAX>sqrt2-1 over-coverage. (6) The Farkas check in centred variables with interval coefficients (the direction of max|S_j| hw_j). (7) The F-domain pair logic and the sign-wise closure (C14X.md s4): single leaves partition the domain, and pair initial boxes are exact products. (8) Verifier independence: it re-derives everything, but it reads the producer's pattern list for a cross-check, and it was written by the same worker. (9) The id() cache incident: confirm that no pre-fix certificate survives (all were regenerated; the final verifier run passed).

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/REPORT.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/C14X.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/claim.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/claim_w14.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/claim_move.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/c14x_common.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/w14_struct.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/w14_struct.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/w14_patterns.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/w14_patterns.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/c14x_geom.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/c14x_tile.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/c14x_run.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/c14x_verify.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/c14x_controls.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/controls.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/c14x_summary.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/c14x_select.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/c14x_status.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/flt_lp.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/flt_model.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/certs/verify.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/certs/unverified_jobs.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/certs/ (singles/pairs/msingles/mpairs/cpairs summaries and verified .jsonl.gz certificates, 144 MB)
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/verify_final.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/verify_summary.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/verify_run_selected.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-struct-decide/run_*.log
