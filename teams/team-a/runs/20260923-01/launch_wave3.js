export const meta = {
  name: 'team-a-run-20260923-01-wave3',
  description: 'Team A run 20260923-01 wave 3: resolve A-14 gaps, adversaries for SC1U and manuscript repairs, A-14 continuations (relaxation+insets tiling, hole placement), new family A-13',
  phases: [
    { title: 'Resolve objections by proof', detail: 'three xaudit-fourteen-core findings, plus any new ones' },
    { title: 'Wave-3 audits', detail: 'adversary-sc1u, verify-manuscript-repairs' },
    { title: 'Wave-3 research', detail: 'c14-struct-decide, c14-hole-placement, thirteen-core' },
    { title: 'Adversaries for new statements', detail: 'one non-author adversary per research worker with candidates' },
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


const FINDINGS = [{"item": "C14-FOOT", "verdict": "GAP", "detail": "All sub-statements re-derived, including the exact w+f-2=(w-1)(2-gamma-gamma*w) and delta0=1347/320000. The proof of Thm demand(ii), LLR case, falsely asserts that R is disjoint from both L-intervals and that f_R+max f_L<=D. The label constraint forbids only a triple overlap.", "repair_or_gap": "Counter-configuration to the proof step (demand level, monotone K): L on band 1 with phases (d,d+0.05), L on band 3 with (d,d+0.2), R on band 2 with (s-0.15,s); f-d values 0.05, 0.2 and 0.15. Repair: take the L with the smaller beta; then (s-alpha_R)+(beta_min-d)<=h gives f_R+f_Lstar<=D. The stated conclusion (some pair f_i+f_j<=D) is unchanged. LRR is symmetric.", "evidence_paths": ["teams/team-a/runs/20260923-01/xaudit-fourteen-core/REPORT.txt"]}, {"item": "C14-LABELWIT", "verdict": "GAP", "detail": "As written, the witness satisfies only the E-level labels. Its E_L starts exactly at s, and f>e for every w>1, so A_L demands label 0 near s while K={1,2}. This violates Prop. labels, which the proposition cites for the gamma-level footprints.", "repair_or_gap": "Repaired exact witness with w=23/20 for all three: e=1759619/2000000, f=932119/1000000, A_L=(s,s+f), A_R=(3s+d-f,3s+d), A_S=(2s-y-g,2s+d+y+g) with y=(e-d)/2 and g=(f-e)/2, E intervals centred. Checked exactly: types, gamma-level labels in {1,2}, at most two users per label, E exclusivity, E measures, walls, 2e-D=0.0368>0. The conclusion survives.", "evidence_paths": ["teams/team-a/runs/20260923-01/xaudit-fourteen-core/xa_controls.py", "teams/team-a/runs/20260923-01/xaudit-fourteen-core/xa_controls.json"]}, {"item": "extra: coverage map vs Team B VOIDBUDGET (weakest step 7)", "verdict": "GAP", "detail": "FRAME and HALFVOID are correct by area, and VOIDBUDGET with k>=3 is impossible by area. The count k=2,1,0 needing 23,35,46 triangles covers only m2=0. With psi*=1.2154422, v0=0.1071894, ve=0.2321894 and at most 12 triangles, the pairs k=2 with (m1,m2) in {(0,11),(0,12),(1,11),(2,10)} satisfy the Cor. 5 inequality.", "repair_or_gap": "Restate: VOIDBUDGET may cover the C14 sub-domain with two all-apex walls at h* and at least 10 untouched clean triangles; nonemptiness is open. This is bookkeeping only; no exclusion is affected.", "evidence_paths": ["teams/team-a/runs/20260923-01/xaudit-fourteen-core/xa_controls.py"]}]

const WORKERS = [
  ...FINDINGS.map((f, i) => ({ key: `resolve/xaudit-fourteen-core-f${i}`, kind: 'resolve', phase: 'Resolve objections by proof', effort: 'xhigh', finding: f, src: 'xaudit-fourteen-core', idx: i })),
  { key: 'adversary-sc1u', kind: 'audit', phase: 'Wave-3 audits', effort: 'xhigh', task: 'Non-author adversary of candidate TEAM-A-R02-SC1U (uniform certified SAT overlap >= 47/10000 on F > D, from sc1-audit at f505750): definition, own full-leaf verifier, coverage, scope; tasks 1-4 of your BRIEF.md.' },
  { key: 'verify-manuscript-repairs', kind: 'audit', phase: 'Wave-3 audits', effort: 'high', task: 'Non-author check of every proposed SC1/FF1 manuscript edit and the two resolutions (ff1-manuscript-audit, resolve/ff1-manuscript-audit-f0/-f1 at f505750); APPROVE / APPROVE-WITH-CHANGE / REJECT per edit.' },
  { key: 'c14-struct-decide', kind: 'research', phase: 'Wave-3 research', effort: 'xhigh', task: 'Family A-14 continuation: Lemma W / Theorem X / Prop G analogues for fourteen cores, R14 AND X14 with proofs of direction, certified tiling per hole structure with exact Farkas certificates or exact witnesses; the central G_2 branch treated separately; tasks 1-4 of your BRIEF.md.' },
  { key: 'c14-hole-placement', kind: 'research', phase: 'Wave-3 research', effort: 'xhigh', task: 'Family A-14 continuation by combinatorial/extremal placement: classify two-hole patterns in C14 (theta_max > 8.03, t_mid > 1.28), exclude patterns that cannot host the three exceptional squares with exact proofs, exact counter-configurations for survivors; tasks 1-4 of your BRIEF.md.' },
  { key: 'thirteen-core', kind: 'research', phase: 'Wave-3 research', effort: 'xhigh', task: 'New family A-13 (coverage regime R-C: four tilts > 1/64, theta_max > 8.28 conditional / > 7.4516): token structure with three holes, M1+/C14-MAP-type certified counting tables, footprint demand, exact remaining domain; tasks 1-4 of your BRIEF.md.' },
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

WAVE 3 of run 20260923-01: also read ${WT}/${RUN}/WAVE2.md and ${WT}/${RUN}/WAVE3.md. Immutable input for wave-1/wave-2 deliverables: commit f505750.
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

log(`wave 3 done: ${out.filter(Boolean).length} workers returned`)
return { out }
