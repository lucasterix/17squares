# SOURCES — worker `thresh` (B-20260924-007 rev 1), access date 2026-09-24

Policy: `WORKER_RULES_ADDENDUM_rev7.md` (public primary sources allowed; nothing downloaded,
cloned or executed; all external reading via WebFetch of the pinned URLs below; short
paraphrase only). Evidence levels are kept separate: *public release* / *external review* /
*our partial reading* / *our replay* (none of the external computations was replayed here).

| id | authors | title / object | pinned URL | depth of our reading |
|---|---|---|---|---|
| K17 | Kleddamag project, "with substantial work by OpenAI Codex"; upstream credit in its ATTRIBUTION.md | *Seventeen unit squares: a certified lower bound* (release v1.0.0) | https://github.com/Kleddamag/17-squares-certified-bound/tree/a499e2c739ce7853fa04c8bcdc85caf1c2b01b37 | README, PROOF.md, VERIFICATION.md, ATTRIBUTION.md read (via WebFetch summaries at the pinned commit); `verify.py` (orchestrator) and the catalogue-row / rotated-domain part of `exact_mixed.py` inspected as code; `integer_sweep.py`, `replay_*`, `independent_controls.py` NOT inspected; certificate NOT downloaded; nothing replayed. |
| K11 | Kleddamag project, with Codex; based on J. Levy T-026 and Guzhou R038 | *Eleven unit squares: a certified lower bound* (v1.0.2) | https://github.com/Kleddamag/11-squares-certified-bound/tree/6a733f339395c3514f2ab63d8c4aa64cf63c0b5a | README and PROOF.md read (summaries); code and certificate not inspected; nothing replayed. |
| R17 | Joshua Levy squares project | Review of Kleddamag n17 certificate 461300/99853 | https://github.com/jlevy/squares/blob/840bedba5330e2823bf6e7837d098404704d7035/docs/project/reviews/review-2026-09-21-n17-kleddamag-461300-99853.md | review text read (summary): full replay reported by the reviewer, verdict V4/C3 (single method, two implementations), non-blocking findings F1-F6. |
| R11 | Joshua Levy squares project | Mathematical review of the Kleddamag n11 certificate | https://github.com/jlevy/squares/blob/840bedba5330e2823bf6e7837d098404704d7035/docs/project/reviews/review-2026-09-22-kleddamag-n11-mathematics.md | review text read (summary): threshold capacities incl. 2-of-5 = 2, strict-core boundary argument, attainment. |
| JL | Joshua Levy | *squares* project README (ladder T-018, T-026, T-032; V/C evidence levels) | https://github.com/jlevy/squares/tree/840bedba5330e2823bf6e7837d098404704d7035 | README only (summary). Lineage credit: weighted fractional unavoidable sets, threshold atoms (T-026), parent-core restrictions (T-032: s_17 >= 4.61304613 on that ladder). |
| M-LR | Team B master | literature review 2026-09-24: TEAM_B_NEXT.md, REPORT.md, METHODS.md section 1, SOURCES.json | `git show origin/main:research/master/literature-review-20260924/...` (master `c5e9ba0`, input `ed0775d`) | full text read. |
| WP147 | Team B worker `wpoint` | WP147_PROOF_v2.tex, wp_verify_v2.py, certificate WP_L1176_256.txt, discovery/lp2.js | `teams/team-b/runs/20260922-01/wpoint/` (committed 65d74da) | full proof and verifier read; verifier kernel reused (see below); certificate replayed through our new verifier. |

## What each source implements (map to THRESHOLD_LEMMA.tex)

**Counting lemma (our Theorem 1).** K17/K11 state the budget floor(m/k)·w for a k-of-m
feature over pairwise disjoint closed cores, and use 2-of-3 (K17; capacity 1) and
2-of-3, 2-of-5 (capacity TWO), 3-of-5 (capacity 1) (K11). R11 checks that the 2-of-5
capacity two is used both in the proof and in the budget code, and verifies the
inclusion-exclusion coefficients of the threshold indicators. Our re-derivation (Theorem 1)
is the same pigeonhole argument; we add nothing to it except explicit quantifiers.
The observation that a k-of-m feature with 2k > m is the clique inequality of the family
{cores containing >= k members} of the disjointness graph (Remark 2) is ours as phrasing
only; it is the standard clique/odd-cycle view of fractional packing LPs.

