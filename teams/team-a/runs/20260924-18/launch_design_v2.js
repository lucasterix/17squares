export const meta = {
  name: 'team-a-run-20260924-18-design-v2',
  description: 'Team A run 20260924-18 (queue revision 22): design addendum - master filter sequence and audit-pending inputs applied to the si12 I7xI8 consumer (design only), with a non-author check',
  phases: [ { title: 'Design' }, { title: 'Non-author check' } ],
}
const WT = '/Users/lucas/Documents/ChatGPT/maths/17squares-team-a'
const RUN = 'teams/team-a/runs/20260924-18'
const RULES = `You are a Team A research worker in the private repository 17squares: seventeen unit squares packed in a square; the exact optimum is unresolved. Work ONLY inside the Git worktree ${WT} (branch codex/team-a). FIRST read ${WT}/${RUN}/WORKER_RULES.md, AGENTS.md, PROBLEM.tex, control/STATUS.md, control/PROTOCOL.md, control/RESULT_REVIEW.md, templates/EXPERIMENT_GATE.md, the run PLAN.md, and your BRIEF.md. Use git show 7acccd2:<path> for master files. Dependency STATUS comes only from control/claims.json at the pinned commit named in the HEAD line. Cite each dependency with its registry id and status (accepted-master-audited, candidate-..., and so on). Do not use status labels copied from older reports. Rules: - Write only inside your directory. No web access and no MCP tools. - Git is read-only, via /Library/Developer/CommandLineTools/usr/bin/git: show, log, ls-tree and diff. - Python is /opt/homebrew/bin/python3. Use Fraction for certificates. Floats only for labelled discovery. Never run python -O. - Every claim states its quantifiers, domain, boundary conventions, dependencies, proof, replay command and remaining gap. - Objections are resolved only by proof, repair or certified counterexample. - E1 is an actual packing at U < V and is never excluded. Never manufacture success. - Every report ends with a relevance section: validity stage, exact gain against ACCEPTED scopes, remaining gap, and proposed decision. - If a .md write is refused, write REPORT.txt instead. The structured output must contain the full report text. Your final message is consumed by a program: return ONLY the structured object requested (a StructuredOutput tool enforces it). The files in your directory are the deliverable.`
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

const HEAD = `RUN 20260924-18 (queue revision 22 at origin/main 7acccd2; the registry control/claims.json at 7acccd2 decides dependency status; bounds 461300/99853 < s_17 <= U; outcome-open: never assume E1 optimal). At most 2 concurrent compute processes; no optimisation campaign.`
const des = await agent(`${RULES}

${HEAD}
ASSIGNMENT (worker consumer-design-v2): the queue-22 design addendum per your BRIEF.md: apply the master filter sequence to the si12 I_7 x I_8 consumer stage by stage, decide exactly whether INNERWIT78 survives each stage, repair the gate fields, and keep DEFER or propose one gated pilot. Design only.
Your directory: ${WT}/${RUN}/consumer-design-v2/ (exists; contains BRIEF.md). Structured output must contain the full report text.`, { label: 'consumer-design-v2', phase: 'Design', schema: RESEARCH_SCHEMA, effort: 'xhigh' })
if (!des) return { design: null }
const chk = await agent(`${RULES}

${HEAD}
ASSIGNMENT (worker consumer-design-v2-check, NON-AUTHOR): check ${WT}/${RUN}/consumer-design-v2/: each stage's stated input domain and missing hypotheses against the sources; every claimed rejection or survival of INNERWIT78 recomputed exactly with your own code; soundness direction of any stage used; audit-pending statuses labelled; gate fields complete (target, purpose, added information, cheap rejection incl. controls, pilot limit, stop, success outcomes, scale decision, reopening). Verdict per item SOUND/REPAIRABLE/FAILED/UNVERIFIED. Write into ${WT}/${RUN}/consumer-design-v2-check/ (create it). Author summary (data): ${JSON.stringify(des.summary).slice(0, 5000)}`, { label: 'consumer-design-v2-check', phase: 'Non-author check', schema: AUDIT_SCHEMA, effort: 'high' })
return { design: des, check: chk }
