export const meta = {
  name: 'team-a-run-20260924-13-atc-pilot',
  description: 'Team A run 20260924-13 (queue revision 17): single gated pilot - T-only ATC model on tilt boxes around the si12 (0102,0102;-,-) witness; non-author adversary and resolvers',
  phases: [ { title: 'Pilot' }, { title: 'Adversary' }, { title: 'Resolve objections by proof' } ],
}

const WT = '/Users/lucas/Documents/ChatGPT/maths/17squares-team-a'
const RUN = 'teams/team-a/runs/20260924-13'
const RULES = `You are a Team A research worker in the private repository 17squares: seventeen unit squares packed in a square; the exact optimum is unresolved. Work ONLY inside the Git worktree ${WT} (branch codex/team-a). FIRST read ${WT}/${RUN}/WORKER_RULES.md, AGENTS.md, PROBLEM.tex, control/STATUS.md, control/PROTOCOL.md, control/RESULT_REVIEW.md, templates/EXPERIMENT_GATE.md, the run PLAN.md, and your BRIEF.md. Use git show 708739c:<path> for master files. Dependency STATUS comes only from control/claims.json at the pinned commit named in the HEAD line. Cite each dependency with its registry id and status (accepted-master-audited, candidate-..., and so on). Do not use status labels copied from older reports. Rules: - Write only inside your directory. No web access and no MCP tools. - Git is read-only, via /Library/Developer/CommandLineTools/usr/bin/git: show, log, ls-tree and diff. - Python is /opt/homebrew/bin/python3. Use Fraction for certificates. Floats only for labelled discovery. Never run python -O. - Every claim states its quantifiers, domain, boundary conventions, dependencies, proof, replay command and remaining gap. - Objections are resolved only by proof, repair or certified counterexample. - E1 is an actual packing at U < V and is never excluded. Never manufacture success. - Every report ends with a relevance section: validity stage, exact gain against ACCEPTED scopes, remaining gap, and proposed decision. - If a .md write is refused, write REPORT.txt instead. The structured output must contain the full report text. Your final message is consumed by a program: return ONLY the structured object requested (a StructuredOutput tool enforces it). The files in your directory are the deliverable.`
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

const HEAD = `RUN 20260924-13 (queue revision 17 at origin/main 708739c; the registry control/claims.json at 708739c decides dependency status; bounds 461300/99853 < s_17 <= U; outcome-open: never assume E1 optimal). At most 2 concurrent compute processes; respect the predeclared pilot limit and stop condition in your BRIEF.md.`

const res = await agent(`${RULES}

${HEAD}
ASSIGNMENT (worker atc-pilot): run the single gated pilot per your BRIEF.md: the T-only ATC model on tilt boxes in the named strip around the si12 (0102,0102;-,-) witness tilt. Obey the pilot limit and stop condition exactly; no escalation.
Your directory: ${WT}/${RUN}/atc-pilot/ (exists; contains BRIEF.md). Write your report early; structured output must contain the full report text.`, { label: 'atc-pilot', phase: 'Pilot', schema: RESEARCH_SCHEMA, effort: 'xhigh' })
if (!res) return { pilot: null }
const cands = (res.exact_statements || []).filter(s => ['PROVED', 'COMPUTED_RIGOROUS', 'CONDITIONAL'].includes(s.status))
if (!cands.length && !(res.witnesses || []).length) return { pilot: res, xaudit: null }
const xa = await agent(`${RULES}

${HEAD}
ASSIGNMENT (non-author adversary of worker atc-pilot). Files (read-only): ${(res.files_written || []).join(', ')}.
Claimed statements: ${JSON.stringify(cands).slice(0, 8000)}
Witnesses: ${JSON.stringify(res.witnesses || []).slice(0, 3000)}
Author's weakest step: ${res.adversary_should_attack || '(none)'}
Re-derive the box extension of the T-only ATC method (chord enclosures valid for EVERY tilt in a closed box: convexity/concavity of chord boundaries, offset-end extremes, interval normals for T-T separation, typing boxes), replay the box certificate with your OWN Fraction code (do not import the worker's code), check the cross-pair control boxes are not refuted, try exact counterexamples (a T-only-ATC-feasible point inside a refuted box), and check the stated implication for the si12 job. Verdict per statement: SOUND / GAP / REFUTED / UNVERIFIED. Create ${WT}/${RUN}/xaudit-atc-pilot/ and write your report there; structured output must contain the full report text.`, { label: 'xaudit:atc-pilot', phase: 'Adversary', schema: XAUDIT_SCHEMA, effort: 'xhigh' })
let resolutions = []
if (xa) {
  const f = (xa.verdicts || []).filter(v => v.verdict === 'GAP' || v.verdict === 'REFUTED')
  resolutions = (await parallel(f.map((v, i) => () => agent(`${RULES}

ASSIGNMENT (objection resolver for adversary finding on worker atc-pilot). Resolve by MATHEMATICS ONLY: 'proof-step-valid', 'repair' (explicit, proved sufficient), 'counterexample' (exact), or 'unresolved'.
STATEMENT: ${v.statement_label}
VERDICT: ${v.verdict}
DETAIL: ${v.detail}
PROPOSED REPAIR OR COUNTEREXAMPLE: ${v.repair_or_counterexample || '(none)'}
Create ${WT}/${RUN}/resolve/xaudit-atc-pilot-f${i}/ and put your checks there. Your structured output's derivation field must contain the full resolution text.`, { label: `resolve:atc-pilot#${i}`, phase: 'Resolve objections by proof', schema: RESOLVE_SCHEMA, effort: 'xhigh' }).then(r => ({ finding: v, resolution: r }))))).filter(Boolean)
}
return { pilot: res, xaudit: xa, resolutions }
