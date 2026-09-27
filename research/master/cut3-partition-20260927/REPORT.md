# RR-20260927-126: one CUT3 partition and the remaining evidence boundary

27 September 2026. Baseline 7043b16e103353d31615cc334394f550921f3b90.
No new released Team A/B delivery. This completes the named bounded next
step in CUT3-COVERAGE-INTEGRATION. **Absicherung / technical reconciliation
only.** P0/P2/P8; O4. No packing class, geometric leaf or global bound is
newly admitted. The interval 23099/5000 < s17 <= U is unchanged.

## Original evidence read

Producer and independent audit at
64473d66b6b5ccd0f0995e8fc90182e3c5beded7 refer to the old round-2
collection at cff8876fbd67862d0ec15985aa9881faf0eb2a80. The master read
the producer RESULT, full independent REPORT, F0 scope repair, and the
complete independent `aud_domain.py` source. Earlier RR-015 already checked
all 1017 recorded angle points against the open summaries; that batch was
not repeated. Nothing here reads live `work4` or reruns SI20.

The strongest reported no-gain assertion concerns only the pinned keyed
certificate collection, not current research, all possible inequalities or
all certificates. The points are uncovered **angle points**, not proved
feasible geometric/LP configurations and not actual packings. Later SI4
certificates and new closure rules lie outside its scope. The F0 repair also
matters: V-level points must not be tested against pair jobs that V does not
use. The present check uses C/U assignments only for this pair.

## Selected job and fresh exact result

`pairs_12_0001-0B02_mp` is relevant because the cut removes some of its
listed open boxes while leaving uncovered C/U points. Its 1,502,601-byte
original compressed certificate was read from the existing Team A clone and
matched to the immutable manifest SHA256
`c87202135cd4a5b2a4a0b2a0e39545ffdc8a082c7b49715024916f03dd4f7196`.
The manifest marks this incomplete job `load_bearing=false`. We do not
reinterpret it as a complete exclusion.

The previously acquired pair/single summary bytes still match the release
manifest. The master parsed the certificate's root boxes and obtained:

- 2166 certificate-file roots and 1807 remaining open-list roots;
- 16 initial boxes, exactly the 8 x 2 product of the two signed single
  open lists;
- all 3973 roots contained in exactly one initial box;
- all roots pairwise interior-disjoint, checked with an exact rational
  sweep, allowing boundary contact;
- exact area equality separately inside every initial box.

These conditions prove that the combined closed angle boxes cover exactly
the initial domain. Containment and disjoint interiors give an almost-everywhere
partition by the area equalities. A missing interior point would leave an
open neighbourhood of positive area outside the finite closed union, a
contradiction. Taking closures also covers every initial-box boundary.
This is an **angle-root partition**, not a proof of the inequalities at
the 370,563 reported Farkas leaves. No leaf arithmetic was executed.

Three L2 signed classes produce six token-matching C/U assignments, with
two distinct projected points. All complete three-coordinate points lie
strictly inside the actual cut inequalities. Every projection is strictly
inside an open-list root and outside every closed certificate-file root.
The projections are

    (1237941/12800000, 162024051/409600000),
    (339761360243/6710886400000, 162674303/409600000).

Thus this particular certificate cannot remove those projections, even if
all of its reported certified trees were valid. The selected job's cut
classification is also reproduced: 484 removed, 22 reduced, 1301 unchanged
open boxes, with retained area
22903064242636736007/687194767360000000000. There is no new class closure.

## Why area bookkeeping is not by itself a tiling audit

The delivered `aud_domain.py` checks initial-box disjointness, open-box
containment, the initial F-product and a total area sum. Its source does
not check containment of every certificate root, nor disjointness of all
certificate/open roots. Its output must not be described as a complete
partition proof on its own. This is not a discovered failure of the actual
selected partition: the stronger fresh check above passes.

For example, inside [0,1]^2 the two distinct rectangles
[0,2/3] x [0,1] and [1/3,2/3] x [0,1] have total area one but overlap
and miss the right-hand third. The new sweep rejects this equal-area
control and accepts two rectangles meeting only along their common boundary.
Its exact invariant is that active y intervals are interior-disjoint;
when a rectangle starts, only its ordered neighbours can overlap it, and
rectangles ending at that x are removed first.

The historical full no-gain assertion does **not** require proving all
geometric inequalities or even a complete tiling: direct avoidance of every
relevant certificate root, plus cut membership and exhaustive keyed-job
enumeration, suffices under that explicitly restricted closure rule.
Full geometric/coupled-row admission is a separate, stronger task. The
remaining CUT3 scope should therefore not be coupled automatically to a
full C14 replay.

## Relevance decision and exact continuation

The old cut-comparison experiment remains closed. This one-job check fills
a precise outstanding evidence step, but extending it automatically job by
job would add no new angle cut or packing exclusion. Defer further admission
of the historical full no-gain statement unless a named current consumer
needs it or new evidence challenges it. In particular, do not deepen the
old 149 trimmed boxes or restart the adopted/stopped workers.

If the historical statement is needed, the next required scope is the
remaining keyed closed-root avoidance, keeping C/U versus V usage and all
token assignments explicit. The immutable reported inventory has 141
certificate files, 80,066 roots and 215,192,341 compressed bytes; this review
checked one of those files and 2166 roots. That inventory is metadata, not
a new full source-byte or avoidance check. A complete attempt requires a
separate numerical time/I/O budget. Its direct no-gain proof should use
root avoidance and exhaustive enumeration, without unnecessary geometric
leaf replay. Any *geometric exclusion* still needs its full independent
analytic, arithmetic and coverage chain.

A013 stays closed with a citation update. A030/A031/B016 retain their
inputs, revisions and caps; new many-tilt information takes priority. SI4's
separate provenance/P8 gate is unchanged. Full C14, k7 and OPT remain open.

Reproduce only this named check with `check_partition.py --team-a PATH`.
The predeclared limits are one process, 30 CPU seconds and 45 elapsed seconds;
the run finished in under one second. RESULT.json preserves its exact
output, source pins and hashes. No archive download or large campaign ran.

**Einordnung:** Eine einzelne alte Winkelzerlegung und die zugehoerigen
nicht abgedeckten Punkte sind jetzt exakt nachgeprueft. Das staerkt die
Belegkette, verbessert aber keine Schranke. Weitere historische Pruefungen
werden an einen konkreten aktuellen Nutzen gebunden.
