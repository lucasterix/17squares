export const meta = {
  name: 'team-a-run-20260924-03-ext461',
  description: 'Team A run 20260924-03 (queue rev 7): EXT461 external n17 certificate audit: code inspection gates a fresh complete replay; independent analytic derivation; independent bounded check; resolvers/adversary; ledger + recommendation',
  phases: [ { title: 'Code inspection' }, { title: 'Analytic and independent' }, { title: 'Replay' }, { title: 'Resolve objections by proof' }, { title: 'Adversaries for new statements' }, { title: 'Ledger' } ],
}

const WT = '/Users/lucas/Documents/ChatGPT/maths/17squares-team-a'
const RUN = 'teams/team-a/runs/20260924-03'

const RULES = `You are a Team A research worker in the private repository 17squares (seventeen unit squares packed in a square; exact optimum unresolved; recorded bounds 4.5625 <= s_17 <= U ~ 4.67553, V = 11689/2500 > U). Work ONLY inside the Git worktree ${WT} (branch codex/team-a). Do not cd elsewhere; do not read or write anything under /Users/lucas/Documents/ChatGPT/maths/ outside that worktree.
FIRST read, in this order: ${WT}/${RUN}/WORKER_RULES.md, ${WT}/AGENTS.md, ${WT}/PROBLEM.tex, ${WT}/control/STATUS.md, ${WT}/control/PROTOCOL.md, ${WT}/control/claims.json, ${WT}/templates/REPORT.md, ${WT}/templates/claim.example.json, ${WT}/${RUN}/PLAN.md, then the BRIEF.md named below. Those rules are binding: SOURCES: public primary research is AUTHORIZED (git show c5e9ba0:control/SOURCE_POLICY.md; cite and pin), the EXT461 external repository is ALREADY ACQUIRED at /private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461 (read it there; run it only per the approved plan; no network during execution); no MCP tools; write only inside your directory; Git read-only via /Library/Developer/CommandLineTools/usr/bin/git (show, log, ls-tree, diff only; never fetch, checkout, commit, push); Python is /opt/homebrew/bin/python3 (standard library, fractions.Fraction for certificates, floats only for labelled discovery, never python -O, no 'timeout' binary); every claim states quantifiers, domain, boundary conventions, dependencies, proof, replay command and remaining gap; conditional dependencies named explicitly (master-ACCEPTED: WP147 147/32, CM9, F15 via I-X, RC1; candidates: C14-TOK, C14X, C13-TOK, RD-EXT, Team B H16-R3, S1/S2/W+); objections are raised with your own derivation and a repair or counterexample attempt, and resolved only by proof, repair or certified counterexample; E1 is an actual packing at U < V and must never be excluded; never manufacture success. Create REPORT.md early and update it after every result. If the harness refuses a .md write, write the same content to REPORT.txt instead; in any case your structured output must contain the full report text (the spawner materializes it). Keep outputs moderate; never print large JSON.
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




const CODE_SCHEMA = { type: 'object', properties: { summary: { type: 'string' }, report_text: { type: 'string' }, approved: { type: 'boolean' }, commands: { type: 'array', items: { type: 'string' } }, concerns: { type: 'array', items: { type: 'string' } }, files_written: { type: 'array', items: { type: 'string' } } }, required: ['summary', 'report_text', 'approved', 'commands', 'concerns', 'files_written'] }
const REPLAY_SCHEMA2 = { type: 'object', properties: { summary: { type: 'string' }, report_text: { type: 'string' }, all_passed: { type: 'boolean' }, steps: { type: 'array', items: { type: 'object', properties: { step: { type: 'string' }, command: { type: 'string' }, exit_code: { type: 'integer' }, note: { type: 'string' } }, required: ['step', 'exit_code'] } }, matches_published: { type: 'string' }, files_written: { type: 'array', items: { type: 'string' } } }, required: ['summary', 'report_text', 'all_passed', 'steps', 'matches_published', 'files_written'] }
const DEL_SCHEMA = { type: 'object', properties: { summary: { type: 'string' }, report_text: { type: 'string' }, recommendation: { type: 'string', enum: ['ACCEPT', 'REPAIR', 'STILL_PENDING'] }, files_written: { type: 'array', items: { type: 'string' } } }, required: ['summary', 'report_text', 'recommendation', 'files_written'] }

function p(key, task) { return `${RULES}

