export const meta = {
  name: 'team-a-run-20260924-02-mom',
  description: 'Team A run 20260924-02 (queue rev 6): bounded non-author MOM audit, conditional full-square continuation + adversary, registry refresh draft',
  phases: [ { title: 'MOM audit' }, { title: 'Resolve objections by proof' }, { title: 'MOM continuation' }, { title: 'Adversaries for new statements' }, { title: 'Registry' } ],
}

const WT = '/Users/lucas/Documents/ChatGPT/maths/17squares-team-a'
const RUN = 'teams/team-a/runs/20260924-02'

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





const REC_SCHEMA = { type: 'object', properties: { recommend_continuation: { type: 'boolean' }, first_target: { type: 'string' } }, required: ['recommend_continuation', 'first_target'] }
const DEL_SCHEMA = { type: 'object', properties: { summary: { type: 'string' }, report_text: { type: 'string' }, files_written: { type: 'array', items: { type: 'string' } } }, required: ['summary', 'report_text', 'files_written'] }
function xauditPrompt(w, res) {
  const stmts = (res.exact_statements || []).filter(s => ['PROVED', 'COMPUTED_RIGOROUS', 'CONDITIONAL'].includes(s.status))
  return `${RULES}

ASSIGNMENT (non-author adversary of worker ${w.key}). Files (read-only): ${(res.files_written || []).join(', ')}.
Claimed statements: ${JSON.stringify(stmts)}
Witnesses: ${JSON.stringify(res.witnesses || [])}
Author's own weakest step: ${res.adversary_should_attack || '(none)'}
Re-derive each statement from the definitions and the cited inherited results (TOKEN_STRUCTURE.tex, SAME_CELL.tex, STRUCT.md and their audits), replay every certificate and witness with your OWN Fraction code (do not import the worker's code; you may read it), attempt exact counterexamples, check boundary conventions, quantifiers, relaxation direction (packing implies relaxation), safe rounding, conditional labels, and the E1 control. Verdict per statement: SOUND / GAP (exact repair) / REFUTED (exact counterexample) / UNVERIFIED. Create ${WT}/${RUN}/xaudit-${w.key.split('/').pop()}/ and write your report and checkers there; your structured output must contain the full report text.`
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




const regP = agent(`${RULES}

RUN 20260924-02 (queue revision 6 at origin/main 14a1856; master accepted WP147, CM9, F15, RC1, H16-R3, scoped C14 foundations; outcome-open). Read ${WT}/${RUN}/WORKER_RULES.md.
ASSIGNMENT (registry-draft): refreshed Team A family registry draft (registry.json + FAMILIES.md) for the spawner to install; bookkeeping only. Your directory: ${WT}/${RUN}/registry-draft/ (read BRIEF.md). Structured output must contain the full report text.`, { label: 'registry-draft', phase: 'Registry', schema: DEL_SCHEMA, effort: 'medium' })

const aud = await agent(`${RULES}

RUN 20260924-02 (queue revision 6 at origin/main 14a1856; master accepted WP147, CM9, F15, RC1, H16-R3, scoped C14 foundations; outcome-open). Read ${WT}/${RUN}/WORKER_RULES.md.
ASSIGNMENT (mom-audit, NON-AUTHOR, queue A-20260924-009 items 1-2 plus a recommendation on item 3): your directory ${WT}/${RUN}/mom-audit/ (read BRIEF.md fully). Structured output must contain the full report text.`, { label: 'mom-audit', phase: 'MOM audit', schema: AUDIT_SCHEMA, effort: 'xhigh' })
let resolutions = [], cont = null, xa = null, rec = null
if (aud) {
  const findings = (aud.verdicts || []).filter(v => v.verdict === 'FAILED' || v.verdict === 'REPAIRABLE')
  resolutions = (await parallel(findings.map((f, i) => () => agent(resolvePrompt(f, i, { key: 'mom-audit' }), { label: `resolve:mom-audit#${i}`, phase: 'Resolve objections by proof', schema: RESOLVE_SCHEMA, effort: 'xhigh' }).then(r => ({ finding: f, resolution: r }))))).filter(Boolean)
  rec = await agent(`Read ${WT}/${RUN}/mom-audit/ (its report files) and the structured summary below, and return ONLY whether the audit recommends running item 3 (a full-square continuation) and its first concrete target. Do not do any mathematics yourself. Summary: ${JSON.stringify(aud.summary).slice(0, 6000)}`, { label: 'mom-recommendation', phase: 'MOM audit', schema: REC_SCHEMA, effort: 'low' })
  if (rec && rec.recommend_continuation) {
    cont = await agent(`${RULES}

RUN 20260924-02 (queue revision 6 at origin/main 14a1856; master accepted WP147, CM9, F15, RC1, H16-R3, scoped C14 foundations; outcome-open). Read ${WT}/${RUN}/WORKER_RULES.md.
ASSIGNMENT (mom-fullsquare, queue A-20260924-009 item 3): one bounded, materially new continuation. First target recommended by the audit: ${rec.first_target}. Your directory ${WT}/${RUN}/mom-fullsquare/ (read BRIEF.md fully and ../mom-audit/ first). Structured output must contain the full report text.`, { label: 'mom-fullsquare', phase: 'MOM continuation', schema: RESEARCH_SCHEMA, effort: 'xhigh' })
    if (cont) {
      const cands = (cont.exact_statements || []).filter(s => ['PROVED', 'COMPUTED_RIGOROUS', 'CONDITIONAL'].includes(s.status))
      if (cands.length || (cont.witnesses || []).length) xa = await agent(xauditPrompt({ key: 'mom-fullsquare' }, cont), { label: 'xaudit:mom-fullsquare', phase: 'Adversaries for new statements', schema: XAUDIT_SCHEMA, effort: 'xhigh' })
    }
  } else log('mom-audit does not recommend a continuation; item 3 recorded as not run')
}
const reg = await regP
return { aud, resolutions, rec, cont, xa, reg }
