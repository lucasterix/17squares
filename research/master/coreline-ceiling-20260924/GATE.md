# One bounded exact-witness experiment

Choose rational orientations from E1V. Minimize the container for the specified
whole-core-bar relaxation, individual full-square containment, all exceptional
square pairs, and the accepted S1/S2 necessary inequalities. One reference-valid
linear separation is selected per disjunction solely to discover a witness.
This is not exhaustive branch selection or a packing optimization.

Run one LP (35 variables), at most 60 wall seconds. If its rationalized witness
lies below 4.6755, replay every original disjunction exactly without trusting the
selected LP branches. Check the admitted scalar width/rank inequalities too.
Otherwise report no gain and stop, with no iterative numerical campaign.

Purpose: a below-U model witness would cap this precisely specified relaxation
as a route to proving U, unlike the existing witness at V>U. It would not cap
all chord methods, all anchored constraints, or prove a better actual packing.
Author candidate only, independent adversarial audit required.
