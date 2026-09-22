# Independent adversarial audit: new master reflected-probe theorem

This prompt is for the existing spawner to assign. The master did not
spawn agents. Audit a concrete new proof; do not try to solve G in this
audit assignment, and do not assume the theorem is correct.

Read CHORD_CORE_THEOREM.tex in this directory. It is self-contained and
contains two theorems. The second, labelled thm:four, is the priority:
it claims to exclude packings with at most FOUR tilts above delta when
all tilts are at most beta, under explicit inequalities. Its claimed
instances include delta=1/64 rad, beta=8.28 deg, and delta=4 deg,
beta=8.20 deg. Thus it passes the previous m=3 bottleneck.

Independently reconstruct the argument before relying on the producer's
scripts. Attack these precise points:

1. The five-chain existence proof for arbitrary signed square rotations;
   with at most four T's, why all three interior chain members are T.
   The fourth T MAY be a chain endpoint. The proof must not silently use
   A endpoints when deriving the pinned centre intervals.
2. Long-chord intervals have lengths w-H(w^2-1) and w-R(w^2-1), where
   R=V-4H. Verify the endpoint bound V-1+max(0,e_H(w(delta)),e_R(w(beta)))
   for all A and T squares, including tilt zero and either orientation sign.
3. Four-probe coverage for ALL A long-chord intervals and ALL T fat-chord
   intervals. The spacing S is deliberately shorter than the full A-core.
   Check generic phases, strict/open endpoints, and the reflected lattice.
4. Pinning gives chords >=H on lines 1 and 2 and >R on line 3. Verify the
   full rational window, not only its reported width. Explain every strict
   inequality and every lower/upper enclosure direction.
5. With thirteen A's and a unique extra T, do the capacities (4,3,3,3)
   really force the extra square's >R chord to line 3? Does an extra >R
   chord on line 1 or 2 reduce that line's A capacity to 2? Multiple hits
   of an A square may not be silently assumed absent.
6. Under reflection and reversal of the SAME CHAIN, is the extra square
   the SAME labelled square? Do the same pinning bounds and a common generic
   phase exist? Does this genuinely force two chords of this same square
   at coordinates q3 and V-q3, separated by more than sqrt2?

Replay all thirteen reflected-grid certificates and, if practical, the
twelve earlier single-grid certificates with independent exact interval
arithmetic. Do not import the producer's certify functions. Existing
independent_replay.json uses a second kernel but was executed by the master;
it is not a substitute for your adversarial proof audit.

Useful negative controls: using S equal to the full A-core length fails
the T-visibility condition in row F1; delta=1/64, beta=8.29, H=1 and
delta=4.4, beta=8.20, H=1 fail the proposed sufficient criterion. Such
failure does not certify that a packing exists.

Return concrete verdicts and exact repairs/counterexamples. If sound,
identify exactly which domains are now excluded and why the unrestricted
bound 4.5625 is unchanged. If a step fails, isolate it with explicit
coordinates/inequalities rather than saying a missing lemma is routine.
Write your report into your own spawner-assigned audit directory, leaving
the master source and coordinator registry untouched until integration.

The source is a full English LaTeX article with all constants included.
No local TeX engine was found on the master's host; compile it on the
spawner's available TeX runtime if appropriate, and distinguish source
format repairs from mathematical objections.
