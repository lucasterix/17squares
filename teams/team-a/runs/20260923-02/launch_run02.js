export const meta = {
  name: 'team-a-run-20260923-02',
  description: 'Team A run 20260923-02 (queue rev 2): CM9 non-author analytic + replay audits with proof-based resolvers; WP147 analytic cross-audit and an independent sharded continuum replay (kernel -> 6 shards -> merge)',
  phases: [
    { title: 'CM9 and WP147 audits', detail: 'cm9-audit-analytic, cm9-audit-replay, wp147-analytic' },
    { title: 'Resolve objections by proof', detail: 'one resolver per FAILED/REPAIRABLE finding' },
    { title: 'WP147 kernel', detail: 'independent exact checker + validation + split' },
    { title: 'WP147 shards', detail: 'six replay shards of the frozen 147/32 certificate' },
    { title: 'WP147 merge', detail: 'completeness accounting' },
  ],
}

const WT = '/Users/lucas/Documents/ChatGPT/maths/17squares-team-a'
const RUN = 'teams/team-a/runs/20260923-02'

const RULES = `You are a Team A research worker in the private repository 17squares (seventeen unit squares packed in a square; exact optimum unresolved; recorded bounds 4.5625 <= s_17 <= U ~ 4.67553, V = 11689/2500 > U). Work ONLY inside the Git worktree ${WT} (branch codex/team-a). Do not cd elsewhere; do not read or write anything under /Users/lucas/Documents/ChatGPT/maths/ outside that worktree.
FIRST read, in this order: ${WT}/${RUN}/WORKER_RULES.md, ${WT}/AGENTS.md, ${WT}/PROBLEM.tex, ${WT}/control/STATUS.md, ${WT}/control/PROTOCOL.md, ${WT}/control/claims.json, ${WT}/templates/REPORT.md, ${WT}/templates/claim.example.json, ${WT}/${RUN}/PLAN.md, then the BRIEF.md named below. Those rules are binding: no web or external sources, no MCP tools; write only inside your directory; Git read-only via /Library/Developer/CommandLineTools/usr/bin/git (show, log, ls-tree, diff only; never fetch, checkout, commit, push); Python is /opt/homebrew/bin/python3 (standard library, fractions.Fraction for certificates, floats only for labelled discovery, never python -O, no 'timeout' binary); every claim states quantifiers, domain, boundary conventions, dependencies, proof, replay command and remaining gap; conditional dependencies named explicitly (RP3/RP4 and MP6/MP7 Team-A-audited SOUND but not master-accepted; CM9 and WP147 unaudited objects of audit, never dependencies; TEAM-A-R01-STRUCT, RP4O1 and the fifteen-core closure are candidates); objections are raised with your own derivation and a repair or counterexample attempt, and resolved only by proof, repair or certified counterexample; E1 is an actual packing at U < V and must never be excluded; never manufacture success. Create REPORT.md early and update it after every result. If the harness refuses a .md write, write the same content to REPORT.txt instead; in any case your structured output must contain the full report text (the spawner materializes it). Keep outputs moderate; never print large JSON.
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



const AUDITS = [
  { key: 'cm9-audit-analytic', effort: 'xhigh', task: 'Queue A-20260923-004: non-author ANALYTIC audit of master CM9 (NINE_DEGREE_THEOREM.tex at 04b96a7), all seven AUDIT_PROMPT items plus the final theorem, per-lemma SOUND/REPAIRABLE/FAILED with complete repairs or exact counterexamples.' },
  { key: 'cm9-audit-replay', effort: 'high', task: 'Queue A-20260923-004: non-author EXACT REPLAY / geometry audit of CM9 with your own kernel (constants, surplus, w(9deg)^2, extreme-case exact geometry, replay.json axis counterexample, six-offset cancellation, controls).' },
  { key: 'wp147-analytic', effort: 'xhigh', task: 'Queue A-20260923-005: cross-team ANALYTIC audit of WP147 (147/32) items 1-5 and 7 of AUDIT_PROMPT at 04b96a7, with explicit WP-1 analysis on the frozen producer (which paths the default run used; guard list); the pinned-repair resolution is blocked on Team B handoff.' },
]

const KERNEL_SCHEMA = { type: 'object', properties: {
  summary: { type: 'string' }, report_text: { type: 'string' },
  validation_passed: { type: 'boolean' },
  n_top_tasks: { type: 'integer' },
  ranges: { type: 'array', items: { type: 'array', items: { type: 'integer' } } },
  run_command_template: { type: 'string' },
  kernel_hashes: { type: 'array', items: { type: 'string' } },
  files_written: { type: 'array', items: { type: 'string' } },
}, required: ['summary', 'report_text', 'validation_passed', 'n_top_tasks', 'ranges', 'run_command_template', 'files_written'] }

const SHARD_SCHEMA = { type: 'object', properties: {
  summary: { type: 'string' },
  range: { type: 'array', items: { type: 'integer' } },
  tasks_assigned: { type: 'integer' }, tasks_completed: { type: 'integer' },
  failures: { type: 'integer' }, nodes: { type: 'integer' }, min_slack: { type: 'string' },
  failure_details: { type: 'string' },
  outputs: { type: 'array', items: { type: 'string' } },
  files_written: { type: 'array', items: { type: 'string' } },
}, required: ['summary', 'range', 'tasks_assigned', 'tasks_completed', 'failures', 'outputs', 'files_written'] }

const MERGE_SCHEMA = { type: 'object', properties: {
  summary: { type: 'string' }, report_text: { type: 'string' },
  verified: { type: 'boolean' }, coverage_complete: { type: 'boolean' },
  total_failures: { type: 'integer' }, remaining_before_promotion: { type: 'string' },
  files_written: { type: 'array', items: { type: 'string' } },
}, required: ['summary', 'report_text', 'verified', 'coverage_complete', 'total_failures', 'files_written'] }

function auditPrompt(w) {
  return `${RULES}

