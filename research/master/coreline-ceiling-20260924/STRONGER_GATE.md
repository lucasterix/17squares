# A separate, strictly stronger model test

The first witness FAILS the all-chord-on-every-core-line model, by an exact
interior point. Do not call that model capped. The following one-shot test
adds full-square separation for all pairs except (3,15) and (7,15), the exact
corner-hidden conflicts of SAC17. All original bar, S1/S2, wall and rank rows
remain. At fixed rational E1V frames this is a different, stronger linear
model; it is not a budget increase or another seed for the first experiment.

One LP, at most 50 solver seconds and 60 wall seconds. If no below-4.6755
candidate is found, STOP with no numerical retry. If one is found, certify
an exact rational witness and test every full-overlap polygon against EVERY
near-core strip, retaining strict margins. Only an exact PASS allows a
stronger all-chord ceiling candidate. Otherwise keep the weaker result and
record the uncovered stronger model, with no further LPs in this gate.
