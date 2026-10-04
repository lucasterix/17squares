'use strict';
// retro step 0: ONE free-angle polish of one exact cons-lpx record at the Hamalainen level, version hamalainen_polish_v1.
// Input: teams/team-b/runs/20260923-01/cons-lpx/exact/SA_ref_4p69035594.exact.json (fixed-angle stratum SA7 = 10 axis
// squares + 7 at cos/sin = 183648021599/259717522849 : 183648021600/259717522849, i.e. ~45 deg; exact L =
// 474569217091711722415104/101179787512231255615201 ~ 4.690355937289775, master verifier PASS, greater than U).
// Polisher: the pinned route's free-angle SLP (slp_polish_n_v1.js at n = 17 = verbatim cons-free slp_polish.js, 300
// iterations as in-run). Angles are free variables of every SLP step. Then the verdict: descends to U (|L - U_float| <=
// 1e-9) or not; post-hoc structure distance to E1 with cons-free's container-symmetry + relabelling matcher
// (cons_free_search.js exports normCfg / tabuMatchCount; read-only require) at radius 0.15.
// Label: verification/infrastructure, zero exclusion content. A non-descent is NOT a known-answer miss (E1 is based on
// Hamalainen's packing; finding U means a search got past this basin) and triggers nothing.
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const HERE = path.dirname(__dirname);
const REPO = path.resolve(HERE, '..', '..', '..', '..', '..');
const { makeSLP } = require(path.join(HERE, 'slp_polish_n_v1.js'));
const SRC = path.join(REPO, 'teams/team-b/runs/20260923-01/cons-lpx/exact/SA_ref_4p69035594.exact.json');
const E1REF = path.join(REPO, 'teams/team-b/runs/20260923-01/cons-free/pool/E1_reference_for_distance_only.json');
const CF = require(path.join(REPO, 'teams/team-b/runs/20260923-01/cons-free/cons_free_search.js'));
const N = 17, U_FLOAT = 4.675530093604551;
const sha = f => crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
function frac(s) { const [a, b] = s.split('/'); return b === undefined ? Number(a) : Number(BigInt(a) * 10n ** 30n / BigInt(b)) / 1e30; }
const ex = JSON.parse(fs.readFileSync(SRC, 'utf8'));
const z0 = new Float64Array(3 * N);
ex.squares.forEach((q, i) => { z0[3 * i] = frac(q.x); z0[3 * i + 1] = frac(q.y); z0[3 * i + 2] = Math.atan2(frac(q.sin), frac(q.cos)); });
const L0 = frac(ex.L);
const S = makeSLP(N);
const c0 = process.cpuUsage();
const res0 = S.residuals(z0, L0);
const sp = S.polishSLP(z0, L0, { iters: 300 });
const res1 = S.residuals(sp.z, sp.L);
const cu = process.cpuUsage(c0);
const fold = t => { const q = Math.PI / 2; let a = t % q; if (a < 0) a += q; return Math.min(a, q - a) * 180 / Math.PI; };
const angles = Array.from({ length: N }, (_, i) => +fold(sp.z[3 * i + 2]).toFixed(6));
const e1 = JSON.parse(fs.readFileSync(E1REF, 'utf8'));
const ze = new Float64Array(3 * N); e1.squares.forEach((q, i) => { ze[3 * i] = +q.x; ze[3 * i + 1] = +q.y; ze[3 * i + 2] = +q.theta; });
const match0 = CF.tabuMatchCount(CF.normCfg(z0, L0), CF.normCfg(ze, +e1.L));
const match1 = CF.tabuMatchCount(CF.normCfg(sp.z, sp.L), CF.normCfg(ze, +e1.L));
const cfg = { L: sp.L.toPrecision(17), squares: Array.from({ length: N }, (_, i) => ({ x: sp.z[3 * i].toPrecision(17), y: sp.z[3 * i + 1].toPrecision(17), theta: sp.z[3 * i + 2].toPrecision(17) })) };
const out = {
  step: '0 (free-angle polish of the Hamalainen-level exact record)', tool: 'step0/hamalainen_polish_v1.js', label: 'verification/infrastructure, zero exclusion content',
  input: 'teams/team-b/runs/20260923-01/cons-lpx/exact/SA_ref_4p69035594.exact.json', input_sha256: sha(SRC), slp_sha256: sha(path.join(HERE, 'slp_polish_n_v1.js')),
  L_in_float: L0, residuals_in_float: res0, L_out: sp.L, residuals_out: res1, slp_iterations_accepted: sp.hist.length, slp_failed: sp.failed || null,
  L_out_minus_U_float: sp.L - U_FLOAT, descends_to_U: Math.abs(sp.L - U_FLOAT) <= 1e-9, descended_at_all: sp.L < L0 - 1e-12,
  fold_angles_deg_out: angles, n_tilted_over_5deg_out: angles.filter(a => a > 5).length,
  e1_matcher: { radius: 0.15, matched_squares_in: match0, matched_squares_out: match1, same_basin_rule: '>= 14 of 17 (cons-free tabu rule)' },
  last_hist: sp.hist.slice(-5), cpu_seconds: (cu.user + cu.system) / 1e6, config_out: cfg
};
fs.writeFileSync(path.join(HERE, 'step0', 'hamalainen_polish_result_v1.json'), JSON.stringify(out, null, 1) + '\n');
console.log(JSON.stringify({ L_in: L0, L_out: sp.L, acc: sp.hist.length, descends_to_U: out.descends_to_U, match_in: match0, match_out: match1, tilted: out.n_tilted_over_5deg_out, cpu: out.cpu_seconds }));
