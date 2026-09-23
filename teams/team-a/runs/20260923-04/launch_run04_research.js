export const meta = {
  name: 'team-a-run-20260923-04-research',
  description: 'Team A run 20260923-04: resume c13-residual-2 and rd-zone-2 (with adversaries), C14 dependency audit, consolidated admission release (+ non-author check), coverage ledger v3',
  phases: [ { title: 'Research' }, { title: 'Deliverables' }, { title: 'Adversaries for new statements' } ],
}

const WT = '/Users/lucas/Documents/ChatGPT/maths/17squares-team-a'
const RUN = 'teams/team-a/runs/20260923-04'

const RULES = `You are a Team A research worker in the private repository 17squares (seventeen unit squares packed in a square; exact optimum unresolved; recorded bounds 4.5625 <= s_17 <= U ~ 4.67553, V = 11689/2500 > U). Work ONLY inside the Git worktree ${WT} (branch codex/team-a). Do not cd elsewhere; do not read or write anything under /Users/lucas/Documents/ChatGPT/maths/ outside that worktree.
FIRST read, in this order: ${WT}/${RUN}/WORKER_RULES.md, ${WT}/AGENTS.md, ${WT}/PROBLEM.tex, ${WT}/control/STATUS.md, ${WT}/control/PROTOCOL.md, ${WT}/control/claims.json, ${WT}/templates/REPORT.md, ${WT}/templates/claim.example.json, ${WT}/${RUN}/PLAN.md, then the BRIEF.md named below. Those rules are binding: no web or external sources, no MCP tools; write only inside your directory; Git read-only via /Library/Developer/CommandLineTools/usr/bin/git (show, log, ls-tree, diff only; never fetch, checkout, commit, push); Python is /opt/homebrew/bin/python3 (standard library, fractions.Fraction for certificates, floats only for labelled discovery, never python -O, no 'timeout' binary); every claim states quantifiers, domain, boundary conventions, dependencies, proof, replay command and remaining gap; conditional dependencies named explicitly (master-ACCEPTED: WP147 147/32, CM9, F15 via I-X, RC1; candidates: C14-TOK, C14X, C13-TOK, RD-EXT, Team B H16-R3, S1/S2/W+); objections are raised with your own derivation and a repair or counterexample attempt, and resolved only by proof, repair or certified counterexample; E1 is an actual packing at U < V and must never be excluded; never manufacture success. Create REPORT.md early and update it after every result. If the harness refuses a .md write, write the same content to REPORT.txt instead; in any case your structured output must contain the full report text (the spawner materializes it). Keep outputs moderate; never print large JSON.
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

function xauditPrompt(w, res) {
  const stmts = (res.exact_statements || []).filter(s => ['PROVED', 'COMPUTED_RIGOROUS', 'CONDITIONAL'].includes(s.status))
  return `${RULES}

ASSIGNMENT (non-author adversary of worker ${w.key}). Files (read-only): ${(res.files_written || []).join(', ')}.
Claimed statements: ${JSON.stringify(stmts)}
Witnesses: ${JSON.stringify(res.witnesses || [])}
Author's own weakest step: ${res.adversary_should_attack || '(none)'}
Re-derive each statement from the definitions and the cited inherited results (TOKEN_STRUCTURE.tex, SAME_CELL.tex, STRUCT.md and their audits), replay every certificate and witness with your OWN Fraction code (do not import the worker's code; you may read it), attempt exact counterexamples, check boundary conventions, quantifiers, relaxation direction (packing implies relaxation), safe rounding, conditional labels, and the E1 control. Verdict per statement: SOUND / GAP (exact repair) / REFUTED (exact counterexample) / UNVERIFIED. Create ${WT}/${RUN}/xaudit-${w.key.split('/').pop()}/ and write your report and checkers there; your structured output must contain the full report text.`
}


const R03 = `${WT}/teams/team-a/runs/20260923-03`
const DEL_SCHEMA = { type: 'object', properties: { summary: { type: 'string' }, report_text: { type: 'string' }, files_written: { type: 'array', items: { type: 'string' } }, integration_commands: { type: 'string' } }, required: ['summary', 'report_text', 'files_written'] }

