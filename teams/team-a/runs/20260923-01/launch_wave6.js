export const meta = {
  name: 'team-a-run-20260923-01-wave6',
  description: 'Team A run 20260923-01 wave 6: seven parallel shards finishing the certified C14 (R14 AND X14) tiling, then a merge verified by the non-author kernel',
  phases: [
    { title: 'C14 shards', detail: '4 constant-hole shards (8 open orbits) + 3 moving-hole shards (95 open orbits)' },
    { title: 'Merge and non-author verification', detail: 'c14-merge' },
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



const SHARDS = [{"name": "const-0", "kind": "constant", "si": [3, 20]}, {"name": "const-1", "kind": "constant", "si": [12, 19]}, {"name": "const-2", "kind": "constant", "si": [10, 15]}, {"name": "const-3", "kind": "constant", "si": [13, 18]}, {"name": "moving-0", "kind": "moving", "si": [0, 4, 12, 14, 21, 28, 34, 49, 51, 69, 110, 113, 121, 131, 134, 136, 141, 145, 150, 152, 156, 160, 162, 163, 170, 176, 179, 184, 185, 187, 188, 189]}, {"name": "moving-1", "kind": "moving", "si": [3, 8, 16, 26, 31, 32, 33, 42, 50, 66, 75, 77, 111, 112, 120, 123, 133, 140, 142, 144, 148, 154, 155, 157, 159, 167, 169, 172, 175, 178, 186]}, {"name": "moving-2", "kind": "moving", "si": [2, 5, 15, 22, 29, 30, 41, 53, 54, 58, 74, 76, 90, 118, 122, 135, 137, 138, 139, 143, 147, 153, 158, 161, 164, 165, 166, 168, 174, 177, 182, 183]}]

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

WAVE 6 of run 20260923-01. Immutable input: commit 08b11ad (large certificate sets kept local, listed in ${WT}/${RUN}/LARGE_CERT_MANIFEST.json).
ASSIGNMENT (C14 shard ${s.name}): finish the certified R14 AND X14 tiling for the ${s.kind}-hole structures si in [${s.si.join(',')}] of c14-struct-decide (these are the only structures you touch; other shards own the rest).
Your directory: ${WT}/${RUN}/c14-shards/${s.name}/ (create it). Your brief: ${WT}/${RUN}/c14-shards/BRIEF.md (read it fully and follow it). ${s.kind === 'moving' ? 'Moving-hole levels are msingles/mpairs/mtriples (and coupled variants if the driver has them); read c14x_run.py for the exact level names.' : 'Constant-hole levels: pairs, cpairs --labels, triples, ctriples.'} Write SHARD.txt early and keep it updated; your structured output must contain the full report text.`
}

phase('C14 shards')
const shardResults = await parallel(SHARDS.map(s => () =>
  agent(shardPrompt(s), { label: `c14-shard:${s.name}`, phase: 'C14 shards', schema: SHARD_SCHEMA, effort: 'high' })
    .then(r => ({ shard: s.name, si: s.si, result: r }))))
const got = shardResults.filter(Boolean)
log(`shards returned: ${got.length}/${SHARDS.length}`)
for (const g of got) {
  const st = (g.result && g.result.per_structure) || []
  log(`${g.shard}: ` + st.map(x => `${x.si}:${x.status}`).join(' '))
}

phase('Merge and non-author verification')
const merge = await agent(`${RULES}

WAVE 6 of run 20260923-01, merge step. Immutable input: commit 08b11ad plus the seven shard directories ${WT}/${RUN}/c14-shards/*/ (just finished; their summaries: ${JSON.stringify(got.map(g => ({ shard: g.shard, si: g.si, per_structure: g.result && g.result.per_structure, verifier: g.result && g.result.verifier_result })))}).
ASSIGNMENT (c14-merge): your directory ${WT}/${RUN}/c14-merge/; your brief ${WT}/${RUN}/c14-merge/BRIEF.md (read fully). Your structured output must contain the full report text.`, { label: 'c14-merge', phase: 'Merge and non-author verification', schema: MERGE_SCHEMA, effort: 'xhigh' })

return { shards: got, merge }
