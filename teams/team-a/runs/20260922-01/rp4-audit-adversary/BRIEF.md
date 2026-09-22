# Brief — rp4-audit-adversary (family A-RP, adversary: constructive attack)

Role: try to BREAK `thm:four` (and `thm:main`) by construction, and expose every
hidden hypothesis. You did not author them. Do not import the producer's
scripts; you may read everything in
`research/master/reflected-probes-20260922/` (producer commit c91f22d4).

## Tasks

(a) Formalize the proof's abstraction exactly: on `[0, V]`, thirteen A-intervals
of length `>= S` with left endpoints in `[0, V-1+E]`, four T-intervals of
length `>= S` likewise, three pinned T centres in `[P_k^-, P_k^+]`
(eq:pins), lines `q_j = c + jS` with `c` in `W`, capacity rules (`>= H` A-chords,
`> R` T-chords, disjoint open chords of total length `< V`... state exactly).
Search exactly over rational data and by analysis for configurations that
satisfy every LOCAL constraint the proof uses but violate a step's conclusion.
If none exists, quantify the slack of every step (how much capacity is used,
how far `W` is from empty, how far `2 q_3 - V` is from `sqrt2`).

(b) The identity of `Q*` under reflection: build explicit rational coordinates
for a chain `A T T T T` at row F1 parameters with `Q*` at position 5 near the
right wall, and a chain `T T T T A` with `Q*` at position 1; follow the proof
in both grids; confirm the two forced lines. Check whether a packing could
contain two different five-chains with different interior members, and show
that "reverse the same chain" is legitimate while "choose a new chain after
reflection" would not be.

(c) Covering lemma edge cases with exact rationals: intervals of length exactly
`S` with an endpoint on a lattice point (non-generic), left endpoint exactly
`V-1+E`, `c` at the window boundary; confirm genericity removes only finitely
many `c` and that `W` is open and nonempty in every row.

(d) A genuine packing-side attack at a boundary row (F13: `delta = 4.7 deg`,
`beta = 7.76 deg`, and F1): try to place thirteen near-axis squares and four
tilted squares in `[0, V]^2` with disjoint interiors; you will presumably fail;
report the best exact near-miss (rational data, exact overlap measure) and
WHICH theorem step kills it. This tells us whether the mechanism is tight and
what `m >= 5` would need.

(e) Statement hygiene: list every hypothesis used in the proofs of `thm:main`
and `thm:four` against the displayed hypotheses (compare with FF1's
`sigma >= bmin` omission found by `xaudit-family-F`). Each used-but-unlisted
hypothesis is REPAIRABLE with an exact repair.

Negative control: E1 (`archive/legacy_workspace/candidate_data.json`) is an
actual packing at `U < V`; make sure nothing you conclude excludes it.

## Deliverables (in this directory only)

`REPORT.md` with verdicts and exact repairs, `abstract_config_search.py` +
`.json`, `chain_examples.py` + `.json`, `near_miss.json` + checker,
`hypotheses_used.md`. Final reply: the structured object requested by the
spawner.
