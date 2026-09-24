'use strict';
// retro-check item 2, control (e) re-execution with an own driver (non-author). Uses retro's pinned retention module
// ../retro/retain_n_v1.js (the object under test) and runner ../retro/retro_search_v1.js; writes only under
// retro-check/control_e_own_runs/. Synthetic cases: T - 1e-12 -> FROZEN, T + 5e-7 -> NEAR, T + 2e-6 -> none,
// residual -5e-10 at T + 1e-3 -> NEAR, residual -2e-9 at T + 1e-3 -> none (outside (-1e-9, 0)), for T = U_float and
// T = 3 + 2 sqrt 2. End to end: n = 17 cons-free B1 uniform seed 1101 start 0 with retainThr just above / below its
// output (the runner's own float L_repaired; taken from the committed cons-free B1 log, not from retro's control).
// usage (from retro-check/): node control_e_own_v1.js -> control_e_own_result_v1.json
const fs = require('fs'), path = require('path'), cp = require('child_process');
const RETRO = path.join(__dirname, '..', 'retro');
const { retain, classify } = require(path.join(RETRO, 'retain_n_v1.js'));
const OUT = path.join(__dirname, 'control_e_own_runs');
if (fs.existsSync(OUT)) throw new Error('control_e_own_runs exists; remove it to rerun');
const rows = []; let ok = true;
for (const [tag, T] of [['U', 4.675530093604551], ['G28', 3 + 2 * Math.SQRT2]]) {
  for (const [lab, L, w, p, expect] of [['minus_1e-12', T - 1e-12, 0, 0, 'FROZEN'], ['plus_5e-7', T + 5e-7, 0, 0, 'NEAR'],
    ['plus_2e-6', T + 2e-6, 0, 0, null], ['res_-5e-10', T + 1e-3, -5e-10, 0, 'NEAR'], ['res_-2e-9', T + 1e-3, 0, -2e-9, null]]) {
    const c = classify(L, w, p, T);
    const r = retain(path.join(OUT, 'direct_' + tag), lab, L, w, p, { synthetic: true }, T);
    const got = r ? r.cls : null;
    const good = got === expect && c === expect && (r === null || fs.existsSync(path.join(OUT, 'direct_' + tag, r.file)));
    ok = ok && good; rows.push({ part: 'direct', T: tag, case: lab, L, expect, got, ok: good });
  }
}
// committed cons-free B1 log: uniform seed 1101 start 0
const ref = fs.readFileSync(path.join(__dirname, '..', '..', '20260923-01', 'cons-free', 'campaigns', 'B1', 'uniform', 'starts.jsonl'), 'utf8')
  .trim().split('\n').map(JSON.parse).find(r => r.seed === 1101 && r.start === 0);
const L0 = ref.L_repaired;
for (const [lab, thr, expect] of [['thr_plus_1e-12', L0 + 1e-12, 'FROZEN'], ['thr_minus_5e-7', L0 - 5e-7, 'NEAR'], ['thr_minus_2e-6', L0 - 2e-6, null]]) {
  const od = path.join(OUT, 'e2e_' + lab);
  cp.execFileSync('node', [path.join(RETRO, 'retro_search_v1.js'), '--n', '17', '--seed', '1101', '--family', 'uniform', '--first', '0', '--starts', '1',
    '--L0', '4.90', '--retainThr', String(thr), '--out', od, '--quiet']);
  const rec = JSON.parse(fs.readFileSync(path.join(od, 'starts.jsonl'), 'utf8').trim());
  const got = rec.retained.map(x => x.cls);
  const good = rec.L_repaired === L0 && (expect === null ? got.length === 0 : (got.length === 1 && got[0] === expect));
  ok = ok && good; rows.push({ part: 'end_to_end', case: lab, retainThr: thr, L_repaired: rec.L_repaired, ref_L_repaired: L0, expect, got, ok: good });
}
const res = { check: 'retro-check control (e) re-execution (own driver)', rows, ALL_OK: ok };
fs.writeFileSync(path.join(__dirname, 'control_e_own_result_v1.json'), JSON.stringify(res, null, 1) + '\n');
console.log(JSON.stringify(res, null, 1));
