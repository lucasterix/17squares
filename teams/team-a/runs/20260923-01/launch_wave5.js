export const meta = {
  name: 'team-a-run-20260923-01-wave5',
  description: 'Team A run 20260923-01 wave 5: hash-pinned non-author certificate replays, resolvers, coverage map v2, R-D area+chord attack, R-C residual, ledger draft',
  phases: [
    { title: 'Resolve objections by proof', detail: 'CONSTANTS, HP-CLASS, PAT' },
    { title: 'Close-out replays', detail: 'pin-route2, pin-route3' },
    { title: 'Wave-5 research and synthesis', detail: 'coverage-map-v2, rd-area, c13-residual, ledger-draft' },
    { title: 'Adversaries for new statements', detail: 'one per research worker with candidates' },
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


const FINDINGS = [{"src": "xaudit-closure-writeup", "f": {"item": "CONSTANTS", "verdict": "GAP", "detail": "Nothing is false: the 52 checks pass (run for information only). But they do not cover every inequality used in the proof sketches. Missing:\n- the X-mode component-end orderings;\n- the G_{k+-1} end identities;\n- the chord >= 1 threshold identity.\nThe check labelled 'Taylor bound' verifies only the value of the polynomial; the series inequalities themselves are cited, not checked.", "repair_or_gap": "Repair supplied: xc_constants.py runs 53 independent exact checks and all pass. It includes the missing orderings and states the series bounds, which also give the sharper margin l(1/64) - s > 7.38e-6.", "evidence_paths": ["teams/team-a/runs/20260923-01/xaudit-closure-writeup/xc_constants.py"]}}, {"src": "xaudit-c14-hole-placement", "f": {"item": "HP-CLASS", "verdict": "GAP", "detail": "The written proof asserts that each slide moves a hole exactly one column, but does not handle two same-row tokens sliding at the same phase. The contiguous supports and the XY exclusion rule depend on this. With the repair below, my independent enumeration reproduces 21, 154 and 42 orbits and every class count. The statement remains CONDITIONAL on C14-TOK (c)/(d), which is a candidate audited SOUND.", "repair_or_gap": "Same-row separation lemma. Two tokens whose cores lie in one row at a generic b have |dc_y| < s. If |dc_x| were s, a separating edge normal n would need |n.dc| >= 1, yet |n.dc| <= s(1+sin(1/64)) < 0.99963. So no two same-row tokens slide at the same phase from adjacent columns. Hence a token slides only into an empty cell, each hole moves exactly one column per breakpoint, supports are contiguous, and in the XY case kappa reaches k* whenever k* lies in [a1,b1].", "evidence_paths": ["teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_classify.py", "teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/REPORT.txt"]}}, {"src": "xaudit-c14-hole-placement", "f": {"item": "PAT", "verdict": "GAP", "detail": "Checked and sound: the HOME part (only TOK (e),(g) are used), LINE-far, the area h^2 of each U_j, and the separation s+d > sqrt2. The gap: the LINE-near proof applies Lemma LINE to every T square. In 17 of the 35 LINE-near orbits (11 X/Y, 6 XY) a T square may meet a diagonal box pair, for example supports {(0,0),(1,0)} and {(2,1),(3,1)}, and Lemma LINE's hypothesis does not cover that case. All numerical conclusions were recomputed and hold after the repair.", "repair_or_gap": "For a diagonal-pair T square, Lemma HOME gives some box with area >= 603/10000 at tilts up to 28 deg. Since 603/10000 >= max ML = 60237569/10^9, and ML = 0 above 27.5 deg, area(T cap G) >= ML(t) still holds. So sum ML <= 2h^2 is valid for every LINE pattern.", "evidence_paths": ["teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_classify.py", "teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_consequences.py"]}}]

const WORKERS = [
  ...FINDINGS.map((x, i) => ({ key: `resolve/${x.src}-fw5f${i}`, kind: 'resolve', phase: 'Resolve objections by proof', effort: 'xhigh', finding: x.f, src: x.src, idx: `w5f${i}` })),
  { key: 'closeout/pin-route2', kind: 'replay', phase: 'Close-out replays', effort: 'high', task: 'Non-author hash-pinned replay of Route II (joint-lp-decide) certificate sets certs/, certs_full/, certs_patch/ with the adversary verifier of xaudit-joint-lp-decide; your brief is closeout/pin-route2/BRIEF.md (NOT closeout/BRIEF.md).' },
  { key: 'closeout/pin-route3', kind: 'replay', phase: 'Close-out replays', effort: 'high', task: 'Non-author hash-pinned replay of all 41 Route III (core-plus-x/cert2) certificate files, r = 0 and r = 1, with the adversary kernel of xaudit-core-plus-x; your brief is closeout/pin-route3/BRIEF.md (NOT closeout/BRIEF.md).' },
  { key: 'coverage-map-v2', kind: 'synth', phase: 'Wave-5 research and synthesis', effort: 'high', task: 'Update the exact coverage map with this run: fifteen-core closure, M1+, BGA family, C13 family, C14 tables, FCUB; recompute unions, complement, frontier; tasks of your BRIEF.md.' },
  { key: 'rd-area', kind: 'research', phase: 'Wave-5 research and synthesis', effort: 'xhigh', task: 'Regime R-D (k >= 5, theta_max in (7.45, 8.28]) via the new area budgets combined with chord budgets in joint certificates over tilt-profile boxes; not master saturation-transfer; tasks 1-4 of your BRIEF.md.' },
  { key: 'c13-residual', kind: 'research', phase: 'Wave-5 research and synthesis', effort: 'xhigh', task: 'Family A-13 continuation: the remaining R-C profiles (t1 > 11.18) via C13-TOK three-hole patterns + BGA per-box area + line packing; exact exclusions or witnesses; tasks 1-3 of your BRIEF.md.' },
  { key: 'ledger-draft', kind: 'synth', phase: 'Wave-5 research and synthesis', effort: 'medium', task: 'Compile OBJECTION_LEDGER_DRAFT.md, CLAIMS_TABLE_DRAFT.md, FAMILIES_DRAFT.md for the whole run from the actual result and resolution files; bookkeeping only.' },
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
  const brief = `${dir}BRIEF.md`
  return `${RULES}

WAVE 5 of run 20260923-01: also read ${WT}/${RUN}/WAVE5.md. Immutable input for all earlier deliverables: commit 7bac6d4 (large certificate sets kept local, listed in ${WT}/${RUN}/LARGE_CERT_MANIFEST.json).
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

log(`wave 5 done: ${out.filter(Boolean).length} workers returned`)
return { out }
