export const meta = {
  name: 'phase2-s8-kleddamag',
  description: '17squares Phase 2, S8: independent exact re-check of Kleddamag v1.1.0 (s17 > 4.640020) with own code, plus a frozen-weight charge engine for S2 (d)',
  phases: [
    { title: 'S8', detail: 'one agent: independent replay, negative controls, charge engine, frozen-weight deficit at L = U' },
  ],
}

const WS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
const PH1 = WS + '/phase1'
const PH2 = WS + '/phase2'
const KD = PH2 + '/external/kleddamag-v1.1.0'

const CTX = `
PROBLEM. Pack 17 closed unit squares (arbitrary rotations, pairwise disjoint interiors, boundary contact allowed) into [0,L]^2; s17 = min L. Best known packing: Bidwell's E1 at U = 4.675530093604550951634... (degree 18; exact data ${PH1}/shared/e1_exact.json). Front (verified 26 Sep 2026, see ${PH2}/PLAN.md section 0a): Kleddamag v1.1.0 CLAIMS s17 > 232001/50000 = 4.640020 (released 26 Sep 2026 06:48 UTC, commit 13821dd, MIT licence; the authors replayed it with two implementations, no third party has); Guzhou R052 4.62002/4.62003. Other basins (FLOAT): Burns 4.677648 (11 axis + 6 at about 39.63 deg), L3 4.678575, M2 4.678926, Cantrell 4.680125, S007 4.681690, cross family 4 + 1/sqrt2.
Status labels (mandatory on every claim): BEWIESEN (complete human proof written out), VERIFIZIERT-EXAKT (exact/interval computation re-checked by separate code with integer counts, exit codes and negative controls), FLOAT (numerical evidence; never a bound), VERMUTUNG, WIDERLEGT, OFFEN.

RULES (mandatory).
1. Work only in your persistent directory (given in your task; create it if missing). NEVER write to /private/tmp or /tmp. ${PH1}, ${KD} and the repo /Users/lucas/Documents/ChatGPT/maths/17squares are READ-ONLY for you (copy what you need into your dir). Store every certificate, witness and data product with a SHA-256 hash in <yourdir>/MANIFEST.json.
2. Python: ${PH1}/venv/bin/python (numpy, scipy, mpmath, sympy, python-flint 0.9 (fmpq, fmpz, arb), gmpy2, numba, highspy). Do not modify that venv; if you need more packages, create your own venv under your dir. node: /opt/homebrew/bin/node; also clang++, cargo. Before launching anything heavy: export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2. At most ONE heavy process of yours at a time: the machine has 10 cores, 4 other agents and a 9-process background search (nice 10) run concurrently. Record the CPU time of every heavy run in STATE.md; your CPU budget is a hard cap.
3. NEVER block more than 8 minutes: every wait or poll loop must have its own timeout <= 480 s, after which you make another tool call. Never end a Bash call by waiting on a background notification. Long jobs: nohup + log file + poll.
4. Maintain <yourdir>/STATE.md (done, key numbers with labels, files, CPU used, next step) and update it after every substantive step. If STATE.md already exists when you start, you are a RESTARTED attempt: read it and continue instead of redoing work.
5. Label EVERY claim. Exact claims need a separate checker (different code path), integer counts, exit codes and negative controls (a tampered certificate must be rejected).
6. Wall-clock budget: run date at your start and track it; stop launching new computations when 75% of it is used, and deliver your structured answer within it even if parts are unfinished (say precisely what is unfinished and where the files are).
7. ALERT: if anything you compute is a float-feasible packing of 17 unit squares with side < U - 1e-9, immediately write ${PH2}/ALERT_CANDIDATE_BELOW_U.md, stop and make it the first line of your summary. If the Kleddamag certificate FAILS your check in a way you cannot attribute to your own code, say so prominently and give the exact failing interval, rule and values.
8. Do not touch the background campaign (processes running phase1/C/code/worker.py; files under ${PH1}/C/): never kill it, never create ${PH1}/C/STOP.
9. Do not spawn subagents or workflows. No web access is needed or allowed for this task.
10. Your final answer is the structured object (schema). Before returning it, also write it as <yourdir>/RESULT.md.
`

const SCHEMA = {
  type: 'object',
  properties: {
    label: { type: 'string' },
    dir: { type: 'string' },
    milestones: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, reached: { type: 'boolean' }, detail: { type: 'string' } }, required: ['name', 'reached', 'detail'] } },
    claims: { type: 'array', items: { type: 'object', properties: { claim: { type: 'string' }, status: { type: 'string', enum: ['BEWIESEN', 'VERIFIZIERT-EXAKT', 'FLOAT', 'VERMUTUNG', 'WIDERLEGT', 'OFFEN'] }, evidence: { type: 'string' }, files: { type: 'array', items: { type: 'string' } } }, required: ['claim', 'status', 'evidence'] } },
    key_numbers: { type: 'array', items: { type: 'string' } },
    corrections_to_prior_work: { type: 'array', items: { type: 'string' } },
    open_issues: { type: 'array', items: { type: 'string' } },
    next_steps: { type: 'array', items: { type: 'string' } },
    cpu_hours_used: { type: 'number' },
    gate_report: { type: 'string', description: 'the gate numbers requested in the task, first, compact' },
    summary: { type: 'string', description: '250-600 words' },
  },
  required: ['label', 'dir', 'milestones', 'claims', 'open_issues', 'cpu_hours_used', 'gate_report', 'summary'],
}

