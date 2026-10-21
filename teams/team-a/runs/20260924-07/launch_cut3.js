export const meta = {
  name: 'team-a-run-20260924-07-cut3',
  description: 'Team A run 20260924-07 (queue revision 11): exact comparison of the H16W105 third-angle cut against the C14 residual boxes (A-013); adapter plus non-author audit only if needed',
  phases: [ { title: 'Cut comparison' }, { title: 'Adapter audit' }, { title: 'Resolve objections by proof' } ],
}
const WT = '/Users/lucas/Documents/ChatGPT/maths/17squares-team-a'
const RUN = 'teams/team-a/runs/20260924-07'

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

const HEAD = `RUN 20260924-07 (queue revision 11 at origin/main e62f6ff; master ACCEPTED: 461300/99853 < s_17 <= U (EXT461), WP147, CM9, F15, RC1, H16-R3, H16W105 (tau_3 > t(21/20)), Lemma S2, scoped C14-FOUND, C14-SI20-FULL; outcome-open: never assume E1 optimal). Read ${WT}/${RUN}/WORKER_RULES.md and ${WT}/${RUN}/PLAN.md. At most 2 concurrent compute processes.`

const cut = await agent(`${RULES}

${HEAD}
ASSIGNMENT (worker c14-cut3): exact comparison of the accepted H16W105 third-angle cut (with the pair rank cut) against the current C14 residual boxes, per your BRIEF.md. No broad tiling. Adapter only if a class closes only with the cut.
Your directory: ${WT}/${RUN}/c14-cut3/ (exists; contains BRIEF.md). Write your report early; structured output must contain the full report text.`,
  { label: 'c14-cut3', phase: 'Cut comparison', schema: RESEARCH_SCHEMA, effort: 'xhigh' })
if (!cut) return { cut: null }
const needAudit = (cut.exact_statements || []).some(s => ['PROVED', 'COMPUTED_RIGOROUS', 'CONDITIONAL'].includes(s.status))
if (!needAudit) return { cut, audit: null }
const aud = await agent(`${RULES}

${HEAD}
ASSIGNMENT (worker c14-cut3-audit, NON-AUTHOR): scope-and-boundary audit of ${WT}/${RUN}/c14-cut3/. Re-derive the cut domain from MASTER_ANALYSIS.md (e0e12a3) and H16-R3; check the sign/|m| mapping against C14X.md and the kernel code; recompute with your OWN Fraction code, for every open residual box, whether it is removed, reduced or unchanged; check closed cut boundaries and overlaps; check that the cut is applied only inside C14 (exactly three exceptional squares), never to arbitrary pairs; if an adapter was written, check that it binds the exactly-three hypothesis, H16W105/H16-R3, every coordinate and the executed module hash, and that it only adds rejections relative to the repaired rank-cut adapter; check E1 and the 23 witnesses. Claimed statements (data): ${JSON.stringify((cut.exact_statements || []).slice(0, 20)).slice(0, 6000)}
Verdict per item SOUND / REPAIRABLE / FAILED / UNVERIFIED. Write your report into ${WT}/${RUN}/c14-cut3-audit/ (create it).`,
  { label: 'c14-cut3-audit', phase: 'Adapter audit', schema: AUDIT_SCHEMA, effort: 'xhigh' })
let resolutions = []
if (aud) {
  const f = (aud.verdicts || []).filter(v => v.verdict === 'FAILED' || v.verdict === 'REPAIRABLE')
  resolutions = (await parallel(f.map((v, i) => () => agent(`${RULES}

ASSIGNMENT (objection resolver for a finding of worker c14-cut3-audit). Resolve by MATHEMATICS/CODE ANALYSIS ONLY: 'proof-step-valid', 'repair' (explicit, proved sufficient; scratch copy in your directory), 'counterexample' (exact), or 'unresolved'.
ITEM: ${v.item}
VERDICT: ${v.verdict}
DETAIL: ${v.detail}
PROPOSED REPAIR OR GAP: ${v.repair_or_gap || '(none)'}
Create ${WT}/${RUN}/resolve/c14-cut3-audit-f${i}/ and put your checks there. Your structured output's derivation field must contain the full resolution text.`,
    { label: `resolve:c14-cut3-audit#${i}`, phase: 'Resolve objections by proof', schema: RESOLVE_SCHEMA, effort: 'high' }).then(r => ({ finding: v, resolution: r }))))).filter(Boolean)
}
return { cut, audit: aud, resolutions }
