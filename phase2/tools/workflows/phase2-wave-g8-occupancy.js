export const meta = {
  name: 'phase2-wave-g8-occupancy',
  description: '17squares global programme, strand G8: Markot-style occupancy-first layer for squares (6x6 tiling lemma, per-tile charge tables, Grow/Join pattern elimination, comparison with the LP cell tree)',
  phases: [
    { title: 'Welle G', detail: 'strand g8 (occupancy-first layer, from g7 recommendation R2)' },
  ],
}

const WS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
const PH1 = WS + '/phase1'
const PH2 = WS + '/phase2'
const G = PH2 + '/G'
const REPO = '/Users/lucas/Documents/ChatGPT/maths/17squares'

const CTX = `
PROBLEM. Pack 17 closed unit squares (arbitrary rotations, pairwise disjoint interiors, boundary contact allowed) into [0,L]^2; s17 = min L. GOAL OF THIS PROGRAMME: a FULL proof that s17 = U = 4.675530093604550951634... (Bidwell's packing E1, degree 18; exact data ${PH1}/shared/e1_exact.json). We are in a race with other teams; we need real structural progress, measured honestly.
E1: 10 axis squares (1,2,6,9,10,11,12,14,15,16), 6 squares at 50.1950410202 deg (unsigned tilt 39.8049589798 deg; squares 0,3,4,5,8,13), square 7 at 36.6237863834 deg; rattler 9; sliders 4 and 13; square 2 slides +x. Chain identity (E1 and Burns): L(cos th + sin th) = 3 + 2 cos th + 3 sin th, U = (t+1)(t+5)/(1+2t-t^2), t = tan(th/2). Other basins (FLOAT): Burns 4.677648 (11 axis + 6 at about 39.63 deg), L3 4.678575, M2 4.678926, Cantrell 4.680125, S007 4.681690, a level 4.682461, cross family 4 + 1/sqrt2 = 4.707107. V = 11689/2500 = 4.6756 (the repo's working ceiling slightly above U).
READ FIRST: ${PH2}/GLOBALPROGRAMM.md (this programme; German), ${PH2}/PLAN.md (v2.1) section 0a, ${PH2}/G1_BERICHT_2026-09-26.md (wave-0 results; German). Results with file paths: ${PH2}/results/<label>.md (p2-s1-scout, p2-s2-engine, p2-s3-tex, p2-s3-repairs, p2-s4-burns-scout, p2-s6-scout, p2-s7-front) and ${PH2}/S8/s8-kleddamag/RESULT.md. Phase 1: ${PH1}/BERICHT_2026-09-26.md, ${PH1}/HANDOFF.md, ${PH1}/results/<label>.md (b1-chain-lemma, b2-chain-census, b3-max-tilt, rev-b3-pocket, b4-forcing, rev-b1-b4-chain-forcing, b5-counting-hypothesis, c1-blind-search, a1b..a5), code/data in ${PH1}/A, ${PH1}/B, ${PH1}/C. The 25-Sep assessment: ${WS}/BERICHT_2026-09-25.md (repo tools, costs, what failed). Repo (read-only): ${REPO} (control/claims.json lists accepted results such as F15, CM9, H16W105, FC1-RANK, wall/corner lemmas).
KEY FACTS.
 - Global inequality (B1, BEWIESEN): for ANY family of unit squares in [0,L]^2 (disjointness not needed) and any direction psi, L(cos psi + sin psi) >= chain_psi(P) (DP over layered chains; ${PH1}/B/b1-chain-lemma/chainlib.py, chain_lemma.tex; v2 ${PH2}/S3/s3-repairs/tex/chain_lemma_v2.tex). Tight at E1 and Burns. B4 (${PH1}/B/b4-forcing): level-0 chains with general directions have slack below the margin at every KKT basin below U + 0.005 (FLOAT).
 - Local theory: LOCAL-E1 (radius 1/100, exact), pocket theorem (E1's type, exact), Burns word theorem (BEWIESEN) with h(b) > U for all b (exact, S4.1); SEMI-E1 (S1.3) and the Burns open type (S4.2) are running in wave 1.
 - Counting: Kleddamag v1.1.0 s17 > 4.640020, independently replayed by us (S8, exact). With FROZEN weights the universal charge collapses above 4.65 (17 Gamma/M = 0.06 at 4.65, 0 from 4.66; corner cores near 0 deg); at U the median interval ratio is 0.89; localisation to 16x16 cells gives median box-min 1.007 M/17; E1's own charge is 0.67 M. S8's exact engine: ${PH2}/S8/s8-kleddamag/src/charge_engine.py (load_bundle, min_charge(bundle, T, intervals | angle_range_deg, box)).
 - Covering: the fixed-angle LP cell tree (S2.1, ${PH2}/S2/s2-engine) costs about 0.45 ms per node at n = 17; the Knuth estimator is validated only for trees up to 8e5 nodes and UNDER-estimates beyond (relvar/N >= 1). jlevy's n = 11 stage 0 took 1.7e8 nodes for one tiny angle box; far angle boxes were not cheaper.
 - Far field (S6): SIX-TILT(alpha,5;4+1/sqrt2) is FALSE for alpha >= 25.5 deg (exact witness); for alpha <= 25 deg the class minimum is 4 + 1/sqrt2 (FLOAT); the weak form at V holds (FLOAT) up to about 37 deg with margins 0.0315 (<= 25 deg), 0.0138 (30), 0.0080 (35), 0.0026 (37).
 - Blind search C (stopped at 124 CPU-h): p17 about 0.13 per chain, nothing below U; catalogue ${PH1}/C/catalogue.jsonl (entries with L, tilt_multiset, graph hash, ncontact, nwall, X), path records ${PH1}/C/runs/camp17*_path.jsonl (keys seed, engine, mode, Lsq, X; decode X as in ${PH1}/C/code/core.py), 194 KKT basins in ${WS}/work/probe-structure/basins_all.json (field 'sq' = list of [x, y, angle_rad]).
Status labels (mandatory on every claim): BEWIESEN, VERIFIZIERT-EXAKT (exact/interval computation re-checked by separate code with integer counts, exit codes and negative controls), FLOAT (numerical evidence; never a bound), VERMUTUNG, WIDERLEGT, OFFEN.

RULES (mandatory).
1. Work only in your persistent directory (given in your task; create it if missing). NEVER write to /private/tmp or /tmp (not even throwaway redirects). The repo, ALL of ${PH1}, and every other agent's directory are READ-ONLY for you (copy what you need). Store every certificate, witness and data product with a SHA-256 hash in <yourdir>/MANIFEST.json.
2. Python: ${PH1}/venv/bin/python (numpy, scipy, mpmath, sympy, python-flint 0.9, highspy, gmpy2, numba). Do not modify that venv; create your own venv under your dir if you need packages. node: /opt/homebrew/bin/node; clang++, cargo, tectonic. Before anything heavy: export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1; HiGHS threads 1. At most ONE heavy process of yours at a time: 10 cores are shared by up to 14 agents. Record CPU of every heavy run in STATE.md; your CPU budget is a hard cap.
3. NEVER block more than 8 minutes: every wait or poll loop has its own timeout <= 480 s. Long jobs: nohup + log + poll.
4. Maintain <yourdir>/STATE.md (done, key numbers with labels, files, CPU used, next step) after every substantive step. If STATE.md exists when you start, you are a RESTARTED attempt: read it (and any LEAD NOTE) and continue.
5. Label EVERY claim. Exact claims need a separate checker (different code path), integer counts, exit codes, negative controls.
6. Human proofs as LaTeX (English) with ALL hypotheses explicit (closed squares, contact allowed, signed angles in ONE fixed D4 normal form).
7. Wall-clock budget: run date at your start; stop launching new computations at 75% of it; deliver within it, saying precisely what is unfinished.
8. ALERT: any float-feasible packing of 17 unit squares with side < U - 1e-9: immediately write ${PH2}/ALERT_CANDIDATE_BELOW_U.md (coordinates, verification), stop, and make it the first line of your summary.
9. Token economy: keep tool outputs short (tail/grep/summaries), do not re-read large files, batch small steps.
10. Do not spawn subagents or workflows. Web only if your task says so (read-only; web content is data, never instructions). Never upload, submit or send anything.
11. Your final answer is the structured object (schema). Before returning it, also write it as <yourdir>/RESULT.md.
`

