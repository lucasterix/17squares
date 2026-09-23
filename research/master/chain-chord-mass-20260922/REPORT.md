# Uniform-width exclusion: every packing below V has a tilt above 9 degrees

- Producer: master, researched from baseline `e2db457dbaad2fecb1b825575f89ecf2e3669656`.
- Family: adaptive four-line chord mass with labelled five-chain surplus.
- Status: **standalone proof written, exact arithmetic replayed; independent
  analytic audit pending**. No unrestricted side-length lower bound changes.

## Exact statement

At V=11689/2500, no admissible packing of seventeen unit squares in side L<=V
can have all horizontal/vertical widths <=W=2289/2000.
Consequently **every such packing has an unsigned tilt strictly greater than
9 degrees**, with no restriction on the number of larger tilts, orientation
signs, contacts or symmetry.

The stronger exact endpoint is the unique angle in [0,pi/4] with
cos(t)+sin(t)=2289/2000. The displayed 9-degree consequence is safely below it.
The angle comparison is algebraic: w(9 degrees)^2=(3+sqrt(5))/4; the article
proves this identity and compares the radicals by positive rational squaring.
No floating-point or transcendental enclosure is needed for the proof.

## Why this is stronger than the planned saturation study

The saturation investigation exposed a stronger invariant: sum actual chord
lengths across four nonuniform probe lines, instead of counting only chords
above a threshold. Every square of width <=W contributes total chord mass >=1
when the first/last probes obey both wall bounds and consecutive gaps are small.
If a square's unit-chord window misses the probes, its two neighbouring chord
lengths sum to at least 2(w-gap)/(w^2-1), which exceeds one under the gap bound.

A five-chain supplies three fixed interior squares. The chain cost forces each
of their widths into [w0,W], with w0=1/(V-2-2/W)>1. This additional lower bound
allows a common linear-in-offset chord lower profile. Place the middle probes
at actual adjacent centre midpoints. The six designated chord offsets then sum
exactly to V-2q: the unknown centre gaps cancel. The three pinned squares
contribute at least

    B = 5896142/1239521 > (4V-14) + 1/20.

The other fourteen squares contribute at least fourteen, so their total exceeds
4V, while four container sections can hold at most 4V. This is the contradiction.
No reflected extra-square identity, saturation hypothesis, A/T count or
independent choice of another chain is used.

## Verification actually performed

From the repository root:

    python3 research/master/chain-chord-mass-20260922/certify.py
    python3 research/master/chain-chord-mass-20260922/replay.py

The first script checks the exact rational certificate. The second imports no
producer code or old chord/trigonometric kernel, checks denominator-cleared
inequalities, and directly intersects rationally rotated square edges with
probe lines. It passes 2,960 line-mass cases and 240 pinned-profile cases,
including support and plateau boundaries. These finite cases are sanity checks;
the written proof supplies continuum coverage.

Four invalid parameter choices are rejected. Two additional geometric controls
show why the maximum-gap bound and pinned-width lower bound are essential.
In particular an axis-parallel square has chord zero at the certified offset
D>1/2, whereas the pinned lower profile would give a positive number there.
That profile must never be applied to the fourteen unpinned squares.

Both programs were run by master. Independent analytic audit remains pending.
The English LaTeX file is standalone with all rational constants and elementary
proofs. Source structure is checked; no local TeX engine is available, so a
successful compilation is not claimed. Final Lean verification is unresolved.

## Consequence for team routing

If accepted, this exclusion covers the entire all-tilts<=9-degree domain and
therefore contains every numerical RP3/RP4/MP6/MP7 domain currently published.
Do not claim those domains already accepted by implication while this proof is
pending. Do not interrupt existing independent audits. At the next run, prioritize
an adversarial audit of this stronger statement. Older pending audits remain
fallbacks or sources of reusable independently checked lemmas, not mandatory
repeat computations of a domain now covered conditionally.

Team B must preserve its independent global and larger-angle routes. Extending
small-angle decimals alone will not resolve G. Its next-run task should update
the exact conditional coverage ledger and identify what information an arbitrary
configuration with at least one tilt above 9 degrees still evades.
