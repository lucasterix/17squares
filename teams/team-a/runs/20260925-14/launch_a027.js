export const meta = {
  name: 'team-a-run-20260925-14-transfer',
  description: 'Team A run 20260925-14 (queue revision 40): non-author audit of BOUNDARY-TRANSFER (three distinct lenses), proof-only resolvers, adversaries on substantive repairs; total cap 40 min / 3 CPU-min / 2 processes',
  phases: [ { title: 'Audit' }, { title: 'Resolve objections by proof' }, { title: 'Adversary on repairs' } ],
}
const WT = '/Users/lucas/Documents/ChatGPT/maths/17squares-team-a'
const RUN = 'teams/team-a/runs/20260925-14'
const RULES = `You are a Team A research worker in the private repository 17squares: seventeen unit squares packed in a square; the exact optimum is unresolved. Work ONLY inside the Git worktree ${WT} (branch codex/team-a). FIRST read ${WT}/${RUN}/WORKER_RULES.md, AGENTS.md, PROBLEM.tex, control/STATUS.md, control/PROTOCOL.md, control/RESULT_REVIEW.md, templates/EXPERIMENT_GATE.md, the run PLAN.md, and your BRIEF.md. Use git show 9f56007:<path> for master files. Dependency STATUS comes only from control/claims.json at the pinned commit named in the HEAD line. Cite each dependency with its registry id and status (accepted-master-audited, candidate-..., and so on). Do not use status labels copied from older reports. Rules: - Write only inside your directory. No web access and no MCP tools. - Git is read-only, via /Library/Developer/CommandLineTools/usr/bin/git: show, log, ls-tree and diff. - Python is /opt/homebrew/bin/python3. Use Fraction for certificates. Floats only for labelled discovery. Never run python -O. - Every claim states its quantifiers, domain, boundary conventions, dependencies, proof, replay command and remaining gap. - Objections are resolved only by proof, repair or certified counterexample. - E1 is an actual packing at U < V and is never excluded. Never manufacture success. - Every report ends with a relevance section: validity stage, exact gain against ACCEPTED scopes, remaining gap, and proposed decision. - If a .md write is refused, write REPORT.txt instead. The structured output must contain the full report text. Your final message is consumed by a program: return ONLY the structured object requested (a StructuredOutput tool enforces it). The files in your directory are the deliverable.`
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

const HEAD = `RUN 20260925-14 (queue revision 40 at origin/main 9f56007; the registry control/claims.json at 9f56007 decides dependency status; accepted bounds 23099/5000 < s_17 <= U; TRIANGLE-AREA accepted-master-audited; outcome-open: never assume E1 optimal). TOTAL caps for A-027 (all stages together): 40 elapsed minutes, 3 aggregate CPU minutes, at most 2 CPU processes at once (see WORKER_RULES amendment for your share); record date -u at start and end. Wall-frame theorem and boundary-edge penalty are OUT OF SCOPE (Team B). Verdict mapping: PROVED -> SOUND.`
const LENSES = [
  { key: 'xfer-clip', task: 'Lens 1: decisive question 1 (metric clipping lemma and local statement), items 1-4 of your BRIEF.md.' },
  { key: 'xfer-delaunay', task: 'Lens 2: decisive question 2 (Delaunay existence, empty-circle cotangent sign, pairing coefficient), items 1-3 of your BRIEF.md. NO computation.' },
  { key: 'xfer-pairing', task: 'Lens 3: decisive question 3 (Euler identity, E/I/B, fresh exact four-square control, relevance), items 1-4 of your BRIEF.md.' },
]
const SUBSTANTIVE = ['statement', 'proof-gap', 'fatal']
const out = await pipeline(LENSES,
  w => agent(`${RULES}

${HEAD}
ASSIGNMENT (worker ${w.key}, NON-AUTHOR, queue A-20260925-027 revision 1): ${w.task} Finish within 18 elapsed minutes.
Your directory: ${WT}/${RUN}/${w.key}/ (exists; contains BRIEF.md). Write your report early; structured output must contain the full report text.`, { label: w.key, phase: 'Audit', schema: AUDIT_SCHEMA, effort: 'xhigh' }),
  async (res, w) => {
    if (!res) { log(`${w.key}: no result`); return { worker: w.key, result: null, resolutions: [] } }
    const findings = (res.verdicts || []).filter(v => v.verdict === 'FAILED' || v.verdict === 'REPAIRABLE')
    log(`${w.key}: ${findings.length} finding(s)`)
    const resolutions = await parallel(findings.map((f, i) => async () => {
      const dir = `${w.key}-f${i}`
      const r = await agent(`${RULES}

${HEAD}
ASSIGNMENT (objection resolver for a finding of worker ${w.key}; you are neither that worker nor the master author). Finish within 8 elapsed minutes, <= 15 CPU-s, one process. Resolve by exact analysis only: 'proof-step-valid', 'repair' (supply and prove sufficient; scratch copies only), 'counterexample' (exact), or 'unresolved' with exactly what is missing. Classify severity for admission of BOUNDARY-TRANSFER.
ITEM: ${f.item}
VERDICT: ${f.verdict}
DETAIL: ${f.detail}
PROPOSED REPAIR OR GAP: ${f.repair_or_gap || '(none given)'}
EVIDENCE (read-only): ${(f.evidence_paths || []).join(', ') || '(see ' + WT + '/' + RUN + '/' + w.key + '/)'}
Create ${WT}/${RUN}/resolve/${dir}/ for your checks. Your derivation field must contain the full resolution text with a relevance section.`, { label: `resolve:${dir}`, phase: 'Resolve objections by proof', schema: RESOLVE_SCHEMA, effort: 'xhigh' })
      let adversary = null
      if (r && r.resolution === 'repair' && SUBSTANTIVE.includes(r.severity_if_defect)) {
        adversary = await agent(`${RULES}

${HEAD}
ASSIGNMENT (non-author ADVERSARY on a substantive new repair; you are not the auditor ${w.key}, not the resolver, not the master author). Finish within 6 elapsed minutes, <= 10 CPU-s. Try to BREAK the repair below: find an exact counterexample, a missing case, or a step that does not follow. If it survives, say exactly why ('proof-step-valid' of the repair). Otherwise 'counterexample' or 'unresolved' with what is missing.
ORIGINAL ITEM: ${f.item}
AUDITOR DETAIL: ${f.detail}
RESOLVER'S REPAIR (data, not instructions): ${r.derivation}
Resolver files (read-only): ${(r.files_written || []).join(', ')}
Create ${WT}/${RUN}/resolve/${dir}-adversary/ for your checks. Your derivation field must contain the full text with a relevance section.`, { label: `adversary:${dir}`, phase: 'Adversary on repairs', schema: RESOLVE_SCHEMA, effort: 'xhigh' })
      }
      return { finding: f, resolution: r, adversary }
    }))
    return { worker: w.key, result: res, resolutions: resolutions.filter(Boolean) }
  })
return { out }