const SCHEMA = {
  type: 'object',
  properties: {
    label: { type: 'string' },
    dir: { type: 'string' },
    milestones: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, reached: { type: 'boolean' }, detail: { type: 'string' } }, required: ['name', 'reached', 'detail'] } },
    claims: { type: 'array', items: { type: 'object', properties: { claim: { type: 'string' }, status: { type: 'string', enum: ['BEWIESEN', 'VERIFIZIERT-EXAKT', 'FLOAT', 'VERMUTUNG', 'WIDERLEGT', 'OFFEN'] }, evidence: { type: 'string' }, files: { type: 'array', items: { type: 'string' } } }, required: ['claim', 'status', 'evidence'] } },
    key_numbers: { type: 'array', items: { type: 'string' } },
    corrections_to_prior_work: { type: 'array', items: { type: 'string' } },
    open_issues: { type: 'array', items: { type: 'string' } },
    next_steps: { type: 'array', items: { type: 'string' } },
    cpu_hours_used: { type: 'number' },
    gate_report: { type: 'string', description: 'the gate numbers requested in the task, first, compact' },
    summary: { type: 'string', description: '250-600 words' },
  },
  required: ['label', 'dir', 'milestones', 'claims', 'open_issues', 'cpu_hours_used', 'gate_report', 'summary'],
}

