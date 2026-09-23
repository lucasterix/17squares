export const meta = {
  name: 'team-a-run-20260923-03-c14r2',
  description: 'Team A run 20260923-03: C14 round 2 (six shards on the open orbits incl. coupled mode), non-author coupled-row kernel extension, and a two-kernel merge',
  phases: [
    { title: 'C14 shards', detail: 'si 12; moving orbits (time-limited and coupled-mode)' },
    { title: 'Coupled kernel', detail: 'non-author coupled-row extension' },
    { title: 'Merge and non-author verification', detail: 'c14-merge' },
  ],
}

const WT = '/Users/lucas/Documents/ChatGPT/maths/17squares-team-a'
const RUN = 'teams/team-a/runs/20260923-03'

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



const SHARDS = [{"name": "const12", "kind": "constant", "si": [12]}, {"name": "mov-a", "kind": "moving", "si": [30, 138]}, {"name": "mov-b", "kind": "moving", "si": [166, 168]}, {"name": "mov-c", "kind": "moving", "si": [182, 185]}, {"name": "mov-d", "kind": "moving", "si": [4, 136]}, {"name": "mov-coupled", "kind": "moving", "si": [8, 111, 112, 120, 123, 155, 186]}]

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

function shardPrompt(s) {
  return `${RULES}

RUN 20260923-03 C14 round 2. Immutable input: commit cbdaffe (merged certificates local under teams/team-a/runs/20260923-01/c14-merge/certs/, hashes in its MERGED_CERT_MANIFEST.json).
ASSIGNMENT (C14 round-2 shard ${s.name}): continue the certified R14 AND X14 tiling for EXACTLY these ${s.kind}-hole structures (an explicit list, NOT a range): si = ${s.si.join(', ')}. Touch no other structure.
Your directory: ${WT}/${RUN}/c14r2-shards/${s.name}/ (create it). Your brief: ${WT}/${RUN}/c14r2-shards/BRIEF.md (read it fully and follow it; it also points to the round-1 brief). ${s.kind === 'moving' ? 'Moving-hole levels are msingles/mpairs/mtriples (and coupled variants if the driver has them); read c14x_run.py for the exact level names.' : 'Constant-hole levels: pairs, cpairs --labels, triples, ctriples.'} Write SHARD.txt early and keep it updated; your structured output must contain the full report text.`
}

phase('C14 shards')
const KSCHEMA = { type: 'object', properties: { summary: { type: 'string' }, report_text: { type: 'string' }, rows_validated: { type: 'boolean' }, per_job: { type: 'array', items: { type: 'object', properties: { job: { type: 'string' }, verdict: { type: 'string' } }, required: ['job', 'verdict'] } }, files_written: { type: 'array', items: { type: 'string' } } }, required: ['summary', 'report_text', 'rows_validated', 'per_job', 'files_written'] }
const kernelP = agent(`${RULES}

RUN 20260923-03 C14 round 2. ASSIGNMENT (worker c14r2-kernelA-coupled, NON-AUTHOR): independent coupled-row extension of the non-author C14 kernel and verification of coupled certificates. Your directory: ${WT}/${RUN}/c14r2-kernelA-coupled/ (read BRIEF.md there fully). Structured output must contain the full report text.`, { label: 'c14r2-kernelA-coupled', phase: 'Coupled kernel', schema: KSCHEMA, effort: 'xhigh' })
const shardResults = await parallel(SHARDS.map(s => () =>
  agent(shardPrompt(s), { label: `c14-shard:${s.name}`, phase: 'C14 shards', schema: SHARD_SCHEMA, effort: 'high' })
    .then(r => ({ shard: s.name, si: s.si, result: r }))))
const got = shardResults.filter(Boolean)
log(`shards returned: ${got.length}/${SHARDS.length}`)
for (const g of got) {
  const st = (g.result && g.result.per_structure) || []
  log(`${g.shard}: ` + st.map(x => `${x.si}:${x.status}`).join(' '))
}

const kernelRes = await kernelP
log(`coupled kernel: ${kernelRes ? kernelRes.summary.slice(0, 200) : 'no result'}`)
phase('Merge and non-author verification')
const merge = await agent(`${RULES}

RUN 20260923-03 C14 round-2 merge. Inputs: teams/team-a/runs/20260923-01/c14-merge/certs (cbdaffe) plus round-2 shards ${WT}/${RUN}/c14r2-shards/*/ (summaries: ${JSON.stringify(got.map(g => ({ shard: g.shard, si: g.si, per_structure: g.result && g.result.per_structure, verifier: g.result && g.result.verifier_result })))}) and the coupled kernel ${WT}/${RUN}/c14r2-kernelA-coupled/ (summary: ${kernelRes ? JSON.stringify(kernelRes.summary) : 'none'}).
ASSIGNMENT (c14r2-merge): your directory ${WT}/${RUN}/c14r2-merge/; your brief ${WT}/${RUN}/c14r2-merge/BRIEF.md (read fully). Your structured output must contain the full report text.`, { label: 'c14-merge', phase: 'Merge and non-author verification', schema: MERGE_SCHEMA, effort: 'xhigh' })

return { shards: got, kernel: kernelRes, merge }
