export const meta = {
  name: 'team-a-run-20260925-08-reconcile',
  description: 'Team A run 20260925-08: non-author reconciliation of the full independent 4.6198 replay against the primary global gate (A-023)',
  phases: [ { title: 'Reconcile' }, { title: 'Resolve objections by proof' } ],
}
const WT = '/Users/lucas/Documents/ChatGPT/maths/17squares-team-a'
const RUN = 'teams/team-a/runs/20260925-08'
const RULES = `You are a Team A research worker in the private repository 17squares: seventeen unit squares packed in a square; the exact optimum is unresolved. Work ONLY inside the Git worktree ${WT} (branch codex/team-a). FIRST read ${WT}/${RUN}/WORKER_RULES.md, AGENTS.md, PROBLEM.tex, control/STATUS.md, control/PROTOCOL.md, control/RESULT_REVIEW.md, templates/EXPERIMENT_GATE.md, the run PLAN.md, and your BRIEF.md. Use git show a0672b0:<path> for master files. Dependency STATUS comes only from control/claims.json at the pinned commit named in the HEAD line. Cite each dependency with its registry id and status (accepted-master-audited, candidate-..., and so on). Do not use status labels copied from older reports. Rules: - Write only inside your directory. No web access and no MCP tools. - Git is read-only, via /Library/Developer/CommandLineTools/usr/bin/git: show, log, ls-tree and diff. - Python is /opt/homebrew/bin/python3. Use Fraction for certificates. Floats only for labelled discovery. Never run python -O. - Every claim states its quantifiers, domain, boundary conventions, dependencies, proof, replay command and remaining gap. - Objections are resolved only by proof, repair or certified counterexample. - E1 is an actual packing at U < V and is never excluded. Never manufacture success. - Every report ends with a relevance section: validity stage, exact gain against ACCEPTED scopes, remaining gap, and proposed decision. - If a .md write is refused, write REPORT.txt instead. The structured output must contain the full report text. Your final message is consumed by a program: return ONLY the structured object requested (a StructuredOutput tool enforces it). The files in your directory are the deliverable.`
const VERDICT_ENUM = ['SOUND', 'REPAIRABLE', 'FAILED', 'UNVERIFIED']
const AUDIT_SCHEMA = { type: 'object', properties: {
  summary: { type: 'string' },
  verdicts: { type: 'array', items: { type: 'object', properties: {
    item: { type: 'string' }, verdict: { type: 'string', enum: VERDICT_ENUM }, detail: { type: 'string' },
    repair_or_gap: { type: 'string' }, evidence_paths: { type: 'array', items: { type: 'string' } } },
    required: ['item', 'verdict', 'detail'] } },
  overall: { type: 'string' },
  excluded_domains_if_sound: { type: 'string' },
  adversary_should_attack: { type: 'string' },
  files_written: { type: 'array', items: { type: 'string' } },
}, required: ['summary', 'verdicts', 'overall', 'files_written'] }

const LABEL_ENUM = ['PROVED', 'COMPUTED_RIGOROUS', 'COMPUTED', 'HEURISTIC', 'CONDITIONAL', 'CONJECTURED', 'REFUTED']
const RESEARCH_SCHEMA = { type: 'object', properties: {
  summary: { type: 'string' },
  status: { type: 'string', enum: ['theorem', 'exact-witness', 'partial', 'blocked', 'refuted-own-target'] },
  exact_statements: { type: 'array', items: { type: 'object', properties: {
    label: { type: 'string' }, statement: { type: 'string' }, domain: { type: 'string' },
    status: { type: 'string', enum: LABEL_ENUM }, evidence_paths: { type: 'array', items: { type: 'string' } },
    replay_command: { type: 'string' } }, required: ['label', 'statement', 'domain', 'status'] } },
  witnesses: { type: 'array', items: { type: 'object', properties: {
    name: { type: 'string' }, what_it_shows: { type: 'string' }, evidence_paths: { type: 'array', items: { type: 'string' } } },
    required: ['name', 'what_it_shows'] } },
  remaining_gap: { type: 'string' },
  adversary_should_attack: { type: 'string' },
  files_written: { type: 'array', items: { type: 'string' } },
}, required: ['summary', 'status', 'exact_statements', 'remaining_gap', 'files_written'] }

const RESOLVE_SCHEMA = { type: 'object', properties: {
  resolution: { type: 'string', enum: ['proof-step-valid', 'repair', 'counterexample', 'unresolved'] },
  derivation: { type: 'string' },
  severity_if_defect: { type: 'string', enum: ['none', 'cosmetic', 'statement', 'proof-gap', 'fatal'] },
  files_written: { type: 'array', items: { type: 'string' } },
}, required: ['resolution', 'derivation', 'severity_if_defect', 'files_written'] }

const XAUDIT_SCHEMA = { type: 'object', properties: {
  summary: { type: 'string' },
  verdicts: { type: 'array', items: { type: 'object', properties: {
    statement_label: { type: 'string' }, verdict: { type: 'string', enum: ['SOUND', 'GAP', 'REFUTED', 'UNVERIFIED'] },
    detail: { type: 'string' }, repair_or_counterexample: { type: 'string' },
    evidence_paths: { type: 'array', items: { type: 'string' } } }, required: ['statement_label', 'verdict', 'detail'] } },
  files_written: { type: 'array', items: { type: 'string' } },
}, required: ['summary', 'verdicts', 'files_written'] }

const HEAD = `RUN 20260925-08 (queue revision 35 at origin/main 0e57358; A-023 unchanged from revision 34 a0672b0; master inputs via git show a0672b0:research/master/global-geometry-20260925/<file>; registry control/claims.json decides status; accepted bounds 461300/99853 < s_17 <= U). The replay has finished; nothing else is running. Keep compute small (one process, at most 2 CPU minutes, no re-sweep).`
const rec = await agent(`${RULES}

${HEAD}
ASSIGNMENT (worker reconcile46198, NON-AUTHOR of the certificate and NOT the runner of the replay): reconcile the full independent replay against the primary global gate per your BRIEF.md (8 checks). Your directory: ${WT}/${RUN}/reconcile46198/ (exists; contains BRIEF.md). Write your report early; structured output must contain the full report text.`, { label: 'reconcile46198', phase: 'Reconcile', schema: AUDIT_SCHEMA, effort: 'high' })
let resolutions = []
if (rec) {
  const findings = (rec.verdicts || []).filter(v => v.verdict === 'FAILED' || v.verdict === 'REPAIRABLE')
  log(`reconcile: ${findings.length} finding(s)`)
  resolutions = (await parallel(findings.map((f, i) => () =>
    agent(`${RULES}

${HEAD}
ASSIGNMENT (objection resolver for a finding of worker reconcile46198; you are neither that worker, the master author nor the replay runner). Resolve by exact analysis only: 'proof-step-valid', 'repair' (supply and prove sufficient; scratch copies only), 'counterexample', or 'unresolved' with what is missing. Classify severity for admission of EXT46198.
ITEM: ${f.item}
VERDICT: ${f.verdict}
DETAIL: ${f.detail}
PROPOSED REPAIR OR GAP: ${f.repair_or_gap || '(none given)'}
Create ${WT}/${RUN}/resolve/reconcile46198-f${i}/ for your checks. Your derivation field must contain the full resolution text with a relevance section.`, { label: `resolve:reconcile46198#${i}`, phase: 'Resolve objections by proof', schema: RESOLVE_SCHEMA, effort: 'high' })
      .then(r => ({ finding: f, resolution: r }))))).filter(Boolean)
}
return { reconcile: rec, resolutions }
