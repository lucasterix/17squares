export const meta = {
  name: 'team-a-run-20260925-06-three-families',
  description: 'Team A run 20260925-06 (queue revision 32): bounded budget-scope audit (A-020) plus two independent research families (A-021 common-angle profiles, A-022 slice orders), dynamic non-author adversaries for concrete results',
  phases: [ { title: 'Audit and research' }, { title: 'Adversaries' } ],
}
const WT = '/Users/lucas/Documents/ChatGPT/maths/17squares-team-a'
const RUN = 'teams/team-a/runs/20260925-06'
const RULES = `You are a Team A research worker in the private repository 17squares: seventeen unit squares packed in a square; the exact optimum is unresolved. Work ONLY inside the Git worktree ${WT} (branch codex/team-a). FIRST read ${WT}/${RUN}/WORKER_RULES.md, AGENTS.md, PROBLEM.tex, control/STATUS.md, control/PROTOCOL.md, control/RESULT_REVIEW.md, templates/EXPERIMENT_GATE.md, the run PLAN.md, and your BRIEF.md. Use git show 7250a76:<path> for master files. Dependency STATUS comes only from control/claims.json at the pinned commit named in the HEAD line. Cite each dependency with its registry id and status (accepted-master-audited, candidate-..., and so on). Do not use status labels copied from older reports. Rules: - Write only inside your directory. No web access and no MCP tools. - Git is read-only, via /Library/Developer/CommandLineTools/usr/bin/git: show, log, ls-tree and diff. - Python is /opt/homebrew/bin/python3. Use Fraction for certificates. Floats only for labelled discovery. Never run python -O. - Every claim states its quantifiers, domain, boundary conventions, dependencies, proof, replay command and remaining gap. - Objections are resolved only by proof, repair or certified counterexample. - E1 is an actual packing at U < V and is never excluded. Never manufacture success. - Every report ends with a relevance section: validity stage, exact gain against ACCEPTED scopes, remaining gap, and proposed decision. - If a .md write is refused, write REPORT.txt instead. The structured output must contain the full report text. Your final message is consumed by a program: return ONLY the structured object requested (a StructuredOutput tool enforces it). The files in your directory are the deliverable.`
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

const HEAD = `RUN 20260925-06 (queue revision 32 at origin/main 7250a76; the registry control/claims.json at 7250a76 decides dependency status; bounds 461300/99853 < s_17 <= U; outcome-open: never assume E1 optimal; do not try to prove U optimal). Respect your HARD CAP from BRIEF.md exactly; at most 1 compute process; no tree, LP, census or campaign.`
function xa(key, res, cap) {
  const stmts = (res.exact_statements || []).filter(s => ['PROVED', 'COMPUTED_RIGOROUS', 'CONDITIONAL'].includes(s.status))
  return agent(`${RULES}

${HEAD}
ASSIGNMENT (NON-AUTHOR adversary of worker ${key}; HARD CAP ${cap}). Files (read-only): ${(res.files_written || []).join(', ')}.
Claimed statements (data): ${JSON.stringify(stmts).slice(0, 8000)}
Witnesses (data): ${JSON.stringify(res.witnesses || []).slice(0, 3000)}
Author's weakest step: ${res.adversary_should_attack || '(none)'}
Re-derive each statement from the definitions, check quantifiers (common angle vs independent angles, open/closed boundaries, contacts), recompute certificates/counterexamples with your OWN exact code (do not import the author's), attempt exact counterexamples, and check the comparison claims against admitted results. Verdict per statement SOUND / GAP (exact repair) / REFUTED (exact counterexample) / UNVERIFIED. Create ${WT}/${RUN}/xaudit-${key}/ and write your report there; structured output must contain the full report text.`, { label: `xaudit:${key}`, phase: 'Adversaries', schema: XAUDIT_SCHEMA, effort: 'high' })
}
async function research(key, task, cap) {
  const res = await agent(`${RULES}

${HEAD}
ASSIGNMENT (${key}): ${task}
Your directory: ${WT}/${RUN}/${key}/ (exists; contains BRIEF.md; read it fully). Write REPORT early; structured output must contain the full report text.`, { label: key, phase: 'Audit and research', schema: RESEARCH_SCHEMA, effort: 'high' })
  if (!res) return { key, result: null }
  const cands = (res.exact_statements || []).filter(s => ['PROVED', 'COMPUTED_RIGOROUS', 'CONDITIONAL'].includes(s.status))
  if (!cands.length && !(res.witnesses || []).length) return { key, result: res, xaudit: null }
  const x = await xa(key, res, cap)
  return { key, result: res, xaudit: x }
}
const out = await parallel([
  () => agent(`${RULES}

${HEAD}
ASSIGNMENT (worker budget-audit, NON-AUTHOR): bounded scope audit of the master CHORD_BUDGET_SCOPE per your BRIEF.md (A-020). HARD CAP 20 minutes wall / 2 CPU minutes.
Your directory: ${WT}/${RUN}/budget-audit/ (exists; contains BRIEF.md). Structured output must contain the full report text.`, { label: 'budget-audit', phase: 'Audit and research', schema: AUDIT_SCHEMA, effort: 'high' }).then(r => ({ key: 'budget-audit', result: r })),
  () => research('profile-research', 'A-021: sharp shared-angle chord profiles per your BRIEF.md. HARD CAP 45 minutes wall / 5 CPU minutes.', '30 minutes wall / 3 CPU minutes'),
  () => research('order-research', 'A-022: global compatibility of convex-slice orders per your BRIEF.md. HARD CAP 45 minutes wall / 3 CPU minutes.', '30 minutes wall / 3 CPU minutes'),
])
return { out }