RUN 20260924-03 (queue revision 7 at c5e9ba0; task A-20260924-010, priority 6; the user authorized the full replay). Read ${WT}/${RUN}/WORKER_RULES.md and ${WT}/${RUN}/ext461-acquisition/ACQUISITION.md first.
ASSIGNMENT (${key}): ${task}
Your directory: ${WT}/${RUN}/${key}/ (read BRIEF.md there fully). Structured output must contain the full report text.` }

const codeP = agent(p('ext461-code', 'Inspect the pinned external code BEFORE any execution; safety, code-level soundness, and an exact offline command plan with approved true/false; items 1-3 of your BRIEF.md.'), { label: 'ext461-code', phase: 'Code inspection', schema: CODE_SCHEMA, effort: 'xhigh' })
const anaP = (async () => {
  const res = await agent(p('ext461-analytic', 'Independent non-author derivation of the EXT461 proof chain (items 1-7 of your BRIEF.md) with a line-by-line dependency/objection ledger.'), { label: 'ext461-analytic', phase: 'Analytic and independent', schema: AUDIT_SCHEMA, effort: 'xhigh' })
  if (!res) return { res: null }
  const findings = (res.verdicts || []).filter(v => v.verdict === 'FAILED' || v.verdict === 'REPAIRABLE')
  const resolutions = (await parallel(findings.map((f, i) => () => agent(resolvePrompt(f, i, { key: 'ext461-analytic' }), { label: `resolve:ext461-analytic#${i}`, phase: 'Resolve objections by proof', schema: RESOLVE_SCHEMA, effort: 'xhigh' }).then(r => ({ finding: f, resolution: r }))))).filter(Boolean)
  return { res, resolutions }
})()
const indP = (async () => {
  const res = await agent(p('ext461-indep', 'Bounded independently derived exact check of the certificate (own algorithm) on selected intervals, adversarial degeneracy tests, and a full-alternate-cover feasibility plan (run it only if clearly feasible); items 1-3 of your BRIEF.md.'), { label: 'ext461-indep', phase: 'Analytic and independent', schema: RESEARCH_SCHEMA, effort: 'xhigh' })
  if (!res) return { res: null }
  const cands = (res.exact_statements || []).filter(s => ['PROVED', 'COMPUTED_RIGOROUS', 'CONDITIONAL'].includes(s.status))
  const xa = (cands.length || (res.witnesses || []).length) ? await agent(xauditPrompt({ key: 'ext461-indep' }, res), { label: 'xaudit:ext461-indep', phase: 'Adversaries for new statements', schema: XAUDIT_SCHEMA, effort: 'high' }) : null
  return { res, xa }
})()
const code = await codeP
let replay = null
if (code && code.approved) {
  replay = await agent(p('ext461-replay', `Fresh complete replay executing ONLY this approved offline plan: ${JSON.stringify(code.commands)}. Concerns raised by the inspector: ${JSON.stringify(code.concerns)}. Items of your BRIEF.md.`), { label: 'ext461-replay', phase: 'Replay', schema: REPLAY_SCHEMA2, effort: 'high' })
} else log('ext461-code did not approve execution; replay NOT run')
const [ana, ind] = await parallel([() => anaP, () => indP])
const ledger = await agent(p('ext461-ledger', `Synthesis: ledger and recommendation. Inputs: code ${JSON.stringify(code ? { approved: code.approved, concerns: code.concerns, summary: code.summary.slice(0, 3000) } : null)}; replay ${JSON.stringify(replay ? { all_passed: replay.all_passed, matches: replay.matches_published, summary: replay.summary.slice(0, 3000) } : 'not run')}; analytic ${JSON.stringify(ana && ana.res ? { overall: ana.res.overall, resolutions: (ana.resolutions || []).map(x => x.resolution && x.resolution.resolution) } : null)}; indep ${JSON.stringify(ind && ind.res ? { status: ind.res.status, summary: ind.res.summary.slice(0, 2000), xaudit: ind.xa ? ind.xa.summary.slice(0, 1500) : null } : null)}. Read all their directories under ${WT}/${RUN}/.`), { label: 'ext461-ledger', phase: 'Ledger', schema: DEL_SCHEMA, effort: 'high' })
return { code, replay, ana, ind, ledger }
