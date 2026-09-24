export const meta = {
  name: 'team-a-run-20260924-20-notch',
  description: 'Team A run 20260924-20 (queue revision 24): non-author audit of master NOTCH theorem, gap budget, three-square cylinder and 4.6743 witness (A-017); resolvers; then one forced-rectangle application on the existing consumer',
  phases: [ { title: 'Audit' }, { title: 'Resolve objections by proof' }, { title: 'Consumer' } ],
}
const WT = '/Users/lucas/Documents/ChatGPT/maths/17squares-team-a'
const RUN = 'teams/team-a/runs/20260924-20'
const RULES = `You are a Team A research worker in the private repository 17squares: seventeen unit squares packed in a square; the exact optimum is unresolved. Work ONLY inside the Git worktree ${WT} (branch codex/team-a). FIRST read ${WT}/${RUN}/WORKER_RULES.md, AGENTS.md, PROBLEM.tex, control/STATUS.md, control/PROTOCOL.md, control/RESULT_REVIEW.md, templates/EXPERIMENT_GATE.md, the run PLAN.md, and your BRIEF.md. Use git show ea72fa9:<path> for master files. Dependency STATUS comes only from control/claims.json at the pinned commit named in the HEAD line. Cite each dependency with its registry id and status (accepted-master-audited, candidate-..., and so on). Do not use status labels copied from older reports. Rules: - Write only inside your directory. No web access and no MCP tools. - Git is read-only, via /Library/Developer/CommandLineTools/usr/bin/git: show, log, ls-tree and diff. - Python is /opt/homebrew/bin/python3. Use Fraction for certificates. Floats only for labelled discovery. Never run python -O. - Every claim states its quantifiers, domain, boundary conventions, dependencies, proof, replay command and remaining gap. - Objections are resolved only by proof, repair or certified counterexample. - E1 is an actual packing at U < V and is never excluded. Never manufacture success. - Every report ends with a relevance section: validity stage, exact gain against ACCEPTED scopes, remaining gap, and proposed decision. - If a .md write is refused, write REPORT.txt instead. The structured output must contain the full report text. Your final message is consumed by a program: return ONLY the structured object requested (a StructuredOutput tool enforces it). The files in your directory are the deliverable.`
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

const HEAD = `RUN 20260924-20 (queue revision 24 at origin/main ea72fa9; the registry control/claims.json at ea72fa9 decides dependency status; bounds 461300/99853 < s_17 <= U; outcome-open: never assume E1 optimal). At most 2 concurrent compute processes; no LP rerun, no campaign.`
const aud = await agent(`${RULES}

${HEAD}
ASSIGNMENT (worker notch-audit, NON-AUTHOR): analytic audit of the master NOTCH theorem, three-square cylinder, gap budget and 4.6743 witness per your BRIEF.md.
Your directory: ${WT}/${RUN}/notch-audit/ (exists; contains BRIEF.md). Write your report early; structured output must contain the full report text.`, { label: 'notch-audit', phase: 'Audit', schema: AUDIT_SCHEMA, effort: 'xhigh' })
if (!aud) return { audit: null }
const f = (aud.verdicts || []).filter(v => v.verdict === 'FAILED' || v.verdict === 'REPAIRABLE')
const resolutions = (await parallel(f.map((v, i) => () => agent(`${RULES}

ASSIGNMENT (objection resolver for a finding of worker notch-audit on the master centre-stars package). Resolve by MATHEMATICS ONLY: 'proof-step-valid', 'repair' (explicit, proved sufficient), 'counterexample' (exact), or 'unresolved'.
ITEM: ${v.item}
VERDICT: ${v.verdict}
DETAIL: ${v.detail}
PROPOSED REPAIR OR GAP: ${v.repair_or_gap || '(none)'}
Create ${WT}/${RUN}/resolve/notch-audit-f${i}/ and put your checks there. Your structured output's derivation field must contain the full resolution text.`, { label: `resolve:notch-audit#${i}`, phase: 'Resolve objections by proof', schema: RESOLVE_SCHEMA, effort: 'xhigh' }).then(r => ({ finding: v, resolution: r }))))).filter(Boolean)
const con = await agent(`${RULES}

${HEAD}
ASSIGNMENT (worker notch-consumer): per your BRIEF.md, only after proof validation, assess ONE justified forced-rectangle application of the NOTCH theorem on the existing consumer-v2 box I_7 x I_8 (XR rectangles); return a concrete inequality with provenance and an exact check, or the precise failed premise. No XR1B-78, no strip expansion, no invented anchors.
NOTCH AUDIT OVERALL (data): ${aud.overall}
RESOLUTIONS (data): ${JSON.stringify(resolutions.map(r => ({ item: r.finding.item, resolution: r.resolution && r.resolution.resolution, severity: r.resolution && r.resolution.severity_if_defect }))).slice(0, 3000)}
Your directory: ${WT}/${RUN}/notch-consumer/ (exists; contains BRIEF.md). Structured output must contain the full report text.`, { label: 'notch-consumer', phase: 'Consumer', schema: RESEARCH_SCHEMA, effort: 'xhigh' })
return { audit: aud, resolutions, consumer: con }