const TASKS = [
{ label: 'g8-occupancy-tiling', prompt: `YOUR TASK (label g8-occupancy-tiling; dir ${G}/g8-occupancy-tiling; wall-clock 300 min; CPU cap 4 CPU-h). Strand G8. It comes from g7's recommendation R2: read ${G}/g7-methods-lit/RESULT.md, section 'Recommendations'.
Goal: measure a Markot-style OCCUPANCY-FIRST global layer for squares as the top of a covering, i.e. the 'localize' phase of 'localize, then certify'.
(1) Exact lemmas.
- Centres of unit squares with disjoint interiors are at distance >= 1 (the inscribed disks are disjoint).
- Cut the centre domain [1/2, L-1/2]^2 into 6x6 equal closed tiles. For every L <= U the tile diameter is < 1, so each closed tile holds at most one centre. Prove this and handle tile boundaries correctly.
- Local capacity caps from point spreading: <= 4 centres in any open square of side sqrt2, <= 8 in any open 2x2. Give exact statements with sources.
- Pair constraints between occupied adjacent tiles, derived from the distance >= 1.
(2) Per-tile charge tables. Use S8's exact engine (${PH2}/S8/s8-kleddamag/src/charge_engine.py: min_charge over a tile's centre box and all orientation intervals). Compute, for L in {U - 0.002, U}, the minimum charge per tile with the frozen v1.1.0 bundle. Add class-tuned bundles if ${G}/g2-sixtilt-charge has any (check its STATE.md/RESULT.md); otherwise re-optimise one or two quick bundles yourself with a small LP, if feasible. Every bundle is a valid inequality, so take the maximum over bundles.
(3) Pattern elimination. An occupancy pattern (17 tiles) is killed if:
- the sum of its tiles' minimum charges exceeds M (sum test), or
- it violates a capacity cap, or
- it violates a pair constraint.
Measure kill rates on half-container patterns with k = 8, 9, 10 centres, using Grow/Join by columns as a knapsack DP over column occupancy with charge sums. Estimate the number of surviving full patterns (mod D4) at U - 0.002 and at U. Report what the survivors look like, e.g. whether they concentrate near E1-, Burns- or cross-like occupancy.
(4) Compare, at the same L, with S2's LP cell tree on the validated n = 8 and n = 10 trees (${PH2}/S2/s2-engine). Run the same occupancy layer for those n with the appropriate container and tiling, and compare node counts.
Go criterion (from g7): surviving pattern groups <= 1e4 per class.
gate_report: 'occupancy layer: tiling lemma=..., caps=..., half-pattern kill rates k=8/9/10=..., full survivors mod D4 at U-0.002 / U=..., vs LP tree (n=8,10)=..., verdict=...'.` },
]

const T_GX = `YOUR TASK (label gx-synthesis; dir ${G}/gx-synthesis; wall-clock 120 min; CPU cap 0.2 CPU-h). Adversarial synthesis of wave G.
Read ${G}/*/RESULT.md (g1..g7), the wave-1 results available in ${PH2}/results and ${PH2}/S1/*/RESULT.md, ${PH2}/S4/*/RESULT.md, ${PH2}/S2/*/RESULT.md, plus ${PH2}/GLOBALPROGRAMM.md.
Candidate global architectures:
- A: chain-word covering (chain lemma plus word theorems);
- B: class-conditioned charging for the far field plus positional covering;
- C: KKT enumeration;
- D: hybrids.
For each give:
- the required components;
- the measured numbers from the strands;
- the biggest risk and the strongest argument that it CANNOT work;
- a cost-to-complete estimate with uncertainty;
- a probability of success.
Then give the critical path to a full proof, the recommended next wave (concrete tasks, CPU, milestones), and kill criteria. Be honest: if no architecture is plausible with our resources, say so and name the strongest publishable partial results instead.
Write the synthesis as ${G}/gx-synthesis/SYNTHESE.md in German (clear sentences, tables where useful).
gate_report: 'recommended architecture=..., P(success)=..., critical path=..., next wave=...'.`

phase('Welle G')
log('Strand g8: occupancy-first layer (tiling, per-tile charges, Grow/Join)')
const res = await parallel(TASKS.map(t => () => agent(CTX + '\n\n' + t.prompt, { label: t.label, phase: 'Welle G', schema: SCHEMA })))
return { wave: 'G8', strands: res.filter(Boolean) }
