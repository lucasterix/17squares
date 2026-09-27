# P8 decision: one fresh, finite four-bin WB95 admission run

27 September 2026. Baseline e2f480b595e70662bd62b0c1d80aaa1049f5c091.
This is the explicit master P8 decision required by RR128. It authorizes
only the target below. It does not restart Team A/B or authorize all RDZB.

Target: certify I_W(Q)>=447/500 for every centre and unsigned tilt in
[0,19/2] degrees for the fixed rational WB density, sha256
3b9cc85e16a6a7cca4ceacb30b3024498ba76deffc57cad2e99d81d891fa3e86.
Use the four closed bins [0,6],[6,8],[8,9],[9,19/2], with 512 exact roots
each, covering the D4/period-reduced position domain and rational outward
half-angle intervals. All contacts and shared root/bin boundaries stay
included. The source exact kernel/inner-square/cover argument was read
in RR128; original non-author analytic audit A5 is inherited. RR127 admits
the zone/consumer implication. There is no missing theorem-strength bridge
for this restricted target once the four bin bounds are executed correctly.

If complete, the admitted analytic zone theorem yields
9*(1-447/500)=477/500<1: no packing at L<=V can have all tilts<=9.5 degrees.
This would strengthen the presently admitted pure angle restriction CM9.
It would not change the scalar lower bound, close k=7, or settle OPT;
all configurations with a larger tilt remain outside this target. The
all-9.5-degree ambient vector passes the named scalar screens (RR127),
without any claim that it is a packing satisfying all geometric conditions.

Cost basis: original independent report totals 96371 leaves for these four
bins, not 600547 for full RDZB. Historical run_P2 completion times suggest
roughly 440 elapsed seconds for the four jobs on its then-current host;
these are descriptive, not a guaranteed runtime or new calibration. The
full exact mechanism, both low-angle and expensive [9,9.5] bin, are included;
no extrapolation from a single easy root is used to claim coverage.

Budget: ONE process, at most 900 CPU seconds and 1080 elapsed seconds for
geometry and validation combined, at most 2048 root calls, with each call
limited by the original 3000000-node guard. The external CPU/alarm limits
are authoritative because the old internal guards are not strict timers.
No second attempt, automatic resumption, parallel worker, original archive
sweep, network download or solver. A timeout is incomplete, not exclusion.

Execution contract: bind code and weight bytes before execution; compile
the exact code snapshots in memory, validate the loaded density and hash;
use certify_chunk only with fresh roots. Never use the unbound checkpoint,
resume driver, existing output records, or legacy shell acceptance. The
output directory must not exist initially. Preserve every completed root
with exact root geometry and full result; reject any non-PASS/empty/low-worst
result. Final acceptance requires exactly the complete ordered 2048-root
list, unchanged input hashes, complete four-bin boundaries and explicit
fresh execution success. Modified-byte rejection is tested before running.

Stop: first genuine failed root, explicit time/CPU cap, input mismatch or
coverage/contract error. Retain output prefix and exact next root. An
incomplete result requires a new relevance/resource decision; no repeating
small jobs because a heartbeat fires. Reports and claims remain candidates
until final master reconciliation of every prerequisite and result.
