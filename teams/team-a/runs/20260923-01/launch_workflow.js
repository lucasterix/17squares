export const meta = {
  name: 'team-a-run-20260923-01',
  description: 'Team A run 20260923-01: MP6/MP7 audits, Team B cross-audits, adversaries for Team A candidates, fifteen-core continuations; proof-based objection resolution',
  phases: [
    { title: 'Audits and cross-audits', detail: 'MP6/MP7 (2), Team B claims (3), Team A candidates (2)' },
    { title: 'Fifteen-core continuations', detail: 'core-plus-x, joint-lp-decide, joint-x-decide' },
    { title: 'Resolve objections by proof', detail: 'one resolver per FAILED/REPAIRABLE finding' },
    { title: 'Adversaries for new statements', detail: 'one non-author adversary per continuation worker with candidates' },
  ],
}

const WT = '/Users/lucas/Documents/ChatGPT/maths/17squares-team-a'
const RUN = 'teams/team-a/runs/20260923-01'

const RULES = `You are a Team A research worker in the private repository 17squares (seventeen unit squares packed in a square; exact optimum unresolved; recorded bounds 4.5625 <= s_17 <= U ~ 4.67553, V = 11689/2500 > U). Work ONLY inside the Git worktree ${WT} (branch codex/team-a). Do not cd elsewhere; do not read or write anything under /Users/lucas/Documents/ChatGPT/maths/ outside that worktree.
FIRST read, in this order: ${WT}/${RUN}/WORKER_RULES.md, ${WT}/AGENTS.md, ${WT}/PROBLEM.tex, ${WT}/control/STATUS.md, ${WT}/control/PROTOCOL.md, ${WT}/control/claims.json, ${WT}/templates/REPORT.md, ${WT}/templates/claim.example.json, ${WT}/${RUN}/PLAN.md, then the BRIEF.md named below. Those rules are binding: no web or external sources, no MCP tools; write only inside your directory; Git read-only via /Library/Developer/CommandLineTools/usr/bin/git (show, log, ls-tree, diff only; never fetch, checkout, commit, push); Python is /opt/homebrew/bin/python3 (standard library, fractions.Fraction for certificates, floats only for labelled discovery, never python -O, no 'timeout' binary); every claim states quantifiers, domain, boundary conventions, dependencies, proof, replay command and remaining gap; conditional dependencies named explicitly (RP3/RP4 Team-A-audited but not master-accepted; MP6/MP7 unaudited; TEAM-A-R01-STRUCT and RP4O1 candidates); objections are raised with your own derivation and a repair or counterexample attempt, and resolved only by proof, repair or certified counterexample; E1 is an actual packing at U < V and must never be excluded; never manufacture success. Create REPORT.md early and update it after every result. Keep outputs moderate; never print large JSON.
Your final message is consumed by a program: return ONLY the structured object requested (a StructuredOutput tool enforces it). The files in your directory are the deliverable.`

const WORKERS = [
  { key: 'mp-audit-analytic', kind: 'audit', phase: 'Audits and cross-audits', effort: 'xhigh', task: 'Independent ANALYTIC audit of master MP6/MP7 (ADJACENT_CHORD_THEOREM.tex at input commit 4973931): all twelve items of your BRIEF.md with a verdict each (SOUND / REPAIRABLE with corrected proof text / FAILED with exact gap or counterexample), separately for lem:chain, lem:window (both wall bounds), lem:cover, gap bounds, six-T and seven-T conclusions and the four rows.' },
  { key: 'mp-audit-replay', kind: 'audit', phase: 'Audits and cross-audits', effort: 'high', task: 'Independent EXACT REPLAY and GEOMETRY audit of master MP6/MP7 certificate rows and controls (input commit 4973931) with your own kernel; all eight tasks of your BRIEF.md.' },
  { key: 'xaudit-b-struct', kind: 'audit', phase: 'Audits and cross-audits', effort: 'high', task: 'Team A cross-audit of Team B claims TEAM-B-R01-HALFVOID, FRAME, MINRED, VOIDBUDGET from their immutable producer commits (see BRIEF.md); verdict per claim with own replay and exact counterexamples or repairs.' },
  { key: 'xaudit-b-lp', kind: 'audit', phase: 'Audits and cross-audits', effort: 'high', task: 'Team A cross-audit of Team B claim TEAM-B-R01-LPSUPPORT at producer commit 532630f (see BRIEF.md).' },
  { key: 'xaudit-b-dtl', kind: 'audit', phase: 'Audits and cross-audits', effort: 'high', task: 'Team A cross-audit of Team B objects DTL-DRAFT audit, TEAM-B-R01-DTLCOMMON, TEAM-B-R01-DTLC including the scope remark P4 about RP3/RP4/MP6/MP7 (see BRIEF.md).' },
  { key: 'adversary-struct', kind: 'audit', phase: 'Audits and cross-audits', effort: 'xhigh', task: 'Non-author adversarial audit of Team A candidate TEAM-A-R01-STRUCT (Lemma W, Theorem X, Corollary K, Proposition G) at producer commit 70ac1e4; all eleven items of your BRIEF.md.' },
  { key: 'adversary-rp4o1', kind: 'audit', phase: 'Audits and cross-audits', effort: 'xhigh', task: 'Non-author adversarial audit of Team A candidate TEAM-A-R01-RP4O1 (reflected wall count, four T squares on all twelve C rows) at producer commit dc6dba0; all nine items of your BRIEF.md.' },
  { key: 'core-plus-x', kind: 'research', phase: 'Fifteen-core continuations', effort: 'high', task: 'Continue family A-CORE: finish the run-01 exact-facts claim, define and prove the relaxation R_core+ (vertical positions of the three exceptional-row cores), prove the interior-row near-miss family impossible for every vertical position with a Fraction certificate, attempt the wall rows, and exhibit exact witnesses where the relaxation stays feasible (tasks 1-5 of your BRIEF.md).' },
  { key: 'joint-lp-decide', kind: 'research', phase: 'Fifteen-core continuations', effort: 'high', task: 'Continue family A-JOINT: document the exact LP relaxation of R with proofs of direction, justify class coverage, run an adaptive tiling with exact Farkas certificates per box or extract and test feasible points, and report unresolved boxes honestly (tasks 1-5 of your BRIEF.md).' },
  { key: 'joint-x-decide', kind: 'research', phase: 'Fifteen-core continuations', effort: 'xhigh', task: 'New family A-JX: formalise R AND X (family C relaxation R plus TEAM-A-R01-STRUCT Lemma W / Theorem X / Corollary K / Proposition G, CONDITIONAL on STRUCT) with proofs of direction, independently re-derive Proposition G, and decide it over the whole tilt domain in F <= D by an adaptive tiling with exact Farkas certificates (margin > iota instead of eps) or an exact R AND X witness; mandatory controls; honest unresolved boxes (tasks 1-6 of your BRIEF.md).' },
]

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

