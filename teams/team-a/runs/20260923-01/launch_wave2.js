export const meta = {
  name: 'team-a-run-20260923-01-wave2',
  description: 'Team A run 20260923-01 wave 2: O1R and X(5)-repair adversaries, fresh TKPG/TA1/SC1/FF1/E1 audits, coverage map, fourteen-core family, parallel close-out replays',
  phases: [
    { title: 'Wave-2 audits', detail: 'adversary-o1r, verify-x5-repair, chain-audit-tkpg-ta1, sc1-audit, ff1-manuscript-audit, e1-exact-at-U' },
    { title: 'Wave-2 research and synthesis', detail: 'fourteen-core, coverage-map' },
    { title: 'Close-out replays', detail: 'four replay workers over wave-1 checkers at 8a8f82d' },
    { title: 'Resolve objections by proof', detail: 'one resolver per FAILED/REPAIRABLE finding' },
    { title: 'Adversaries for new statements', detail: 'non-author adversary for fourteen-core' },
  ],
}

const WT = '/Users/lucas/Documents/ChatGPT/maths/17squares-team-a'
const RUN = 'teams/team-a/runs/20260923-01'

const RULES = `You are a Team A research worker in the private repository 17squares (seventeen unit squares packed in a square; exact optimum unresolved; recorded bounds 4.5625 <= s_17 <= U ~ 4.67553, V = 11689/2500 > U). Work ONLY inside the Git worktree ${WT} (branch codex/team-a). Do not cd elsewhere; do not read or write anything under /Users/lucas/Documents/ChatGPT/maths/ outside that worktree.
FIRST read, in this order: ${WT}/${RUN}/WORKER_RULES.md, ${WT}/AGENTS.md, ${WT}/PROBLEM.tex, ${WT}/control/STATUS.md, ${WT}/control/PROTOCOL.md, ${WT}/control/claims.json, ${WT}/templates/REPORT.md, ${WT}/templates/claim.example.json, ${WT}/${RUN}/PLAN.md, then the BRIEF.md named below. Those rules are binding: no web or external sources, no MCP tools; write only inside your directory; Git read-only via /Library/Developer/CommandLineTools/usr/bin/git (show, log, ls-tree, diff only; never fetch, checkout, commit, push); Python is /opt/homebrew/bin/python3 (standard library, fractions.Fraction for certificates, floats only for labelled discovery, never python -O, no 'timeout' binary); every claim states quantifiers, domain, boundary conventions, dependencies, proof, replay command and remaining gap; conditional dependencies named explicitly (RP3/RP4 Team-A-audited but not master-accepted; MP6/MP7 unaudited; TEAM-A-R01-STRUCT and RP4O1 candidates); objections are raised with your own derivation and a repair or counterexample attempt, and resolved only by proof, repair or certified counterexample; E1 is an actual packing at U < V and must never be excluded; never manufacture success. Create REPORT.md early and update it after every result. If the harness refuses a .md write, write the same content to REPORT.txt instead; in any case your structured output must contain the full report text (the spawner materializes it). Keep outputs moderate; never print large JSON.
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


const WORKERS = [
  { key: 'adversary-o1r', kind: 'audit', phase: 'Wave-2 audits', effort: 'xhigh', task: 'Non-author adversarial audit of candidate TEAM-A-R02-O1R (Lemma R: O1-extra redundant) at commit 8a8f82d; all seven items of your BRIEF.md.' },
  { key: 'verify-x5-repair', kind: 'audit', phase: 'Wave-2 audits', effort: 'high', task: 'Non-author check of the resolver repair of STRUCT Theorem X(5) (resolve/adversary-struct-f0 at 8a8f82d); all four items of your BRIEF.md.' },
  { key: 'chain-audit-tkpg-ta1', kind: 'audit', phase: 'Wave-2 audits', effort: 'xhigh', task: 'Fresh independent adversarial audit of inherited TKPG (token structure, pinned full rows, gap lemma) and TA1 (two-angle footprints) from TOKEN_STRUCTURE.tex; all five tasks of your BRIEF.md.' },
  { key: 'sc1-audit', kind: 'audit', phase: 'Wave-2 audits', effort: 'xhigh', task: 'Fresh independent adversarial audit of inherited SC1 (SAME_CELL.tex analytic lemmas, 16,120-leaf certificate logic, coverage and own replay, corollary thresholds); all five tasks of your BRIEF.md.' },
  { key: 'ff1-manuscript-audit', kind: 'audit', phase: 'Wave-2 audits', effort: 'high', task: 'Fresh adversarial audit of FF1 and the final check of the SC1/FF1 write-up in archive/legacy_workspace/SOLUTION.tex (STATUS obligation); all four tasks of your BRIEF.md.' },
  { key: 'e1-exact-at-U', kind: 'audit', phase: 'Wave-2 audits', effort: 'xhigh', task: 'Independent exact verification of the construction E1 at the degree-18 algebraic U: root isolation, exact identities mod p, containment and 136 separating axes with contacts certified exactly; all five tasks of your BRIEF.md.' },
  { key: 'fourteen-core', kind: 'research', phase: 'Wave-2 research and synthesis', effort: 'xhigh', task: 'New family A-14: the class with exactly three tilts > 1/64 and theta_max > 8.03 deg. Token structure with two missing cells, three-square footprint budget, placement of the largest square, exact sub-regime exclusions or exact witnesses; tasks 1-5 of your BRIEF.md.' },
  { key: 'coverage-map', kind: 'synth', phase: 'Wave-2 research and synthesis', effort: 'high', task: 'Exact coverage map of excluded domains at every status level and of the surviving complement, E1 placement, frontier ranking, and the effect of a fifteen-core closure; tasks 1-5 of your BRIEF.md.' },
  { key: 'closeout/replay-mp', kind: 'replay', phase: 'Close-out replays', effort: 'medium', task: 'Close-out replay (closeout/BRIEF.md) of directories mp-audit-analytic and mp-audit-replay.' },
  { key: 'closeout/replay-xb', kind: 'replay', phase: 'Close-out replays', effort: 'medium', task: 'Close-out replay (closeout/BRIEF.md) of directories xaudit-b-struct, xaudit-b-lp and xaudit-b-dtl.' },
  { key: 'closeout/replay-adv', kind: 'replay', phase: 'Close-out replays', effort: 'medium', task: 'Close-out replay (closeout/BRIEF.md) of directories adversary-struct and adversary-rp4o1.' },
  { key: 'closeout/replay-resolve', kind: 'replay', phase: 'Close-out replays', effort: 'medium', task: 'Close-out replay (closeout/BRIEF.md) of the five directories under resolve/ (xaudit-b-lp-f0, adversary-rp4o1-f0, xaudit-b-dtl-f0, xaudit-b-dtl-f1, adversary-struct-f0).' },
]

const SYNTH_SCHEMA = { type: 'object', properties: {
  summary: { type: 'string' },
  report_text: { type: 'string' },
  surviving_regimes: { type: 'array', items: { type: 'object', properties: {
    regime: { type: 'string' }, nearest_method: { type: 'string' }, obstruction: { type: 'string' }, priority: { type: 'string' } },
    required: ['regime', 'nearest_method'] } },
  fifteen_core_closure_effect: { type: 'string' },
  files_written: { type: 'array', items: { type: 'string' } },
}, required: ['summary', 'report_text', 'surviving_regimes', 'files_written'] }

const REPLAY_SCHEMA = { type: 'object', properties: {
  summary: { type: 'string' },
  rows: { type: 'array', items: { type: 'object', properties: {
    directory: { type: 'string' }, script: { type: 'string' }, command: { type: 'string' }, exit_code: { type: 'integer' },
    seconds: { type: 'number' }, outputs_identical: { type: 'string' }, note: { type: 'string' } },
    required: ['directory', 'script', 'exit_code', 'outputs_identical'] } },
  findings: { type: 'array', items: { type: 'string' } },
  files_written: { type: 'array', items: { type: 'string' } },
}, required: ['summary', 'rows', 'findings', 'files_written'] }

function schemaFor(w) { return w.kind === 'audit' ? AUDIT_SCHEMA : w.kind === 'research' ? RESEARCH_SCHEMA : w.kind === 'synth' ? SYNTH_SCHEMA : REPLAY_SCHEMA }

function workerPrompt(w) {
  const dir = `${WT}/${RUN}/${w.key}/`
  const brief = w.kind === 'replay' ? `${WT}/${RUN}/closeout/BRIEF.md` : `${dir}BRIEF.md`
  return `${RULES}

