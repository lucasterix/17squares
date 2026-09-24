# gdef-audit — versioned correction v2 (GDEF-ENDPOINT-01)

Added by the Team B spawner on 2026-09-24 per queue task B-20260924-008 rev 4
("repair wording/log and add this boundary control in a versioned release"),
without a new worker. The original AUDIT.md, check_gdef.py and check_gdef.log at
`a656231` are kept byte-identical as evidence; this file supersedes one sentence.

## The false sentence (AUDIT.md and check_gdef.log at a656231)

"For t > 0 the chord has length >= 1 exactly when |v| < ell(w)/2."

The reverse implication with the strict endpoint is FALSE (master finding
GDEF-ENDPOINT-01, `research/master/watchdog-review-20260924-01/REPORT.md`):
with c = cos t, s = sin t, w = c + s, 0 < s < c, one has ell(w) = w - 2cs; at
v = ell(w)/2 = w/2 - cs, v - (c - s)/2 = s(1 - c) > 0, so the outer chord formula
applies and the chord length is (w/2 - v)/(cs) = 1, while |v| < ell(w)/2 is false.
Exact rational instance (h = tan(t/2) = 1/100, c = 9999/10001, s = 200/10001): the
chord is exactly 1 at the endpoint, below 1 just beyond it and above 1 just
before it. The original check [9] of check_gdef.py sampled i <= 19 and i = 21 and
never tested the endpoint.

## Corrected wording (verified by the non-author gdef-addenda-check)

"For t in (0, pi/4] the open chord has length >= 1 exactly when |v| <= ell(w)/2,
with length exactly 1 at |v| = ell(w)/2. For t = 0 this holds exactly when
|v| < 1/2. In all cases |v| < ell(w)/2 implies length >= 1 — the only direction
the master draft and Lemma 1 use."

Nothing downstream uses the false direction; the draft's sufficient implication
is intact.

## Boundary control

`teams/team-b/runs/20260924-05/gdef-addenda-check/check_addenda.py` (non-author,
own code) contains the exact endpoint control for h = 1/100 and ends with
`GDEF ADDENDA CHECKS PASS` (spawner replay 2026-09-24). The addenda check also
records GAC-BA-01 (a complete proof replacing the audit's BA sketch), GAC-Er-01
(chained BA sets need not be open; only genuine intersection counts) and the new
exact traps DC', WA, TC; all seven addenda S', BA, BJ, NE, LB, CAP, E_r are SOUND.
