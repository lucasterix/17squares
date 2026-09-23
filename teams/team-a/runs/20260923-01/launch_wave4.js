export const meta = {
  name: 'team-a-run-20260923-01-wave4',
  description: 'Team A run 20260923-01 wave 4: fifteen-core closure consolidation (standalone write-up + adversary), numerical falsification test, shared-dependency audit, resolver',
  phases: [
    { title: 'Resolve objections by proof', detail: 'xaudit-joint-lp-decide finding, plus any new ones' },
    { title: 'Wave-4 audits', detail: 'audit-shared-deps' },
    { title: 'Wave-4 research', detail: 'closure-writeup, fifteen-core-sanity' },
    { title: 'Adversaries for new statements', detail: 'non-author adversary of the closure write-up' },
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


const FINDINGS = [{"item": "witness: C2 near-miss", "verdict": "GAP", "detail": "My own exact evaluator confirms the numbers: 7 violated atoms, largest violation 1.379e-5, total 7.2607e-5, below 2 eta_lo = 0.031514; F - D = 0.01576.\nBoth fat intervals meet C_1 in both axes; Q2 only by 6.7e-6 / 6.9e-6. So C2 as literally stated is refuted.\nTwo overstatements in 'what_it_shows':\n- It is an exact configuration VIOLATING R, not an R configuration.\n- Q2's fat interval overshoots [s, 2s+d] by 6.9e-6, so it fails const11's fat rows.\n'SC1 is still needed' is HEURISTIC: the witness only bounds the achievable margin, it does not show R is feasible there.", "repair_or_gap": "Exact rewording: 'an exact configuration eps-close to R (total atom excess 7.26e-5 < 2 eta) whose fat intervals meet C_1; it refutes C2 as literally worded, not the containment variant; heuristically, R-only certificates cannot decide const11 F>D with margin above ~7e-5'.", "evidence_paths": ["/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-lp-decide/xc2_replay.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-lp-decide/xc2_replay.log"]}]

const WORKERS = [
  ...FINDINGS.map((f, i) => ({ key: `resolve/xaudit-joint-lp-decide-f${i}`, kind: 'resolve', phase: 'Resolve objections by proof', effort: 'high', finding: f, src: 'xaudit-joint-lp-decide', idx: i })),
  { key: 'audit-shared-deps', kind: 'audit', phase: 'Wave-4 audits', effort: 'xhigh', task: 'Common-mode audit of the three fifteen-core closure routes at c6f8e6f: tabulate shared external inputs, freshly audit every shared input not yet re-audited this run (packing => R, T1-T3 + domination, boundary-column lemma, ...), check per-route version matches; tasks 1-4 of your BRIEF.md.' },
  { key: 'closure-writeup', kind: 'research', phase: 'Wave-4 research', effort: 'xhigh', task: 'Write FIFTEEN_CORE_CLOSURE.tex (standalone English LaTeX for master) and claim.json TEAM-A-R02-FIFTEEN consolidating the three independent closure routes with full dependency chain, audit records, certificate hashes and replay commands, dependency-robustness table, exact scope; tasks 1-5 of your BRIEF.md.' },
  { key: 'fifteen-core-sanity', kind: 'research', phase: 'Wave-4 research', effort: 'high', task: 'Numerical falsification test of the fifteen-core closure: optimize ACTUAL 17-square packings with fifteen tilts <= 1/64 rad (penalty method, structured and random starts, E1 control without the constraint); any class configuration at L <= V is made exact and reported; tasks 1-4 of your BRIEF.md.' },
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

function schemaFor(w) { return w.kind === 'resolve' ? RESOLVE_SCHEMA : w.kind === 'audit' ? AUDIT_SCHEMA : w.kind === 'research' ? RESEARCH_SCHEMA : w.kind === 'synth' ? SYNTH_SCHEMA : REPLAY_SCHEMA }

function workerPrompt(w) {
  const dir = `${WT}/${RUN}/${w.key}/`
  const brief = w.kind === 'replay' ? `${WT}/${RUN}/closeout/BRIEF.md` : `${dir}BRIEF.md`
  return `${RULES}

WAVE 4 of run 20260923-01: also read ${WT}/${RUN}/WAVE4.md. Immutable input for all earlier deliverables: commit c6f8e6f (large certificate sets kept local, listed in ${WT}/${RUN}/LARGE_CERT_MANIFEST.json).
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
  if (w.kind === 'resolve') { log(`${w.key}: ${res.resolution} (${res.severity_if_defect})`); return { worker: w.key, kind: w.kind, result: res } }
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
  w => agent(w.kind === 'resolve' ? resolvePrompt(w.finding, w.idx, { key: w.src }) : workerPrompt(w), { label: w.key, phase: w.phase, schema: schemaFor(w), effort: w.effort }),
  (res, w) => stageTwo(res, w))

log(`wave 4 done: ${out.filter(Boolean).length} workers returned`)
return { out }
