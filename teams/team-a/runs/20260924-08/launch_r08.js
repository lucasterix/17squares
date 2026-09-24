export const meta = {
  name: 'team-a-run-20260924-08',
  description: 'Team A run 20260924-08 (queue revision 12): global k-partition coverage map (A-014 part 1, with non-author check) and one missing shared-square interaction lemma or obstruction (A-014 part 2, with adversary)',
  phases: [ { title: 'Research' }, { title: 'Adversaries' }, { title: 'Resolve objections by proof' } ],
}
const WT = '/Users/lucas/Documents/ChatGPT/maths/17squares-team-a'
const RUN = 'teams/team-a/runs/20260924-08'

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

const HEAD = `RUN 20260924-08 (queue revision 12 at origin/main d17ef22; master ACCEPTED: 461300/99853 < s_17 <= U (EXT461), WP147, CM9, F15, RC1, H16-R3, H16W105, S2, scoped C14-FOUND, C14-O20-POINT, C14-SI20-FULL; candidates: RDZB, round-2 merge, T12-RC, MOM, ER6; outcome-open: never assume E1 optimal). Read ${WT}/${RUN}/WORKER_RULES.md and ${WT}/${RUN}/PLAN.md, and research/master/proof-strategy-20260924/REPORT.md via git show d17ef22:<path>. Report under four separate headings: bounds; new covered sets or proof ingredients; obstructions; verification/infrastructure. At most 2 concurrent compute processes.`
function xauditPrompt(key, res) {
  const stmts = (res.exact_statements || []).filter(s => ['PROVED', 'COMPUTED_RIGOROUS', 'CONDITIONAL'].includes(s.status))
  return `${RULES}

${HEAD}
ASSIGNMENT (non-author adversary of worker ${key}). Files (read-only): ${(res.files_written || []).join(', ')}.
Claimed statements: ${JSON.stringify(stmts)}
Witnesses: ${JSON.stringify(res.witnesses || [])}
Author's own weakest step: ${res.adversary_should_attack || '(none)'}
Re-derive each statement from the definitions and cited results, replay every certificate with your OWN Fraction code (do not import the worker's code; you may read it; existing independent Team A checkers from earlier audits may be reused only if you verify their bytes and scope), attempt exact counterexamples, check boundary conventions, quantifiers, relaxation direction (packing implies relaxation), safe rounding, conditional labels, and the E1 control. Verdict per statement: SOUND / GAP (exact repair) / REFUTED (exact counterexample) / UNVERIFIED. Create ${WT}/${RUN}/xaudit-${key}/ and write your report and checkers there; your structured output must contain the full report text. At most 2 concurrent compute processes.`
}
function resolvePrompt(key, v, i) {
  return `${RULES}

ASSIGNMENT (objection resolver for adversary finding on worker ${key}). Resolve by MATHEMATICS ONLY: 'proof-step-valid' (with derivation), 'repair' (explicit, proved sufficient), 'counterexample' (exact, certified), or 'unresolved' (state exactly what is missing; the dependent claim stays pending). Never argue from reviewer counts.
STATEMENT: ${v.statement_label}
ADVERSARY VERDICT: ${v.verdict}
DETAIL: ${v.detail}
PROPOSED REPAIR OR COUNTEREXAMPLE: ${v.repair_or_counterexample || '(none)'}
Create ${WT}/${RUN}/resolve/xaudit-${key}-f${i}/ and put your checks there. Your structured output's derivation field must contain the full resolution text.`
}
async function research(key, task) {
  const res = await agent(`${RULES}

${HEAD}
ASSIGNMENT (${key}): ${task}
Your directory: ${WT}/${RUN}/${key}/ (exists; contains BRIEF.md; read it fully). Write REPORT early; structured output must contain the full report text.`, { label: key, phase: 'Research', schema: RESEARCH_SCHEMA, effort: 'xhigh' })
  if (!res) return { key, result: null }
  const cands = (res.exact_statements || []).filter(s => ['PROVED', 'COMPUTED_RIGOROUS', 'CONDITIONAL'].includes(s.status))
  if (!cands.length && !(res.witnesses || []).length) return { key, result: res, xaudit: null }
  const xa = await agent(xauditPrompt(key, res), { label: `xaudit:${key}`, phase: 'Adversaries', schema: XAUDIT_SCHEMA, effort: 'xhigh' })
  let resolutions = []
  if (xa) {
    const f = (xa.verdicts || []).filter(v => v.verdict === 'GAP' || v.verdict === 'REFUTED')
    log(`${key}: adversary ${f.length} finding(s)`)
    resolutions = (await parallel(f.map((v, i) => () => agent(resolvePrompt(key, v, i), { label: `resolve:${key}#${i}`, phase: 'Resolve objections by proof', schema: RESOLVE_SCHEMA, effort: 'xhigh' }).then(r => ({ finding: v, resolution: r }))))).filter(Boolean)
  }
  return { key, result: res, xaudit: xa, resolutions }
}

const out = await parallel([
  async () => {
    const gm = await agent(`${RULES}

${HEAD}
ASSIGNMENT (worker global-map): compact global k-partition coverage map as a versioned addendum to the existing C14 ledger, per your BRIEF.md. No new enumeration.
Your directory: ${WT}/${RUN}/global-map/ (exists; contains BRIEF.md). Structured output must contain the full report text.`, { label: 'global-map', phase: 'Research', schema: RESEARCH_SCHEMA, effort: 'high' })
    const chk = await agent(`${RULES}

${HEAD}
ASSIGNMENT (worker global-map-check, NON-AUTHOR): check ${WT}/${RUN}/global-map/ (GLOBAL_MAP.md, global_map.json) against control/claims.json at d17ef22 and the cited sources: every accepted exclusion cited exists with that status and scope; accepted and proposed items are never mixed or summed; the per-k remaining sets are exact consequences (re-derive the class-killing implications, e.g. H16W105 => k >= 3); E1 is k = 7 and outside every stated exclusion; no percentages. Verdict per item SOUND/REPAIRABLE/FAILED/UNVERIFIED. Write your report into ${WT}/${RUN}/global-map-check/ (create it). Author summary (data): ${gm ? JSON.stringify(gm.summary).slice(0, 4000) : '(no author result)'}`, { label: 'global-map-check', phase: 'Adversaries', schema: AUDIT_SCHEMA, effort: 'medium' })
    return { key: 'global-map', result: gm, check: chk }
  },
  () => research('interaction', 'Extract ONE concrete missing shared-square interaction from the surviving C14/C13 relaxation witnesses: an exact necessary inequality/interaction lemma valid for actual packings that cuts named witnesses (with E1 and cross-pair controls), or an exact obstruction; state its parent obligation and extension to k >= 5; tasks 1-4 of your BRIEF.md.'),
])
return { out }
