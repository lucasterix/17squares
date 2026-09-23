export const meta = {
  name: 'team-a-run-20260923-04-c14',
  description: 'Team A run 20260923-04: resume C14 round 2 (4 shards + non-author coupled kernel), si-20 strengthened tiling, LOST resolver, then a two-kernel merge',
  phases: [ { title: 'C14 shards' }, { title: 'Coupled kernel' }, { title: 'si-20 tiling' }, { title: 'Resolve objections by proof' }, { title: 'Adversaries for new statements' }, { title: 'Merge' } ],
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

const SHARD_SCHEMA = { type: 'object', properties: {
  summary: { type: 'string' },
  report_text: { type: 'string' },
  per_structure: { type: 'array', items: { type: 'object', properties: {
    si: { type: 'integer' }, status: { type: 'string', enum: ['closed', 'partial', 'open'] },
    open_multisets_remaining: { type: 'integer' }, obstacle: { type: 'string' } }, required: ['si', 'status'] } },
  code_changes: { type: 'string' },
  verifier_result: { type: 'string' },
  witnesses: { type: 'array', items: { type: 'string' } },
  resume_command: { type: 'string' },
  files_written: { type: 'array', items: { type: 'string' } },
}, required: ['summary', 'report_text', 'per_structure', 'verifier_result', 'files_written'] }

const MERGE_SCHEMA = { type: 'object', properties: {
  summary: { type: 'string' },
  report_text: { type: 'string' },
  constant_orbits_excluded: { type: 'integer' },
  moving_orbits_excluded: { type: 'integer' },
  kernels_agree: { type: 'boolean' },
  disagreements: { type: 'array', items: { type: 'string' } },
  remaining_open: { type: 'string' },
  files_written: { type: 'array', items: { type: 'string' } },
}, required: ['summary', 'report_text', 'constant_orbits_excluded', 'moving_orbits_excluded', 'kernels_agree', 'remaining_open', 'files_written'] }

const KSCHEMA = { type: 'object', properties: { summary: { type: 'string' }, report_text: { type: 'string' }, rows_validated: { type: 'boolean' }, per_job: { type: 'array', items: { type: 'object', properties: { job: { type: 'string' }, verdict: { type: 'string' } }, required: ['job', 'verdict'] } }, files_written: { type: 'array', items: { type: 'string' } } }, required: ['summary', 'report_text', 'rows_validated', 'per_job', 'files_written'] }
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
Re-derive each statement from the definitions and the cited inherited results (TOKEN_STRUCTURE.tex, SAME_CELL.tex, STRUCT.md and their audits), replay every certificate and witness with your OWN Fraction code (do not import the worker's code; you may read it), attempt exact counterexamples, check boundary conventions, quantifiers, relaxation direction (packing implies relaxation), safe rounding, conditional labels, and the E1 control. Verdict per statement: SOUND / GAP (exact repair) / REFUTED (exact counterexample) / UNVERIFIED. Create ${WT}/${RUN}/xaudit-${w.key.split('/').pop()}/ and write your report and checkers there; your structured output must contain the full report text.`
}


const SHARDS = [
  { name: 'const12', kind: 'constant', si: [12] },
  { name: 'mov-a', kind: 'moving', si: [30, 138] },
  { name: 'mov-d', kind: 'moving', si: [4, 136] },
  { name: 'mov-coupled', kind: 'moving', si: [8, 111, 112, 120, 123, 155, 186] },
]
const R03 = `${WT}/teams/team-a/runs/20260923-03`
const LOSTF = JSON.parse("{\"item\": \"TEAM-A-R04-C14O20-LOST\", \"verdict\": \"GAP\", \"detail\": \"Own exact replay (xv_lost.py and xv_witness.py) with independent formulas: a Lipschitz cover for L5 and my own line greedy for L4. L1 is reproduced exactly: cores 12-21 overlap by 0.01224-0.01272 at all 8. L3 is reproduced exactly: 4-6 pairs, -0.00885 to -0.00974. L4 is reproduced exactly: 484-781 infeasible lines per axis, the same counts per witness. L5 is reproduced exactly: complete cover. T-T separation is exact in the relaxation. The L2 wording is false: the claim says S1 fails on 14 pairs at each of the 8 witnesses, but the true counts are 14/14/13/14 (H1H1 mm/mp/pm/pp) and 13/14/11/13 (H2H2 mm/mp/pm/pp). The producer's own log agrees with my counts. This is a diagnostic claim and excludes nothing.\", \"repair_or_gap\": \"Counterexample to the wording: w20_H2H2_pm_coupled.json has only 11 S1-violating pairs, and w20_H1H1_pm_coupled.json has 13. Repair: 'S1 fails on 11-14 pairs (14 at H1H1 pp, mm, mp and H2H2 mp; 13 at H1H1 pm and H2H2 pp, mm; 11 at H2H2 pm)'.\", \"evidence_paths\": [\"teams/team-a/runs/20260923-03/xaudit-c14-orbit20/xv_lost.py\", \"teams/team-a/runs/20260923-03/xaudit-c14-orbit20/xv_witness.py\", \"teams/team-a/runs/20260923-03/xaudit-c14-orbit20/out/lost.log\", \"teams/team-a/runs/20260923-03/xaudit-c14-orbit20/out/witness.log\"]}")

function shardPrompt(s) {
  return `${RULES}

RUN 20260923-04 (queue revision 4 at be99299; master ACCEPTED WP147, CM9, F15 via I-X, RC1; outcome-open: never assume E1 optimal). Read ${WT}/${RUN}/WORKER_RULES.md and ${WT}/${RUN}/PLAN.md.
ASSIGNMENT (RESUME C14 round-2 shard ${s.name}, interrupted by the weekly usage limit): continue the certified R14 AND X14 tiling for EXACTLY these ${s.kind}-hole structures (explicit list, NOT a range): si = ${s.si.join(', ')}.
Your directory (EXISTING, keep and extend it): ${R03}/c14r2-shards/${s.name}/. First read its INTERRUPTED.md, SHARD.txt/REPORT.txt and logs, and the round-2 brief ${R03}/c14r2-shards/BRIEF.md (and the round-1 brief it cites). Do not redo completed jobs (the driver summaries let you skip them). --procs 2 at most; long jobs in the background with checkpoints; stop cleanly after about 5 h of wall time with a resume command. Structured output must contain the full report text.`
}

phase('C14 shards')
const kernelP = agent(`${RULES}

RUN 20260923-04 (queue revision 4 at be99299; master ACCEPTED WP147, CM9, F15 via I-X, RC1; outcome-open: never assume E1 optimal). Read ${WT}/${RUN}/WORKER_RULES.md and ${WT}/${RUN}/PLAN.md.
ASSIGNMENT (RESUME c14r2-kernelA-coupled, NON-AUTHOR, interrupted by the weekly limit): finish the independent coupled-row derivation and kernel extension, validate it, and verify every coupled certificate: the 8 si-20 cpairs in teams/team-a/runs/20260923-01/c14-merge/certs, mov-c's 36 mcpairs (si 185) in ${R03}/c14r2-shards/mov-c/certs, and any coupled jobs of the resumed shards and of ${WT}/${RUN}/c14-orbit20-2/ available at your end (S1-augmented rows: verify only if your derivation covers S1; otherwise report unsupported).
Your directory (EXISTING, keep and extend it): ${R03}/c14r2-kernelA-coupled/. Read INTERRUPTED.md, DERIVATION.md, your code and BRIEF.md there first. Structured output must contain the full report text.`, { label: 'c14r2-kernelA-coupled', phase: 'Coupled kernel', schema: KSCHEMA, effort: 'xhigh' })

const orbitP = (async () => {
  const res = await agent(`${RULES}

RUN 20260923-04 (queue revision 4 at be99299; master ACCEPTED WP147, CM9, F15 via I-X, RC1; outcome-open: never assume E1 optimal). Read ${WT}/${RUN}/WORKER_RULES.md and ${WT}/${RUN}/PLAN.md.
ASSIGNMENT (worker c14-orbit20-2): complete the certified tiling of R14 AND X14 + S1 for si 20; tasks 1-3 of your BRIEF.md.
Your directory: ${WT}/${RUN}/c14-orbit20-2/ (contains BRIEF.md). Structured output must contain the full report text.`, { label: 'c14-orbit20-2', phase: 'si-20 tiling', schema: RESEARCH_SCHEMA, effort: 'xhigh' })
  if (!res) return { result: null }
  const cands = (res.exact_statements || []).filter(s => ['PROVED', 'COMPUTED_RIGOROUS', 'CONDITIONAL'].includes(s.status))
  if (!cands.length && !(res.witnesses || []).length) return { result: res, xaudit: null }
  const xa = await agent(xauditPrompt({ key: 'c14-orbit20-2' }, res), { label: 'xaudit:c14-orbit20-2', phase: 'Adversaries for new statements', schema: XAUDIT_SCHEMA, effort: 'xhigh' })
  return { result: res, xaudit: xa }
})()

const resolveP = agent(resolvePrompt(LOSTF, 0, { key: 'xaudit-c14-orbit20' }), { label: 'resolve:xaudit-c14-orbit20#0', phase: 'Resolve objections by proof', schema: RESOLVE_SCHEMA, effort: 'xhigh' })

const shardResults = await parallel(SHARDS.map(s => () =>
  agent(shardPrompt(s), { label: `c14r2-resume:${s.name}`, phase: 'C14 shards', schema: SHARD_SCHEMA, effort: 'high' })
    .then(r => ({ shard: s.name, si: s.si, result: r }))))
const got = shardResults.filter(Boolean)
const kernelRes = await kernelP
log(`shards back: ${got.length}; kernel: ${kernelRes ? kernelRes.summary.slice(0, 160) : 'none'}`)

phase('Merge')
const merge = await agent(`${RULES}

RUN 20260923-04 (queue revision 4 at be99299; master ACCEPTED WP147, CM9, F15 via I-X, RC1; outcome-open: never assume E1 optimal). Read ${WT}/${RUN}/WORKER_RULES.md and ${WT}/${RUN}/PLAN.md.
ASSIGNMENT (c14r2-merge): round-2 merge verified by two kernels. Inputs: teams/team-a/runs/20260923-01/c14-merge/certs (cbdaffe); round-2 shard directories ${R03}/c14r2-shards/*/ including the finished mov-b and mov-c (read their RESULT.md) and the resumed ones (summaries: ${JSON.stringify(got.map(g => ({ shard: g.shard, si: g.si, per_structure: g.result && g.result.per_structure, verifier: g.result && g.result.verifier_result })))}); the coupled kernel ${R03}/c14r2-kernelA-coupled/ (summary: ${kernelRes ? JSON.stringify(kernelRes.summary) : 'none'}).
Your directory: ${R03}/c14r2-merge/ (read BRIEF.md there). Structured output must contain the full report text.`, { label: 'c14r2-merge', phase: 'Merge', schema: MERGE_SCHEMA, effort: 'xhigh' })

const [orbit, lostRes] = await parallel([() => orbitP, () => resolveP])
return { shards: got, kernel: kernelRes, merge, orbit, lostRes }
