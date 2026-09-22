# Verification scope

Run `python3 verification/run_checks.py` with Python 3.10+ and no optimization.
Only the standard library is used; there are no downloads.

The runner verifies snapshot hashes, canonical claim links, and active prompt
files. In a temporary repository-shaped copy it regenerates twelve chord-core
and thirteen reflected-probe certificates, compares the generated JSON to the
committed files, and replays both using the separate Hutton/Lagrange kernel.
The second replay also performs 350 exact edge-intersection/chord sanity checks.
Temporary execution leaves committed evidence unchanged.

The runner additionally verifies the midpoint-probe package manifest and
regenerates/replays its four exact domains and three negative controls. This
brings the total to twenty-nine positive parameter certificates. Its new
geometric argument, like RP4, still requires independent analytic scrutiny.

It also validates both next-run task queues: unique IDs, revisions, concrete
inputs, immutable producer references, and audit assignments for all pending
master proof claims. This checks dispatch completeness, not receipt or completion
by a team. Only the team's committed intake records establish receipt.

The kernel was authored by an earlier independent auditor and copied unchanged
from the archived `r2_20260922/audit-typed-cell/my_kernel.py`. The new master
executed it for this theorem: that is independence of arithmetic implementation,
not an independent author's analytic audit of the new argument.

This fast check does **not** certify universal optimality, the geometry theorem,
Lean completion, the old unrestricted-bound computation, or every archived
script. The analytic proof audit is a separate mandatory task. A green GitHub
Action means exactly these replay and integrity checks passed.

Archived large certificate replays should be run as documented for the relevant
claim. Port host-specific scripts into a team run and report any change. Do not
download external mathematical sources or dependencies through a replay.
