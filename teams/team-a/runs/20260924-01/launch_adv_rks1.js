export const meta = {
  name: 'team-a-run-20260924-01-adversary-rks1',
  description: 'Team A run 20260924-01: non-author adversary of TEAM-A-R02-C14RKS1 (generalised reduced S1, Rule 2, obstruction, integration module); proof-based resolvers',
  phases: [ { title: 'Rev-3 audits' }, { title: 'Resolve objections by proof' } ],
}

const WT = '/Users/lucas/Documents/ChatGPT/maths/17squares-team-a'
const RUN = 'teams/team-a/runs/20260924-01'

const RULES = `You are a Team A research worker in the private repository 17squares (seventeen unit squares packed in a square; exact optimum unresolved; recorded bounds 4.5625 <= s_17 <= U ~ 4.67553, V = 11689/2500 > U). Work ONLY inside the Git worktree ${WT} (branch codex/team-a). Do not cd elsewhere; do not read or write anything under /Users/lucas/Documents/ChatGPT/maths/ outside that worktree.
FIRST read, in this order: ${WT}/${RUN}/WORKER_RULES.md, ${WT}/AGENTS.md, ${WT}/PROBLEM.tex, ${WT}/control/STATUS.md, ${WT}/control/PROTOCOL.md, ${WT}/control/claims.json, ${WT}/templates/REPORT.md, ${WT}/templates/claim.example.json, ${WT}/${RUN}/PLAN.md, then the BRIEF.md named below. Those rules are binding: no web or external sources, no MCP tools; write only inside your directory; Git read-only via /Library/Developer/CommandLineTools/usr/bin/git (show, log, ls-tree, diff only; never fetch, checkout, commit, push); Python is /opt/homebrew/bin/python3 (standard library, fractions.Fraction for certificates, floats only for labelled discovery, never python -O, no 'timeout' binary); every claim states quantifiers, domain, boundary conventions, dependencies, proof, replay command and remaining gap; conditional dependencies named explicitly (master-ACCEPTED: WP147, CM9, F15, RC1, H16-R3, scoped C14 foundations; candidates: C14X coverage, C13-TOK, RD-EXT, S1-based closures; TEAM-A-R01-STRUCT, RP4O1 and the fifteen-core closure are candidates); objections are raised with your own derivation and a repair or counterexample attempt, and resolved only by proof, repair or certified counterexample; E1 is an actual packing at U < V and must never be excluded; never manufacture success. Create REPORT.md early and update it after every result. If the harness refuses a .md write, write the same content to REPORT.txt instead; in any case your structured output must contain the full report text (the spawner materializes it). Keep outputs moderate; never print large JSON.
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
  { key: 'adversary-rks1', effort: 'xhigh', task: 'Non-author adversary of TEAM-A-R02-C14RKS1 (c14-rev5-lemmas): generalised reduced S1, Rule 2 / triple cut, the (0101,0202) obstruction points, and the integration module adapters; items 1-4 of your BRIEF.md.' },
]^2, two-rectangle cover with sign-specific F-domains, the m1=m2=1/64 witness) and reduced diagonal S1 for 12:21, plus an exact integration module for the certificate kernels; items 1-3 of your BRIEF.md.' },
]

function auditPrompt(w) {
  return `${RULES}

RUN 20260924-01 (queue revision 5 at origin/main eb7d432; master accepted WP147, CM9, F15, RC1, H16-R3, scoped C14 foundations; outcome-open: never assume E1 optimal). Master inputs via git show f2ed548:<path>. origin/main is NOT merged into this checkout.
ASSIGNMENT (worker ${w.key}): ${w.task}
Your directory: ${WT}/${RUN}/${w.key}/ (exists; contains BRIEF.md; read it fully; also PLAN.md and WORKER_RULES.md of this run). Write your report early; your structured output must contain the full report text.`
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



const out = await pipeline(AUDITS,
  w => agent(auditPrompt(w), { label: w.key, phase: 'Rev-3 audits', schema: AUDIT_SCHEMA, effort: w.effort }),
  async (res, w) => {
    if (!res) { log(`${w.key}: no result`); return { worker: w.key, result: null } }
    const findings = (res.verdicts || []).filter(v => v.verdict === 'FAILED' || v.verdict === 'REPAIRABLE')
    log(`${w.key}: ${res.overall}; ${findings.length} finding(s)`)
    const resolutions = await parallel(findings.map((f, i) => () =>
      agent(resolvePrompt(f, i, w), { label: `resolve:${w.key}#${i}`, phase: 'Resolve objections by proof', schema: RESOLVE_SCHEMA, effort: 'xhigh' })
        .then(r => ({ finding: f, resolution: r }))))
    return { worker: w.key, result: res, resolutions: resolutions.filter(Boolean) }
  })
return { out }
