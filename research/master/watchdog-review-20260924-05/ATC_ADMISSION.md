# Master admission: ATC geometry and its conditional line consequences

Producer and non-author audit read at immutable A commit
`1be0956d81204ec5c2e43305dadb2a8391a5b620`, directories
`teams/team-a/runs/20260924-08/interaction` and `xaudit-interaction`.
Their proof and audit are copied byte-for-byte under `inputs/` and hashed in
`INPUTS.json`. Credit: Team A interaction worker and its independent adversary.

## Exact admitted statement

Let finitely many closed unit squares have disjoint interiors in `[0,L]^2`.
Set `epsilon=1/64`, `s=3937/4000`. Let one square A have centre `(x0,y0)` and
signed angle `tau` with `|tau|<=epsilon`, modulo quarter-turn symmetry.
Its closed axis core of side s lies in the interior of A. On every vertical
line `x=t` with `|t-x0|<s/2`, its open interior chord is exactly

```
(y0+(t-x0)tan(tau)-1/(2cos(tau)),
 y0+(t-x0)tan(tau)+1/(2cos(tau))).
```

This chord has length `1/cos(tau)>=1`, contains the closed core chord, has
closure in `[0,L]`, and is disjoint from every other square's open chord on
that line. Its two endpoints vary affinely with t with slope `tan(tau)` of
absolute value at most `128/8191 < 1/63`. For horizontal lines the formula is

```
(x0-(t-y0)tan(tau)-1/(2cos(tau)),
 x0-(t-y0)tan(tau)+1/(2cos(tau))).
```

The minus sign in the horizontal slope explicitly incorporates audit note N1.
Boundary contacts are allowed; lines through core edges are not assumed.
No hypothesis on the total number of squares or exceptional angles is needed.

## Master proof

Cosine is positive and `cos(tau)>=1-epsilon^2/2`; also
`|sin(tau)|<=epsilon`. The support half-width of the closed core along either
normal of A is at most `s(1+epsilon)/2<1/2`, so the whole closed core is interior.
The horizontal projections of both near-horizontal edges cover the interval
centred at x0 of length `cos(tau)-|sin(tau)|`. Its length is at least
`8063/8192>s`; the difference is `3/1024000`.
Thus each strictly core-intersecting vertical line meets exactly those two
edges in their relative interiors. Eliminating the edge parameter gives the
displayed endpoints. Their distance is `sec(tau)`, and their derivative is
`tan(tau)`. The cosine and sine bounds give `|tan(tau)|<=128/8191<1/63`.
Container inclusion and disjointness follow from the respective square
interiors. Eliminating the parameter on the near-vertical edges instead
gives the horizontal formula and its opposite slope. This covers the entire
closed angle interval, including zero and the two endpoints.

## Admitted conditional consequences

**Anchored line intervals.** Suppose genuine known ranges for lower-left core
corners are `p in [P0,P1]`, `q in [Q0,Q1]`, with each range shorter than s.
For `P1<t<P0+s`, the chord closure contains
`G=[Q1,Q0+s]`, has length at least one, and lies inside `[0,L]` while its
interior misses all other open chords. Distinct token intervals have disjoint
interiors. This is ATC(a) for any valid ranges; an application still has to
prove those ranges. The C13 HOME Fix premise is not admitted by this lemma.

Let a closed free component be `[f,e]`, and order r token anchors in it as
`[g1,h1],...,[gr,hr]`, of positive lengths. A realizing chord interval cannot
cross an intervening open obstacle chord: its interior is connected and it
contains the nonempty interior of its anchor. It must therefore stay in that
free component. Overlapping anchor interiors already preclude a realization;
otherwise the disjoint realizing intervals follow the anchor order.
The first right endpoint is at least `max(f+1,h1)=B+1`, where
`B=max(f,h1-1)`. Induction puts the last right endpoint at least `B+r`, and
the last left endpoint at least `B+r-1`. Necessarily
`B+r<=e` and `B+r-1<=gr`. This proof needs only interval length at least one,
not equality. Referring to B as a lower bound for the first left endpoint
would require first trimming to a unit interval; our proof uses the valid
right-endpoint bound directly. It proves the certificate inequalities, not that checking just
one run is a sufficient feasibility test.

**Probe anchors.** An actual generic probe in a core is an anchor for the
corresponding chord. The chord may be trimmed to a unit interval containing
that probe when a unit interval is desired. This does not say that a rotated
square's full chord has length exactly one. The phase/core occupancy premise
must be established by the consumer; no global hole classification is assumed.

**TS2.** Let two vertical lines t,t' meet the same open core. If an obstacle
chord on t has a point below the core's upper endpoint, connectedness and
chord disjointness place its entire chord below A's chord. Similarly an
obstacle chord on t' with a point above the core's lower endpoint lies above
A's chord. Subtracting the forced endpoints gives

```
inf(upper obstacle at t') - sup(lower obstacle at t)
    >= sec(tau) + (t'-t)tan(tau)
    >= 1 - |t'-t|/63.
```

The horizontal counterpart uses the opposite affine slope and the same
absolute lower bound. Nonempty obstacle chords and the stated ordering
hypotheses are required. Nothing is inferred from arbitrary labelled obstacles.

## Checks and scope of admission

The master read the complete producer proof, the non-author rederivation and
notes N1--N5, and rederived the admitted statements above. The unmodified
non-author `xa_lemma.py` and `xa_cuts.py` were replayed in an isolated copy:
the numerical facts/controls and all 24 anchored counting certificates pass.
The finite control grids are sanity checks, not the proof of these lemmas.

Admit **ATC** as this reusable necessary geometry and these conditional line
consequences. It closes no angle class or scalar-bound gap by itself.
The full tilt-point box searches, pilot interval extension and C13 Fix premise
are separate claims. The si20 applications overlap accepted exclusions;
the si12 tilt-point claim has a complete delivered non-author computation but
has not been fully replayed/integrated by master in this checkpoint.
The new cross-model comparison in `CROSS_COMPARISON.md` is master-authored and
still awaits a non-author audit; it is not silently included in this admission.
