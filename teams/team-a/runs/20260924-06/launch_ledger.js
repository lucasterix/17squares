export const meta = {
  name: 'team-a-run-20260924-06-c14-ledger',
  description: 'Team A run 20260924-06 (queue revision 10): non-author coverage audit of the C14 round-2 merge, then the per-orbit residual evidence ledger (A-007 rev 5)',
  phases: [ { title: 'Coverage audit' }, { title: 'Ledger' }, { title: 'Resolve objections by proof' } ],
}
const WT = '/Users/lucas/Documents/ChatGPT/maths/17squares-team-a'
const RUN = 'teams/team-a/runs/20260924-06'

const RULES = `You are a Team A research worker in the private repository 17squares (seventeen unit squares packed in a square; exact optimum unresolved; accepted bounds 461300/99853 < s_17 <= U ~ 4.67553 (EXT461 accepted by master), V = 11689/2500 > U). Work ONLY inside the Git worktree ${WT} (branch codex/team-a). Do not cd elsewhere; do not read or write anything under /Users/lucas/Documents/ChatGPT/maths/ outside that worktree.
FIRST read, in this order: ${WT}/${RUN}/WORKER_RULES.md, ${WT}/AGENTS.md, ${WT}/PROBLEM.tex, ${WT}/control/STATUS.md, ${WT}/control/PROTOCOL.md, ${WT}/control/claims.json, ${WT}/templates/REPORT.md, ${WT}/templates/claim.example.json, ${WT}/${RUN}/PLAN.md, then the BRIEF.md named below. Those rules are binding: no web or external sources, no MCP tools; write only inside your directory; Git read-only via /Library/Developer/CommandLineTools/usr/bin/git (show, log, ls-tree, diff only; never fetch, checkout, commit, push); Python is /opt/homebrew/bin/python3 (standard library, fractions.Fraction for certificates, floats only for labelled discovery, never python -O, no 'timeout' binary); every claim states quantifiers, domain, boundary conventions, dependencies, proof, replay command and remaining gap; conditional dependencies named explicitly (RP3/RP4, MP6/MP7 and CM9 Team-A-audited SOUND but not master-accepted; WP147, RC1 and the admission prototype are objects of audit, never dependencies; TEAM-A-R01-STRUCT, RP4O1 and the fifteen-core closure are candidates); objections are raised with your own derivation and a repair or counterexample attempt, and resolved only by proof, repair or certified counterexample; E1 is an actual packing at U < V and must never be excluded; never manufacture success. Create REPORT.md early and update it after every result. If the harness refuses a .md write, write the same content to REPORT.txt instead; in any case your structured output must contain the full report text (the spawner materializes it). Keep outputs moderate; never print large JSON.
Your final message is consumed by a program: return ONLY the structured object requested (a StructuredOutput tool enforces it). The files in your directory are the deliverable.`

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
const HEAD = `RUN 20260924-06 (queue revision 10 at origin/main 8425ba2; master ACCEPTED: 461300/99853 < s_17 <= U (EXT461), WP147, CM9, F15 via I-X, RC1, H16-R3, scoped C14-FOUND; Team A candidates: T12-RC, ZB (60 profiles), SI20; outcome-open: never assume E1 optimal). Read ${WT}/${RUN}/WORKER_RULES.md and ${WT}/${RUN}/PLAN.md. At most 2 concurrent compute processes per worker.`

const aud = await agent(`${RULES}

${HEAD}
ASSIGNMENT (worker c14r2-coverage-audit, NON-AUTHOR of the merge and shards): audit the round-2 merge's coverage per your BRIEF.md.
Your directory: ${WT}/${RUN}/c14r2-coverage-audit/ (exists; contains BRIEF.md). Write your report early; structured output must contain the full report text.`,
  { label: 'c14r2-coverage-audit', phase: 'Coverage audit', schema: AUDIT_SCHEMA, effort: 'xhigh' })
let resolutions = []
if (aud) {
  const f = (aud.verdicts || []).filter(v => v.verdict === 'FAILED' || v.verdict === 'REPAIRABLE')
  log(`coverage audit: ${aud.overall}; ${f.length} finding(s)`)
  resolutions = (await parallel(f.map((v, i) => () => agent(`${RULES}

ASSIGNMENT (objection resolver for a finding of worker c14r2-coverage-audit). Resolve by MATHEMATICS/CODE ANALYSIS ONLY: 'proof-step-valid', 'repair' (explicit, proved sufficient; on a scratch copy in your directory), 'counterexample' (exact), or 'unresolved' (exactly what is missing).
ITEM: ${v.item}
VERDICT: ${v.verdict}
DETAIL: ${v.detail}
PROPOSED REPAIR OR GAP: ${v.repair_or_gap || '(none)'}
Create ${WT}/${RUN}/resolve/c14r2-coverage-audit-f${i}/ and put your checks there. Your structured output's derivation field must contain the full resolution text.`,
    { label: `resolve:c14r2-coverage-audit#${i}`, phase: 'Resolve objections by proof', schema: RESOLVE_SCHEMA, effort: 'high' }).then(r => ({ finding: v, resolution: r }))))).filter(Boolean)
}
const led = await agent(`${RULES}

${HEAD}
ASSIGNMENT (worker c14-residual-ledger): build the per-orbit C14 residual evidence ledger per your BRIEF.md. Read the coverage audit first.
COVERAGE AUDIT OVERALL (data): ${aud ? aud.overall : '(no audit result; say so)'}
RESOLUTIONS (data): ${JSON.stringify(resolutions.map(r => ({ item: r.finding.item, resolution: r.resolution && r.resolution.resolution }))).slice(0, 3000)}
Your directory: ${WT}/${RUN}/c14-residual-ledger/ (exists; contains BRIEF.md). Structured output must contain the full report text.`,
  { label: 'c14-residual-ledger', phase: 'Ledger', schema: RESEARCH_SCHEMA, effort: 'high' })
return { audit: aud, resolutions, ledger: led }
