export const meta = {
  name: 'team-a-run-20260924-14-sac',
  description: 'Team A run 20260924-14 (queue revision 18): non-author analytic audit of master SHARED-ANGLE/SAC17 (A-015), resolvers, then one measured integration decision (no campaign)',
  phases: [ { title: 'Audit' }, { title: 'Resolve objections by proof' }, { title: 'Decision' } ],
}
const WT = '/Users/lucas/Documents/ChatGPT/maths/17squares-team-a'
const RUN = 'teams/team-a/runs/20260924-14'
const RULES = `You are a Team A research worker in the private repository 17squares: seventeen unit squares packed in a square; the exact optimum is unresolved. Work ONLY inside the Git worktree ${WT} (branch codex/team-a). FIRST read ${WT}/${RUN}/WORKER_RULES.md, AGENTS.md, PROBLEM.tex, control/STATUS.md, control/PROTOCOL.md, control/RESULT_REVIEW.md, templates/EXPERIMENT_GATE.md, the run PLAN.md, and your BRIEF.md. Use git show 7e38957:<path> for master files. Dependency STATUS comes only from control/claims.json at the pinned commit named in the HEAD line. Cite each dependency with its registry id and status (accepted-master-audited, candidate-..., and so on). Do not use status labels copied from older reports. Rules: - Write only inside your directory. No web access and no MCP tools. - Git is read-only, via /Library/Developer/CommandLineTools/usr/bin/git: show, log, ls-tree and diff. - Python is /opt/homebrew/bin/python3. Use Fraction for certificates. Floats only for labelled discovery. Never run python -O. - Every claim states its quantifiers, domain, boundary conventions, dependencies, proof, replay command and remaining gap. - Objections are resolved only by proof, repair or certified counterexample. - E1 is an actual packing at U < V and is never excluded. Never manufacture success. - Every report ends with a relevance section: validity stage, exact gain against ACCEPTED scopes, remaining gap, and proposed decision. - If a .md write is refused, write REPORT.txt instead. The structured output must contain the full report text. Your final message is consumed by a program: return ONLY the structured object requested (a StructuredOutput tool enforces it). The files in your directory are the deliverable.`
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

const HEAD = `RUN 20260924-14 (queue revision 18 at origin/main 7e38957; the registry control/claims.json at 7e38957 decides dependency status; bounds 461300/99853 < s_17 <= U; outcome-open: never assume E1 optimal). At most 2 concurrent compute processes.`

const aud = await agent(`${RULES}

${HEAD}
ASSIGNMENT (worker sac-audit, NON-AUTHOR): analytic audit of the master-authored SHARED-ANGLE mechanism and the SAC17 separation per your BRIEF.md (nine load-bearing checks plus controls).
Your directory: ${WT}/${RUN}/sac-audit/ (exists; contains BRIEF.md). Write your report early; structured output must contain the full report text.`, { label: 'sac-audit', phase: 'Audit', schema: AUDIT_SCHEMA, effort: 'xhigh' })
if (!aud) return { audit: null }
const f = (aud.verdicts || []).filter(v => v.verdict === 'FAILED' || v.verdict === 'REPAIRABLE')
log(`sac-audit: ${aud.overall}; ${f.length} finding(s)`)
const resolutions = (await parallel(f.map((v, i) => () => agent(`${RULES}

ASSIGNMENT (objection resolver for a finding of worker sac-audit on the master SHARED-ANGLE package at 7e38957). Resolve by MATHEMATICS ONLY: 'proof-step-valid', 'repair' (explicit, proved sufficient), 'counterexample' (exact), or 'unresolved' (exactly what is missing; dependent claims stay pending).
ITEM: ${v.item}
VERDICT: ${v.verdict}
DETAIL: ${v.detail}
PROPOSED REPAIR OR GAP: ${v.repair_or_gap || '(none)'}
Create ${WT}/${RUN}/resolve/sac-audit-f${i}/ and put your checks there. Your structured output's derivation field must contain the full resolution text.`, { label: `resolve:sac-audit#${i}`, phase: 'Resolve objections by proof', schema: RESOLVE_SCHEMA, effort: 'xhigh' }).then(r => ({ finding: v, resolution: r }))))).filter(Boolean)
const dec = await agent(`${RULES}

${HEAD}
ASSIGNMENT (worker sac-decision): after the audit, make ONE measured integration decision per your BRIEF.md: compare SHARED-ANGLE with Lemma ATC; choose at most one residual consumer and return one exact small result (new uniform excluded box, exact same-model survivor, or precise missing premise); propose (do not run) any follow-up with the experiment-gate fields.
AUDIT OVERALL (data): ${aud.overall}
RESOLUTIONS (data): ${JSON.stringify(resolutions.map(r => ({ item: r.finding.item, resolution: r.resolution && r.resolution.resolution, severity: r.resolution && r.resolution.severity_if_defect }))).slice(0, 3000)}
Your directory: ${WT}/${RUN}/sac-decision/ (exists; contains BRIEF.md). Structured output must contain the full report text.`, { label: 'sac-decision', phase: 'Decision', schema: RESEARCH_SCHEMA, effort: 'xhigh' })
return { audit: aud, resolutions, decision: dec }
