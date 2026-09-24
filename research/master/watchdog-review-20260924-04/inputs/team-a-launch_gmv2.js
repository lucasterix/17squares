export const meta = {
  name: 'team-a-run-20260924-11-gmv2',
  description: 'Team A run 20260924-11 (queue revision 16): add accepted FC1-RANK to the global map and checker (GM-v2) with a non-author check',
  phases: [ { title: 'Map' }, { title: 'Non-author check' } ],
}
const WT = '/Users/lucas/Documents/ChatGPT/maths/17squares-team-a'
const RUN = 'teams/team-a/runs/20260924-11'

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

const HEAD = `RUN 20260924-11 (queue revision 16 at origin/main 833d690; master ACCEPTED: 461300/99853 < s_17 <= U (EXT461), WP147, CM9, F15, RC1, H16-R3, H16W105, S2, FC1-RANK (L >= 2 + sum of 1/w over the three largest widths), scoped C14-FOUND, C14-O20-POINT, C14-SI20-FULL; candidates: round-2 merge, RDZB, T12-RC; outcome-open: never assume E1 optimal). Read ${WT}/${RUN}/WORKER_RULES.md and control/RESULT_REVIEW.md (git show 833d690:control/RESULT_REVIEW.md). Every report ends with a relevance section. At most 2 concurrent compute processes.`

const gm = await agent(`${RULES}

${HEAD}
ASSIGNMENT (worker global-map-v2): add the accepted FC1-RANK condition to the existing global map and checker as a versioned addendum, per your BRIEF.md.
Your directory: ${WT}/${RUN}/global-map-v2/ (exists; contains BRIEF.md). Structured output must contain the full report text.`, { label: 'global-map-v2', phase: 'Map', schema: RESEARCH_SCHEMA, effort: 'high' })
const chk = await agent(`${RULES}

${HEAD}
ASSIGNMENT (worker global-map-v2-check, NON-AUTHOR): check ${WT}/${RUN}/global-map-v2/ against FC1_RANK.tex and check_rank.py (git show fc5bfa7:research/master/watchdog-review-20260924-03/...) and GM-v1: re-derive with your own exact code every per-class statement of what FC1-RANK adds beyond RANK; check the checker v2 sorts certified UPPER widths over ALL squares and rejects only on strict excess (build adversarial interval boxes where a naive 'three exceptional labels' consumer would wrongly reject); run the E1/E1V/profile controls; recompute the U1/TP0/TP1 evaluation exactly; confirm accepted vs candidate layers are separate. Verdict per item SOUND/REPAIRABLE/FAILED/UNVERIFIED. Write into ${WT}/${RUN}/global-map-v2-check/ (create it). Author summary (data): ${gm ? JSON.stringify(gm.summary).slice(0, 4000) : '(no author result)'}`, { label: 'global-map-v2-check', phase: 'Non-author check', schema: AUDIT_SCHEMA, effort: 'medium' })
return { gm, check: chk }