WAVE 2 of run 20260923-01: also read ${WT}/${RUN}/WAVE2.md. Immutable input for wave-1 deliverables: commit 8a8f82d.
ASSIGNMENT (worker ${w.key}): ${w.task}
Your directory: ${dir} (create it if missing). Your brief: ${brief} (read it fully and follow it). Write your report there first and keep it updated.`
}

function resolvePrompt(f, i, w) {
  return `${RULES}

ASSIGNMENT (objection resolver for a finding of worker ${w.key}). Resolve the objection below by MATHEMATICS ONLY: re-derive the disputed step from the definitions and decide whether it is valid as written (resolution 'proof-step-valid', with your derivation), needs an explicit repair you supply and prove sufficient ('repair'), or fails with an exact certified counterexample you construct ('counterexample'). If after a genuine attempt you can do none of these, answer 'unresolved' and say exactly what is missing; the dependent claim then stays pending. Never argue from how many reviewers agree.
ITEM: ${f.item}
AUDITOR'S VERDICT: ${f.verdict}
AUDITOR'S DETAIL: ${f.detail}
AUDITOR'S PROPOSED REPAIR OR GAP: ${f.repair_or_gap || '(none given)'}
AUDITOR'S EVIDENCE (read-only): ${(f.evidence_paths || []).join(', ') || '(see ' + WT + '/' + RUN + '/' + w.key + '/)'}
Create ${WT}/${RUN}/resolve/${w.key}-f${i}/ and put your checks there (Fraction). Your structured output's derivation field must contain the full resolution text.`
}

