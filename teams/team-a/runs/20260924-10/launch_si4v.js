export const meta = {
  name: 'team-a-run-20260924-10-si4-verify',
  description: 'Team A run 20260924-10 (queue revision 15): verify the finished si 4 continuation with both kernels and recompute closure; non-author closure check',
  phases: [ { title: 'Verify' }, { title: 'Non-author check' }, { title: 'Resolve objections by proof' } ],
}
const WT = '/Users/lucas/Documents/ChatGPT/maths/17squares-team-a'
const RUN = 'teams/team-a/runs/20260924-10'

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

const HEAD = `RUN 20260924-10 (queue revision 15 at origin/main ce21596; master ACCEPTED: 461300/99853 < s_17 <= U (EXT461), WP147, CM9, F15, RC1, H16-R3, H16W105, S2, scoped C14-FOUND, C14-O20-POINT, C14-SI20-FULL; candidates: round-2 merge, RDZB, T12-RC; outcome-open: never assume E1 optimal). Read ${WT}/${RUN}/WORKER_RULES.md, ${WT}/${RUN}/PLAN.md and control/RESULT_REVIEW.md (git show ce21596:control/RESULT_REVIEW.md). Every report ends with a relevance section: validity stage, exact gain versus ACCEPTED scopes, remaining gap, proposed decision. At most 3 concurrent compute processes.`

const v = await agent(`${RULES}

${HEAD}
ASSIGNMENT (worker si4-verify): verify the finished, frozen si 4 continuation with both kernels and recompute the si 4 closure, per your BRIEF.md. Do not modify the frozen certs directory; write only in your directory.
Your directory: ${WT}/${RUN}/si4-verify/ (exists; contains BRIEF.md). Write your report early; structured output must contain the full report text.`,
  { label: 'si4-verify', phase: 'Verify', schema: RESEARCH_SCHEMA, effort: 'high' })
if (!v) return { verify: null }
const chk = await agent(`${RULES}

${HEAD}
ASSIGNMENT (worker si4-closure-check, NON-AUTHOR of the continuation and of si4-verify): check ${WT}/${RUN}/si4-verify/. With your OWN code (reuse of teams/team-a/runs/20260924-06/c14r2-coverage-audit/aud_closure.py and aud_structs.py is allowed only after checking their bytes; they are non-author audit code): (1) hashes of the frozen certs equal work4/FROZEN_SHA256_SPAWNER.txt; (2) both kernels' verdict files exist and agree job by job, complete flags and leaf counts; (3) the symmetry-derived files are genuine certificates verified in their own right; (4) recompute the si 4 open list (L1 and L2) on cff8876f plus the verified jobs, under the merge's keyed closure rule; (5) exact tiling check (no gaps/overlaps) of the new complete jobs' leaf boxes over their F-domains; (6) E1 and witness controls. Verdict per item SOUND/REPAIRABLE/FAILED/UNVERIFIED. Write into ${WT}/${RUN}/si4-closure-check/ (create it). Author summary (data): ${JSON.stringify(v.summary).slice(0, 4000)}`,
  { label: 'si4-closure-check', phase: 'Non-author check', schema: AUDIT_SCHEMA, effort: 'high' })
let resolutions = []
if (chk) {
  const f = (chk.verdicts || []).filter(x => x.verdict === 'FAILED' || x.verdict === 'REPAIRABLE')
  resolutions = (await parallel(f.map((x, i) => () => agent(`${RULES}

ASSIGNMENT (objection resolver for a finding of worker si4-closure-check). Resolve by MATHEMATICS/CODE ANALYSIS ONLY: 'proof-step-valid', 'repair' (explicit, proved sufficient; scratch copy in your directory), 'counterexample' (exact), or 'unresolved'.
ITEM: ${x.item}
VERDICT: ${x.verdict}
DETAIL: ${x.detail}
PROPOSED REPAIR OR GAP: ${x.repair_or_gap || '(none)'}
Create ${WT}/${RUN}/resolve/si4-closure-check-f${i}/ and put your checks there. Your structured output's derivation field must contain the full resolution text.`,
    { label: `resolve:si4-closure-check#${i}`, phase: 'Resolve objections by proof', schema: RESOLVE_SCHEMA, effort: 'high' }).then(r => ({ finding: x, resolution: r }))))).filter(Boolean)
}
return { verify: v, check: chk, resolutions }
