export const meta = {
  name: 'team-a-run-20260925-14-r1-adversary',
  description: 'Team A run 20260925-14: non-author adversary on the resolver repair of A-027 finding R1 (new relevance claims a-d); within the shared A-027 cap',
  phases: [ { title: 'Adversary on repairs' } ],
}
const WT = '/Users/lucas/Documents/ChatGPT/maths/17squares-team-a'
const RUN = 'teams/team-a/runs/20260925-14'
const RESOLVE_SCHEMA = { type: 'object', properties: {
  resolution: { type: 'string', enum: ['proof-step-valid', 'repair', 'counterexample', 'unresolved'] },
  derivation: { type: 'string' },
  severity_if_defect: { type: 'string', enum: ['none', 'cosmetic', 'statement', 'proof-gap', 'fatal'] },
  files_written: { type: 'array', items: { type: 'string' } },
}, required: ['resolution', 'derivation', 'severity_if_defect', 'files_written'] }
const r = await agent(`You are a Team A research worker in the private repository 17squares (seventeen unit squares packed in a square; exact optimum unresolved). Work ONLY inside the Git worktree ${WT} (branch codex/team-a). FIRST read ${WT}/${RUN}/WORKER_RULES.md (binding; note the run-14 amendment: TOTAL A-027 caps 40 min / 3 CPU-min / 2 processes, shared), ${WT}/${RUN}/PLAN.md, then the files named below. Git read-only via /Library/Developer/CommandLineTools/usr/bin/git (show/log/diff only); master files via git show 9f56007:<path>. Python /opt/homebrew/bin/python3, Fraction only, never python -O. No web, no MCP. Write only inside your directory. Registry control/claims.json at 9f56007 decides status (accepted bounds 23099/5000 < s_17 <= U; TRIANGLE-AREA accepted-master-audited; BOUNDARY-TRANSFER master-proof-audit-pending). E1 is an actual packing at U < V and is never excluded; never manufacture success. If a .md write is refused, write REPORT.txt. Your final message is consumed by a program: return ONLY the structured object.

ASSIGNMENT (non-author ADVERSARY on a new repair; you are not the auditor xfer-pairing, not the resolver xfer-pairing-f0, not the master author). Finish within 6 elapsed minutes, <= 10 CPU-s, one process; record date -u at start and end.
Object: the resolver's claims (a) b<=5 with short boundary edges impossible for 17 squares at every L (fan bounds b=3,4,5), (b) eq:hullonly + |K|<=(L-1)^2 excludes nothing beyond (a) at L>=23099/5000, (c) short boundary edges force b>=9 (isoperimetry), (d) the manuscript's 'boundary population condition' fails for E1, and the replacement relevance text — in ${WT}/${RUN}/resolve/xfer-pairing-f0/REPORT.txt (with check_r1.py/out) and the original finding R1 in ${WT}/${RUN}/xfer-pairing/REPORT.txt. Relevant manuscript: git show 9f56007:research/master/delaunay-transfer-20260925/BOUNDARY_TRANSFER.tex lines 619-757 (eq:hullonly, relevance paragraph).
Try to BREAK each claim: wrong fan bound (e.g. b=5 middle triangle |p1p3|<=2sqrt2), degenerate/collinear boundary points counted in b, the threshold arithmetic 32-2(L-1)^2 at L=23099/5000 and at V=11689/2500, monotonicity in b of b^2/6+b/2+1, whether eq:hullonly's hypothesis is exactly 'consecutive boundary centres <= sqrt2', and whether the replacement text overstates anything (e.g. 'fails for E1' vs 'impossible'). Answer 'proof-step-valid' if the repair survives (say exactly why), otherwise 'counterexample' (exact) or 'unresolved' with what is missing; severity for admission of BOUNDARY-TRANSFER.
Create ${WT}/${RUN}/resolve/xfer-pairing-f0-adversary/ for your checks. Your derivation field must contain the full text with a relevance section.`, { label: 'adversary:xfer-pairing-f0', phase: 'Adversary on repairs', schema: RESOLVE_SCHEMA, effort: 'xhigh' })
return { adversary: r }