function xauditPrompt(w, res) {
  const stmts = (res.exact_statements || []).filter(s => ['PROVED', 'COMPUTED_RIGOROUS', 'CONDITIONAL'].includes(s.status))
  return `${RULES}

ASSIGNMENT (non-author adversary of worker ${w.key}). Files (read-only): ${(res.files_written || []).join(', ')}.
Claimed statements: ${JSON.stringify(stmts)}
Witnesses: ${JSON.stringify(res.witnesses || [])}
Author's own weakest step: ${res.adversary_should_attack || '(none)'}
Re-derive each statement from the definitions and the cited inherited results (TOKEN_STRUCTURE.tex, SAME_CELL.tex, STRUCT.md and their audits), replay every certificate and witness with your OWN Fraction code (do not import the worker's code; you may read it), attempt exact counterexamples, check boundary conventions, quantifiers, relaxation direction (packing implies relaxation), safe rounding, conditional labels, and the E1 control. Verdict per statement: SOUND / GAP (exact repair) / REFUTED (exact counterexample) / UNVERIFIED. Create ${WT}/${RUN}/xaudit-${w.key}/ and write your report and checkers there; your structured output must contain the full report text.`
}

async function stageTwo(res, w) {
  if (!res) { log(`${w.key}: no result`); return { worker: w.key, kind: w.kind, result: null } }
  if (w.kind === 'replay' || w.kind === 'synth') {
    log(`${w.key}: ${res.summary ? res.summary.slice(0, 160) : 'done'}`)
    return { worker: w.key, kind: w.kind, result: res }
  }
  if (w.kind === 'audit') {
    const findings = (res.verdicts || []).filter(v => v.verdict === 'FAILED' || v.verdict === 'REPAIRABLE')
    const MAXF = 8
    if (findings.length > MAXF) log(`${w.key}: ${findings.length} findings; resolving the first ${MAXF}, the rest are recorded for the ledger as unresolved`)
    log(`${w.key}: ${res.overall}; ${findings.length} finding(s) to resolve`)
    const resolutions = await parallel(findings.slice(0, MAXF).map((f, i) => () =>
      agent(resolvePrompt(f, i, w), { label: `resolve:${w.key}#${i}`, phase: 'Resolve objections by proof', schema: RESOLVE_SCHEMA, effort: 'xhigh' })
        .then(r => ({ finding: f, resolution: r }))))
    return { worker: w.key, kind: w.kind, result: res, resolutions: resolutions.filter(Boolean), unresolved_overflow: findings.slice(MAXF) }
  }
  const candidates = (res.exact_statements || []).filter(s => ['PROVED', 'COMPUTED_RIGOROUS', 'CONDITIONAL'].includes(s.status))
  log(`${w.key}: status ${res.status}, ${candidates.length} candidate statement(s), ${(res.witnesses || []).length} witness(es)`)
  if (candidates.length === 0 && (res.witnesses || []).length === 0) return { worker: w.key, kind: w.kind, result: res, xaudit: null }
  const xaudit = await agent(xauditPrompt(w, res), { label: `xaudit:${w.key}`, phase: 'Adversaries for new statements', schema: XAUDIT_SCHEMA, effort: 'xhigh' })
  return { worker: w.key, kind: w.kind, result: res, xaudit }
}

const out = await pipeline(WORKERS,
  w => agent(workerPrompt(w), { label: w.key, phase: w.phase, schema: schemaFor(w), effort: w.effort }),
  (res, w) => stageTwo(res, w))

log(`wave 2 done: ${out.filter(Boolean).length} workers returned`)
return { out }