const T_S8 = `YOUR TASK (label p2-s8-kleddamag; dir ${PH2}/S8/s8-kleddamag; wall-clock 180 min; CPU cap 3 CPU-h). Plan item S8 (PLAN.md v2.1): an INDEPENDENT exact re-check of Kleddamag's v1.1.0 certificate for s17 > 232001/50000 = 4.640020, and a frozen-weight charge engine for the S2 (d) static charge table.
DATA (approved by the user; MIT licence, attribution required in every derived file): ${KD}/ (PROVENANCE.md lists every file with SHA-256). bounds/4.640020/README.md, METHOD.md and PROOF.md describe the mathematics; certificate.json is the certificate (keys L, A, coordinate_denominator, weight_denominator, point_orbits (1116), threshold_orbits (546), budget_units, minimum_units, entries (2048)); evidence/*.json hold the authors' receipts (per-interval minima, cell counts, timings; their full replays took 2-7 minutes). Verify the certificate SHA-256 5f4f0988acc23b738bdf29ee855b9827cda10fce0e12a7b3a78e6923cc5f8dda before use. You may READ their .py/.js sources only to understand data formats and conventions. You must NOT execute, import or copy their code: write your own implementation from the mathematics (independence is the whole point).
DELIVERABLES
(1) BUDGET. Reconstruct M independently from certificate.json: sites and point orbits, threshold orbits (weighted thresholds with positive integer coefficients a_i and threshold k; intersecting winning-subset rules), complete D4 images with multiplicities, integer weights. Verify each rule's per-image budget (point capture 1 per physical point; weighted threshold floor(sum a_i / k); winning-subset rule: check that ALL listed winning subsets pairwise intersect, budget 1). Report M and compare it with budget_units = 16978369232.
(2) GEOMETRY. For all 2048 half-angle intervals verify exactly: contiguity from 0 to 207107/500000 > sqrt2 - 1; the core side B and its STRICT containment in every parent of the interval (PROOF.md inequality); a certified argument that the endpoint maximum bounds the whole interval (check the positive-dot-product range or prove monotonicity on each interval); the centre envelope [r, L - r]^2 contains every legal centre; the D4 reduction (every orbit is D4-closed, and D4 invariance of sites and weights plus the fundamental sector covers all orientations; write this argument down).
(3) MINIMUM CHARGE. For every interval compute exactly the minimum total charge of the core (orientation = interval midpoint, side B) over all centre positions in the envelope, with YOUR OWN method, for example a Moebius/inclusion-exclusion expansion into all-subset-capture rectangles in rotated coordinates with your own exact sweep, or a different exact cell decomposition. Compare per interval with the authors' receipts (minimum; cell counts if comparable). Report Gamma = min over intervals and 17 Gamma - M (expected 998727933 and 5629). For any mismatch, localise it (interval, cell, rule) and report both values. Add a second, slow and different code path (e.g. direct evaluation of the charge on all cells of an exact arrangement without the sweep data structure) on >= 64 random intervals, including the 16 with the smallest minima; this is what VERIFIZIERT-EXAKT requires.
(4) NEGATIVE CONTROLS. Tampered certificates must fail: raise one weight by 1 unit in a rule that is active in a binding interval; delete one site; break one winning-subset intersection; drop one D4 image; remove one interval. Consistency control: take E1 (exact data ${PH1}/shared/e1_exact.json; float poses are fine for this control) at side U, rescale it into the container (parents of side A_U = L/U), compute each square's charge at its actual pose (core of the interval containing its angle), and check that the sum is <= M. It must be, since E1 is a packing; a violation means the budget logic is wrong.
(5) CHARGE ENGINE FOR S2 (d). Expose min_charge(T, interval range, centre box), exact, documented, with tests. Report the FROZEN-WEIGHT universal minimum Gamma_T and the ratio 17 Gamma_T / M for T in {4.640020, 4.645, 4.65, 4.66, 4.67, U - 0.002, U}. Recompute the cores B(T) and envelopes for each T with the same sites and weights, and label these as frozen-weight exact values: they are not bounds on what reoptimised weights could do. First cell-resolution probe at T = U: split the centre envelope into k x k cells (k in {4, 8, 16}) for 8 representative intervals (include angles near 39.80 and 39.63 deg for the E1/Burns blocks, 36.62 deg, 21.60 deg, 0 deg and 45 deg). Report the distribution of cell minima relative to M/17, i.e. how much localisation raises the per-square charge.
(6) REPORT. Say what is independently confirmed and at which status: VERIFIZIERT-EXAKT only with your own two code paths agreeing; otherwise 'one independent implementation agreeing with the authors' two'. Say what is not confirmed (the shared mathematical method; the human D4 and compactness steps, which you should check in writing). Say whether we may cite 4.640020 as 'independently replayed by us'.
gate_report: 'replay: M=..., Gamma=..., surplus=..., intervals matched=N/2048, own paths=..., neg controls=..., E1 control=...; frozen 17Gamma/M: 4.65=..., U-0.002=..., U=...; cell probe at U (k=16): median cell min / (M/17)=...'.`

phase('S8')
log('S8: independent re-check of Kleddamag v1.1.0 plus frozen-weight charge engine; results also land in ' + PH2 + '/results via the checkpoint loop')
const r = await agent(CTX + '\n\n' + T_S8, { label: 'p2-s8-kleddamag', phase: 'S8', schema: SCHEMA })
return { strand: 'S8', result: r }
