export const meta = {
  name: 'team-a-run-20260925-12-wallshadow',
  description: 'Team A run 20260925-12 (queue revision 38): bounded non-author audit of WALL-SHADOW (two distinct lenses) with proof-only resolvers; hard cap 20 min / 2 CPU-min',
  phases: [ { title: 'Audit' }, { title: 'Resolve objections by proof' } ],
}
const WT = '/Users/lucas/Documents/ChatGPT/maths/17squares-team-a'
const RUN = 'teams/team-a/runs/20260925-12'
const RULES = `You are a Team A research worker in the private repository 17squares: seventeen unit squares packed in a square; the exact optimum is unresolved. Work ONLY inside the Git worktree ${WT} (branch codex/team-a). FIRST read ${WT}/${RUN}/WORKER_RULES.md, AGENTS.md, PROBLEM.tex, control/STATUS.md, control/PROTOCOL.md, control/RESULT_REVIEW.md, templates/EXPERIMENT_GATE.md, the run PLAN.md, and your BRIEF.md. Use git show 0f87e23:<path> for master files. Dependency STATUS comes only from control/claims.json at the pinned commit named in the HEAD line. Cite each dependency with its registry id and status (accepted-master-audited, candidate-..., and so on). Do not use status labels copied from older reports. Rules: - Write only inside your directory. No web access and no MCP tools. - Git is read-only, via /Library/Developer/CommandLineTools/usr/bin/git: show, log, ls-tree and diff. - Python is /opt/homebrew/bin/python3. Use Fraction for certificates. Floats only for labelled discovery. Never run python -O. - Every claim states its quantifiers, domain, boundary conventions, dependencies, proof, replay command and remaining gap. - Objections are resolved only by proof, repair or certified counterexample. - E1 is an actual packing at U < V and is never excluded. Never manufacture success. - Every report ends with a relevance section: validity stage, exact gain against ACCEPTED scopes, remaining gap, and proposed decision. - If a .md write is refused, write REPORT.txt instead. The structured output must contain the full report text. Your final message is consumed by a program: return ONLY the structured object requested (a StructuredOutput tool enforces it). The files in your directory are the deliverable.`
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

const HEAD = `RUN 20260925-12 (queue revision 38 at origin/main 0f87e23; the registry control/claims.json at 0f87e23 decides dependency status; accepted bounds 23099/5000 < s_17 <= U (EXT46198 accepted-master-audited); outcome-open: never assume E1 optimal). HARD CAPS for the whole A-025 assignment: 20 elapsed minutes and 2 aggregate CPU minutes; your own computation <= 30 CPU-s in one process; record date -u at start and end. Verdict mapping: PROVED -> SOUND.`
const LENSES = [
  { key: 'shadow-chord', effort: 'xhigh', mins: 9, task: 'Lens 1: the continuum low-chord lemma for all orientations and its use in the augmentation implication (items 1-3 of your BRIEF.md).' },
  { key: 'shadow-disjoint', effort: 'xhigh', mins: 9, task: 'Lens 2: disjointness, nearest-wall ties, D4/counting, finite rectangle formulation, fresh positive control and all-parameter shadow-in-E containment (items 1-6 of your BRIEF.md).' },
]
const out = await pipeline(LENSES,
  w => agent(`${RULES}

${HEAD}
ASSIGNMENT (worker ${w.key}, NON-AUTHOR, queue A-20260925-025 revision 1): ${w.task} Finish within ${w.mins} elapsed minutes.
Your directory: ${WT}/${RUN}/${w.key}/ (exists; contains BRIEF.md). Write your report early; structured output must contain the full report text.`, { label: w.key, phase: 'Audit', schema: AUDIT_SCHEMA, effort: w.effort }),
  async (res, w) => {
    if (!res) { log(`${w.key}: no result`); return { worker: w.key, result: null, resolutions: [] } }
    const findings = (res.verdicts || []).filter(v => v.verdict === 'FAILED' || v.verdict === 'REPAIRABLE')
    log(`${w.key}: ${findings.length} finding(s)`)
    const resolutions = await parallel(findings.map((f, i) => () =>
      agent(`${RULES}

${HEAD}
ASSIGNMENT (objection resolver for a finding of worker ${w.key}; you are neither that worker nor the master author). Finish within 6 elapsed minutes, <= 20 CPU-s. Resolve by exact analysis only: 'proof-step-valid', 'repair' (supply and prove sufficient; scratch copies only), 'counterexample' (exact), or 'unresolved' with exactly what is missing. Classify severity for admission of WALL-SHADOW / WALL-SHADOW-462-CEILING.
ITEM: ${f.item}
VERDICT: ${f.verdict}
DETAIL: ${f.detail}
PROPOSED REPAIR OR GAP: ${f.repair_or_gap || '(none given)'}
EVIDENCE (read-only): ${(f.evidence_paths || []).join(', ') || '(see ' + WT + '/' + RUN + '/' + w.key + '/)'}
Create ${WT}/${RUN}/resolve/${w.key}-f${i}/ for your checks. Your derivation field must contain the full resolution text with a relevance section.`, { label: `resolve:${w.key}#${i}`, phase: 'Resolve objections by proof', schema: RESOLVE_SCHEMA, effort: 'high' })
        .then(r => ({ finding: f, resolution: r }))))
    return { worker: w.key, result: res, resolutions: resolutions.filter(Boolean) }
  })
return { out }