function workerPrompt(w) {
  return `${RULES}

ASSIGNMENT (worker ${w.key}): ${w.task}
Your directory: ${WT}/${RUN}/${w.key}/ (exists; contains BRIEF.md; read it fully and follow it). Write REPORT.md there first.`
}

function resolvePrompt(f, i, w) {
  return `${RULES}

ASSIGNMENT (objection resolver for a finding of worker ${w.key}). Resolve the objection below by MATHEMATICS ONLY: re-derive the disputed step from the definitions and decide whether it is valid as written (resolution 'proof-step-valid', with your derivation), needs an explicit repair you supply and prove sufficient ('repair'), or fails with an exact certified counterexample you construct ('counterexample'). If after a genuine attempt you can do none of these, answer 'unresolved' and say exactly what is missing; the dependent claim then stays pending. Never argue from how many reviewers agree.
ITEM: ${f.item}
AUDITOR'S VERDICT: ${f.verdict}
AUDITOR'S DETAIL: ${f.detail}
AUDITOR'S PROPOSED REPAIR OR GAP: ${f.repair_or_gap || '(none given)'}
AUDITOR'S EVIDENCE (read-only): ${(f.evidence_paths || []).join(', ') || '(see ' + WT + '/' + RUN + '/' + w.key + '/)'}
Create ${WT}/${RUN}/resolve/${w.key}-f${i}/ and write REPORT.md with your derivation and exact checks (Fraction).`
}

function xauditPrompt(w, res) {
  const stmts = (res.exact_statements || []).filter(s => ['PROVED', 'COMPUTED_RIGOROUS', 'CONDITIONAL'].includes(s.status))
  return `${RULES}

ASSIGNMENT (non-author adversary of worker ${w.key}). Files (read-only): ${(res.files_written || []).join(', ')}.
Claimed statements: ${JSON.stringify(stmts)}
Witnesses: ${JSON.stringify(res.witnesses || [])}
Author's own weakest step: ${res.adversary_should_attack || '(none)'}
Re-derive each statement from the audited fifteen-core chain (TOKEN_STRUCTURE.tex, SAME_CELL.tex and their audits under archive/), replay every certificate and witness with your OWN Fraction code (do not import the worker's code; you may read it), attempt exact counterexamples, check boundary conventions, quantifiers, relaxation direction (packing implies relaxation), safe rounding, and the E1 control. Verdict per statement: SOUND / GAP (exact repair) / REFUTED (exact counterexample) / UNVERIFIED. Create ${WT}/${RUN}/xaudit-${w.key}/ and write REPORT.md and your checkers there.`
}

async function stageTwo(res, w) {
  if (!res) { log(`${w.key}: no result`); return { worker: w.key, kind: w.kind, result: null } }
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
  w => agent(workerPrompt(w), { label: w.key, phase: w.phase, schema: w.kind === 'audit' ? AUDIT_SCHEMA : RESEARCH_SCHEMA, effort: w.effort }),
  (res, w) => stageTwo(res, w))

const audits = out.filter(Boolean).filter(o => o.kind === 'audit')
const research = out.filter(Boolean).filter(o => o.kind === 'research')
log(`done: ${audits.length} audits, ${research.length} research workers`)
return { audits, research }