**Strict cores.** K17: each parent of side A = 99853/100000 in the container of side
L = 4613/1000 receives a concentric closed core of side B at a FIXED catalogue orientation t
for all parent half-angles u in a catalogue interval [a,b]. Code (exact_mixed.py, catalogue
loop) checks, at both interval endpoints, cos(t-u) > 0 and cos(t-u) >= |sin(t-u)| and
A - B·max(cos(t-u)+|sin(t-u)|) > 0 ("core not strict" otherwise); endpoint evaluation is
valid because cos d + |sin d| is increasing in |d| on [0, pi/4] and d ranges over an interval.
Our cores instead share the parent's orientation (Q = c + R_theta[-h,h]^2, h < 1/2), so
Q is inside int P for every pose without a catalogue; the price is that our charge depends on
the angle, which the box tree handles.

**All centres and angles.** K17 partitions the half-angle range [0, sqrt2-1] into 7,853
exact rational intervals; for each, the legal-centre square [r, L-r]^2 with
r = A·min(f(a), f(b))/2 (f = cos+sin, concave, so the endpoint minimum is valid and gives a
superset of the legal centres) is rotated into the core frame; capture regions of sites are
closed axis-parallel rectangles of half-width B/2 in that frame; the charge (points, and
2-of-3 via the Boolean identity ij+ik+jk-2ijk) is minimised exactly over the arrangement
cells by a slab sweep with range-minimum queries (Python and a JavaScript adaptation of
Guzhou's R038 geometry; ~1.24e8 slabs, ~1.64e12 reachable open cells per VERIFICATION.md).
Closed rectangles make the charge upper semicontinuous, so the minimum over open cells is the
minimum over the domain (R11 discusses this boundary argument). We do NOT reuse this
algorithm: our verifier is a 3-parameter exact box tree (centre x, centre y, half-angle tau),
the kernel of WP147, generalised to threshold features. R17 notes that K17's two checkers
are one method; a box-tree branch-and-bound is the kind of different decision procedure it
names as missing. We have NOT run our verifier on K17's certificate (would need a download
approval; Team A owns EXT461 admission).

**Rescaling and attainment.** K17/K11: exclusion of 17 (11) parents of side A in side L,
rescale to s > L/A, strictness by compactness of the bounded pose space and closedness of
containment and interior-disjointness. We use unit parents directly (no rescaling needed)
and give the compactness proof in full (Lemma 3).

**Numbers quoted (for context only, not used by us).** K17: 1,134 point orbits (8,988 sites),
852 positive orbits (6,744 sites), 253 two-of-three orbits (2,008 triples); point budget
14.640116080, 2-of-3 budget 2.358311276, M = 16.998427356, minimum core charge
1.000020517, 17·1.000020517 = 17.000348789 > M. K11: 66 point orbits (budget 2.247714156),
284 threshold features (budget 8.752765788), M = 10.999479944, 11·0.999962528 > M.

**Credit.** The threshold-charging method, strict parent cores and the attainment step are
due to the cited lineage (Levy squares project; Guzhou/N17 R038; Mira-acc/17squares for
parent-angle catalogues and the foundation of weighted 2-of-3 charges; Kleddamag releases),
as stated in K17's ATTRIBUTION.md. Team B claims no discovery of the method. Our
contribution in this pilot is limited to: an independent exact box-tree verifier for mixed
charges on same-orientation strict cores, an identical-domain comparison against Team B's
point-weight pipeline, and whatever exact certificate/obstruction is reported in
THRESHOLD_LEMMA.tex.

## Not used
Stromquist, Bentz, Nagamochi, packing-graph and nesting sources from M-LR SOURCES.json were
not read for this task. No other external source was consulted.

## Status notes added on relaunch 3 (2026-09-24, queue revision 9)
- The master now ACCEPTS 461300/99853 < s_17 (EXT461, K17); its decimal value is 4.619791... .
  Our pilot side 1180/256 = 4.609375 and the probe 1184/256 = 4.625 are method comparisons only.
- Team B internal reference used in the pilot write-up: the `wpoint` point-only candidate
  certificate at 1178/256 (`teams/team-b/runs/20260922-01/wpoint/wp_results_lower.tex`), which is
  NOT master-accepted (only WP147 = 1176/256 is).
- No further external source was read on relaunch 3; nothing was downloaded or executed.
