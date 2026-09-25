export const meta = {
  name: 'team-a-run-20260925-18-auditor-additions-adversary',
  description: 'Team A run 20260925-18: non-author adversary on the auditors\' own new material claims (eps/10 clipped corollary, eps* threshold, four-centre interior-apex embedding); within the shared A-029 cap',
  phases: [ { title: 'Adversary on auditor additions' } ],
}
const WT = '/Users/lucas/Documents/ChatGPT/maths/17squares-team-a'
const RUN = 'teams/team-a/runs/20260925-18'
const RESOLVE_SCHEMA = { type: 'object', properties: {
  resolution: { type: 'string', enum: ['proof-step-valid', 'repair', 'counterexample', 'unresolved'] },
  derivation: { type: 'string' },
  severity_if_defect: { type: 'string', enum: ['none', 'cosmetic', 'statement', 'proof-gap', 'fatal'] },
  files_written: { type: 'array', items: { type: 'string' } },
}, required: ['resolution', 'derivation', 'severity_if_defect', 'files_written'] }
const r = await agent(`You are a Team A research worker in the private repository 17squares (seventeen unit squares packed in a square; exact optimum unresolved). Work ONLY inside the Git worktree ${WT} (branch codex/team-a). FIRST read ${WT}/${RUN}/WORKER_RULES.md (binding; run-18 amendment: ONE SHARED A-029 cap 45 min / 3 CPU-min / 2 processes) and ${WT}/${RUN}/PLAN.md. Git read-only via /Library/Developer/CommandLineTools/usr/bin/git (show/log/diff only); master files via git show 8e161af:<path>. No web, no MCP. Write only inside your directory. Registry control/claims.json at 8e161af decides status (accepted bounds 23099/5000 < s_17 <= U; CLIPPED-ETA accepted-master-audited: q-1/2 >= eps/164 on clipped triples; ANGLE-COST, PARALLEL-CAP, CAP-LINEAR-OBSTRUCTION master-proof-audit-pending). E1 is an actual packing at U < V; never manufacture success. If a .md write is refused, write REPORT.txt. Your final message is consumed by a program: return ONLY the structured object.

ASSIGNMENT (non-author ADVERSARY on NEW material claims that two Team A auditors added beyond the master's object; you are not those auditors, not the master author). Finish within 7 elapsed minutes. NO computation (exact hand arithmetic only). Record date -u at start and end.
Claims to attack (read ${WT}/${RUN}/cost-angle/REPORT.txt lines ~55-101 and ${WT}/${RUN}/cost-linear/REPORT.txt lines ~55-130; the master object is git show 8e161af:research/master/alignment-admission-20260925/NEW_GEOMETRY_SECTION.tex lines 62-311):
(1) cost-angle 'clipped corollary': for clipped packed non-collinear triples with spread eps in (0,pi/4], q-1/2 >= (sqrt(1+3f)-2)/4 = 3(f-1)/(4(sqrt(1+3f)+2)) > eps/10, using f(eps)-1 >= (2sqrt2-1)eps/pi by concavity, sqrt(1+3f) < sqrt(11/2) < 47/20, sqrt2 > 1414/1000, pi < 22/7. Check the derivation from thm:anglecost's clipped bound, every rational bound's direction, and the final arithmetic (is it really > 1/10, and by what margin?).
(2) cost-angle 'eps* refinement': ANGLE-COST gives nothing beyond 1/2 for all-short triples exactly when f(eps) <= 5/4, i.e. eps <= eps* = (1/2)arcsin(5-2sqrt5) (~0.278). Check the equivalences and the claim that the unquantified all-short range is (0,eps*].
(3) cost-linear 'four-centre embedding': adding the axis-parallel square at q=(-1,-1) to the CAP-LINEAR family makes opr a deficient cap with INTERIOR apex o in the unique fan triangulation {opr,opq,oqr}, the squares still pack, and opq/oqr are not deficient (area >= 17/20). Check packing of q with o, p, r for all t in (0,1/10], interiority of o, uniqueness of the triangulation, and the areas.
Answer 'proof-step-valid' if all survive (say exactly why per claim); otherwise 'counterexample' (exact) or 'repair' with the corrected statement, with severity. Create ${WT}/${RUN}/resolve/auditor-additions-adversary/ for your notes. Your derivation field must contain the full text with a relevance section.`, { label: 'adversary:auditor-additions', phase: 'Adversary on auditor additions', schema: RESOLVE_SCHEMA, effort: 'xhigh' })
return { adversary: r }