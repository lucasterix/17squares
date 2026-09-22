# Coordination and evidence protocol

## One coordinator, isolated worker outputs

Only the spawner writes `registry.json`, `state.json`, and `events.jsonl`.
Each job gets an increasing ID (`J0001`, `J0002`, ...) and its own response
directory. Workers write there, not into other workers' files. A completed
report is saved to a temporary file and atomically renamed to `report.md`.
The coordinator may then accept it, request correction, or reject it.

Use candidate IDs `C0001`, ... and audit IDs `A0001`, ... . Revisions get new
filenames, not silent replacement of an audited argument. Reference files
and theorem names in every dependency. Save each tool command together with
its working directory and actual output when it is evidence.

State updates should also use a temporary file plus atomic rename. Append one
JSON object per event line with at least `time_utc`, `kind`, `job_id`,
`family_id`, `evidence_paths`, `decision`, and `reason`. Null IDs are allowed
when an event is global. Do not put secrets or irrelevant environment data
in logs.

## Family registry

Statuses: `ready`, `active`, `developing`, `blocked`, `merged`, `exhausted`,
`candidate`, `validated`.

* `ready`: a distinct mechanism worth assigning, not yet supported by evidence.
* `active`: an agent is working on a concrete question.
* `developing`: concrete results exist and the next step has a new mechanism.
* `blocked`: an exact missing lemma prevents further progress with the present
  mechanism, especially if it is as hard as the original lower bound.
* `merged`: its actual mechanism or missing lemma is already another family.
* `exhausted`: a proved obstruction or exhaustive failure rules out this route
  as currently defined; preserve the certificate.
* `candidate`: a complete purported argument exists, awaiting audit.
* `validated`: the route's claimed scope has survived audit. A validated
  auxiliary result must not be represented as a validated full solution.

For every blocked route, record the quantified missing statement, why current
lemmas do not prove it, and the proposed reopening condition. A reopening
event must describe a new construction, invariant, estimate, decomposition,
or certificate method. Generic requests to try harder do not qualify.

Canonicalize families by mechanism AND by terminal gap. Using graph language
instead of geometric language does not create a new route if it assumes the
same unproved classification. A shared encoding does not force distinct
certificate mechanisms into one family: record the shared dependency and
explain their genuinely different means of closing the proof.

## Scheduling loop

1. Inspect new reports and active assignments. Extract actual claims and
   their proof dependencies before deciding whether the work is useful.
2. Return unsupported claims for repair or counterexample search. Record
   theorem-strength gaps without treating them as milestones toward a proof.
3. Give an adversarial job to any promising structural claim or full candidate.
   The auditor must not be its author or merely repeat the author's argument.
4. Compare the current mechanisms. Redirect convergence and preserve several
   incompatible routes over multiple rounds, subject to available worker slots.
5. Assign new jobs with bounded mathematical questions. Fill vacated slots
   dynamically; never reserve a fixed share for a favored approach.
6. Synthesize only accepted or explicitly provisional input results, with a
   dependency graph. A provisional input cannot support final acceptance.
7. Update state and schedule the next jobs. Failed early rounds trigger fresh
   formulations, not a final explanation of difficulty.

Useful questions to ask a worker: What inequality is new? What handles the
seventeenth square? What forces the claimed structure for all rotations? What
happens at zero gap or coincident contact lines? Which exact finite certificate
would close the argument? Can the proposed lemma already encode the original
problem unchanged?

## Independent and adversarial work

Most initial workers receive only the problem, their job, and the reporting
rules. Do not tell them which construction or reduction the coordinator likes.
Later synthesis workers receive exact input arguments, not authority claims.
Auditors receive the argument but are instructed to falsify it before repair.

Audit specific obligations: quantifier order, hidden symmetry, division by
zero, loss of boundary contacts, failure of case coverage, degenerate contacts,
rigidity mistaken for global optimality, local optimality mistaken for global
optimality, numerical evidence mistaken for exact arithmetic, and circular
definitions of the claimed optimal constant.

When an auditor finds a defect, record an exact counterexample or the first
unsupported inference. An objection does not need a counterexample to the
theorem itself. The author must repair that inference without silently adding
hypotheses. Assign re-audit after repair.

## Completion discipline

Maintain separate status for construction, universal lower bound, candidate
identification/comparison, geometric equivalences, manuscript, and Lean.
There is no averaging across these obligations. Only the full conjunction
permits completion. The final answer may not be an unproved proposed value.