RUN 20260923-02 (queue revision 2 at origin/main a9e5d06). Master inputs are read with git show 04b96a7:<path>; origin/main is NOT merged into this checkout.
ASSIGNMENT (worker ${w.key}): ${w.task}
Your directory: ${WT}/${RUN}/${w.key}/ (exists; contains BRIEF.md; read it fully and follow it; also read ${WT}/${RUN}/PLAN.md and WORKER_RULES.md). Write your report early; your structured output must contain the full report text.`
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


async function auditChain() {
  return pipeline(AUDITS,
    w => agent(auditPrompt(w), { label: w.key, phase: 'CM9 and WP147 audits', schema: AUDIT_SCHEMA, effort: w.effort }),
    async (res, w) => {
      if (!res) { log(`${w.key}: no result`); return { worker: w.key, result: null } }
      const findings = (res.verdicts || []).filter(v => v.verdict === 'FAILED' || v.verdict === 'REPAIRABLE')
      log(`${w.key}: ${res.overall}; ${findings.length} finding(s) to resolve`)
      const resolutions = await parallel(findings.map((f, i) => () =>
        agent(resolvePrompt(f, i, w), { label: `resolve:${w.key}#${i}`, phase: 'Resolve objections by proof', schema: RESOLVE_SCHEMA, effort: 'xhigh' })
          .then(r => ({ finding: f, resolution: r }))))
      return { worker: w.key, result: res, resolutions: resolutions.filter(Boolean) }
    })
}

async function wpReplayChain() {
  const k = await agent(`${RULES}

RUN 20260923-02. ASSIGNMENT (worker wp147-kernel, queue A-20260923-005 item 6): build and validate an independent exact continuum checker for the frozen WP147 certificate and propose six equal-cost ranges of top tasks.
Your directory: ${WT}/${RUN}/wp147-kernel/ (read BRIEF.md there fully; also PLAN.md and WORKER_RULES.md of the run). Structured output must contain the full report text.`, { label: 'wp147-kernel', phase: 'WP147 kernel', schema: KERNEL_SCHEMA, effort: 'xhigh' })
  if (!k || !k.validation_passed || !(k.ranges || []).length) { log('wp147-kernel: validation not passed or no ranges; shards NOT launched'); return { kernel: k, shards: [], merge: null } }
  log(`wp147-kernel: ${k.n_top_tasks} top tasks; ranges ${JSON.stringify(k.ranges)}`)
  const shards = await parallel(k.ranges.map((r, i) => () => agent(`${RULES}

RUN 20260923-02. ASSIGNMENT (worker wp147-shard-${i}): replay top tasks [${r[0]}, ${r[1]}] (as defined by the kernel) of the frozen 147/32 certificate with the NON-AUTHOR kernel ${WT}/${RUN}/wp147-kernel/ . Command template from the kernel: ${k.run_command_template}
Kernel file hashes to verify first: ${JSON.stringify(k.kernel_hashes || [])}
Your directory: ${WT}/${RUN}/wp147-shards/shard-${i}/ (create it). Brief: ${WT}/${RUN}/wp147-shards/BRIEF.md (read fully).`, { label: `wp147-shard-${i}`, phase: 'WP147 shards', schema: SHARD_SCHEMA, effort: 'medium' })))
  const got = shards.filter(Boolean)
  log(`wp147 shards returned ${got.length}/${k.ranges.length}; failures ${got.reduce((a, s) => a + (s.failures || 0), 0)}`)
  const merge = await agent(`${RULES}

RUN 20260923-02. ASSIGNMENT (worker wp147-merge): completeness accounting of the independent 147/32 replay. Kernel summary: ${JSON.stringify({ n_top_tasks: k.n_top_tasks, ranges: k.ranges, hashes: k.kernel_hashes })}. Shard summaries: ${JSON.stringify(got.map(s => ({ range: s.range, done: s.tasks_completed, of: s.tasks_assigned, failures: s.failures, outputs: s.outputs })))}.
Your directory: ${WT}/${RUN}/wp147-merge/ (read BRIEF.md there). Structured output must contain the full report text.`, { label: 'wp147-merge', phase: 'WP147 merge', schema: MERGE_SCHEMA, effort: 'high' })
  return { kernel: k, shards: got, merge }
}

const [audits, wp] = await parallel([() => auditChain(), () => wpReplayChain()])
return { audits, wp }