async function research(key, dir, task) {
  const res = await agent(`${RULES}

RUN 20260923-04 (queue revision 4 at be99299; master ACCEPTED WP147, CM9, F15 via I-X, RC1; outcome-open: never assume E1 optimal). Read ${WT}/${RUN}/WORKER_RULES.md and ${WT}/${RUN}/PLAN.md.
ASSIGNMENT (${key}): ${task}
Your directory: ${dir}. Structured output must contain the full report text.`, { label: key, phase: 'Research', schema: RESEARCH_SCHEMA, effort: 'xhigh' })
  if (!res) return { key, result: null }
  const cands = (res.exact_statements || []).filter(s => ['PROVED', 'COMPUTED_RIGOROUS', 'CONDITIONAL'].includes(s.status))
  if (!cands.length && !(res.witnesses || []).length) return { key, result: res, xaudit: null }
  const xa = await agent(xauditPrompt({ key }, res), { label: `xaudit:${key}`, phase: 'Adversaries for new statements', schema: XAUDIT_SCHEMA, effort: 'xhigh' })
  return { key, result: res, xaudit: xa }
}

async function deliverable(key, task, effort) {
  return agent(`${RULES}

RUN 20260923-04 (queue revision 4 at be99299; master ACCEPTED WP147, CM9, F15 via I-X, RC1; outcome-open: never assume E1 optimal). Read ${WT}/${RUN}/WORKER_RULES.md and ${WT}/${RUN}/PLAN.md.
ASSIGNMENT (${key}): ${task}
Your directory: ${WT}/${RUN}/${key}/ (contains BRIEF.md; read it fully). Structured output must contain the full report text.`, { label: key, phase: 'Deliverables', schema: DEL_SCHEMA, effort })
}

const out = await parallel([
  () => research('c13-residual-2', `${R03}/c13-residual-2/ (EXISTING; read INTERRUPTED.md, your partial C13_RESIDUAL2.txt and REPORT.txt, and BRIEF.md there; continue, do not restart)`, 'RESUME the interrupted family-A-13 worker: two-direction coupled relaxation for moving three-hole patterns, decided with exact certificates on the residual boxes; HOME class beyond eps; tasks 1-3 of its BRIEF.md.'),
  () => research('rd-zone-2', `${R03}/rd-zone-2/ (EXISTING; read INTERRUPTED.md, your partial RD_ZONE2.md and REPORT.txt, and BRIEF.md there; continue, do not restart)`, 'RESUME the interrupted area/zone worker. IMPORTANT UPDATE: master ACCEPTED CM9 (the whole all-tilts <= 9 deg cube is excluded), so your result must add an explicit domain OUTSIDE that cube (e.g. all tilts <= theta* > 9 deg, or count-refined domains with some tilts > 9); a decimal inside the cube is not coverage. Tasks of its BRIEF.md.'),
  () => deliverable('c14-dep-audit', 'Compact dependency audit of C14-TOK and C14X for master, reusing existing proofs and audits; tasks 1-3 of your BRIEF.md.', 'high'),
  () => deliverable('coverage-map-v3', 'Updated sorted-tilt coverage ledger to master canonical state be99299 (accepted CM9/WP147/F15/RC1; H16-R3 and Team A candidates conditional); tasks of your BRIEF.md.', 'high'),
  async () => {
    const rel = await deliverable('admission-release', 'Consolidated versioned Team A admission release v1 (A7-A10 repairs applied to the frozen prototype, strict grammar, pinned U digest, robust exits, -O-proof tests, R2 cross-checker, CHANGELOG, SHA256SUMS, integration commands); tasks 1-4 of your BRIEF.md.', 'xhigh')
    if (!rel) return { key: 'admission-release', result: null }
    const chk = await agent(`${RULES}

RUN 20260923-04 (queue revision 4 at be99299; master ACCEPTED WP147, CM9, F15 via I-X, RC1; outcome-open: never assume E1 optimal). Read ${WT}/${RUN}/WORKER_RULES.md and ${WT}/${RUN}/PLAN.md.
ASSIGNMENT (admission-release-check, NON-AUTHOR): diff/acceptance check of the consolidated admission release ${WT}/${RUN}/admission-release/v1/ against the frozen prototype (git show 00050cf:research/master/open-search-20260923/verify_rational_packing.py and test_verifier.py) and the proved repairs (${R03}/admission-audit/, ${R03}/resolve/admission-audit-f0..f3/, ${R03}/resolve/adversary-admit-f0/). Every hunk must map to a finding; no weakening of geometry or comparator; strict grammar, pinned U digest, exits 0/1/2, tests effective under -O (run them with python -O too, to prove they still fail on mutations); run all controls and mutations and the dual-checker disagreement script. Verdict per item SOUND/REPAIRABLE/FAILED. Write your report in ${WT}/${RUN}/admission-release-check/ (create it). Author summary: ${JSON.stringify(rel.summary)}`, { label: 'admission-release-check', phase: 'Adversaries for new statements', schema: AUDIT_SCHEMA, effort: 'high' })
    return { key: 'admission-release', result: rel, check: chk }
  },
])
return { out }
