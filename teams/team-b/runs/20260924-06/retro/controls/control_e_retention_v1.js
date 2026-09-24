'use strict';
// retro control (e): retention negative control (CONSTRUCTION_RULES_v2 section 1), version control_e_retention_v1.
// Part 1 (direct injection into retain_n_v1.js, both thresholds used by retro):
//   thresholds T17 = U_float = 4.675530093604551 and T28 = float(3 + 2 sqrt 2) = 5.82842712474619;
//   synthetic records at T - 1e-12 (must be FROZEN), T + 5e-7 (must be NEAR), T + 2e-6 (must NOT be retained),
//   and T + 1e-3 with pair residual -5e-10 (must be NEAR).
// Part 2 (end to end through the runner's own retention call): B1 uniform start 0 (committed L_repaired
//   4.707106846775235) is re-run by retro_search_v1.js --n 17 twice, with --retainThr = L + 1e-12 (the output then
//   sits 1e-12 below the threshold: must be FROZEN) and --retainThr = L - 5e-7 (5e-7 above: must be NEAR).
// Usage (from retro/): node controls/control_e_retention_v1.js -> controls/control_e_result_v1.json
const fs = require('fs'), path = require('path'), cp = require('child_process'), crypto = require('crypto');
const HERE = path.dirname(__dirname);
const { retain } = require(path.join(HERE, 'retain_n_v1.js'));
const OUT = path.join(HERE, 'controls', 'control_e_runs');
fs.rmSync(OUT, { recursive: true, force: true }); fs.mkdirSync(OUT, { recursive: true });
const T17 = 4.675530093604551, T28 = 3 + 2 * Math.SQRT2;
const rows = []; let ok = true;
for (const [tag, T] of [['n17_U', T17], ['n28_G', T28]]) {
  const cases = [['minus_1e-12', T - 1e-12, 0, 0, 'FROZEN'], ['plus_5e-7', T + 5e-7, 0, 0, 'NEAR'], ['plus_2e-6', T + 2e-6, 0, 0, null], ['residual_-5e-10', T + 1e-3, 0, -5e-10, 'NEAR']];
  for (const [lab, L, w, p, expect] of cases) {
    const r = retain(path.join(OUT, 'direct_' + tag), lab, L, w, p, { synthetic: true, note: 'control_e synthetic record' }, T);
    const got = r ? r.cls : null; const good = got === expect; ok = ok && good;
    rows.push({ part: 'direct', threshold: tag, T, case: lab, L, expect, got, file: r ? r.file : null, ok: good });
  }
}
const L0 = 4.707106846775235; // committed B1 uniform start 0 L_repaired
let cpuMs = 0;
for (const [lab, thr, expect] of [['thr_L_plus_1e-12', L0 + 1e-12, 'FROZEN'], ['thr_L_minus_5e-7', L0 - 5e-7, 'NEAR']]) {
  const od = path.join(OUT, 'e2e_' + lab);
  cp.execFileSync('node', [path.join(HERE, 'retro_search_v1.js'), '--n', '17', '--seed', '1101', '--family', 'uniform', '--first', '0', '--starts', '1', '--L0', '4.90', '--retainThr', String(thr), '--out', od, '--quiet']);
  const rec = JSON.parse(fs.readFileSync(path.join(od, 'starts.jsonl'), 'utf8').trim().split('\n').pop());
  cpuMs += rec.cpu_ms;
  const got = rec.retained.map(x => x.cls); const good = rec.L_repaired === L0 && got.length === 1 && got[0] === expect; ok = ok && good;
  rows.push({ part: 'end_to_end_runner', case: lab, retainThr: thr, L_repaired: rec.L_repaired, expect, got, files: rec.retained.map(x => x.file), ok: good });
}
const sha = f => crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
const res = { control: 'e (retention negative control, rules v2)', tool: 'controls/control_e_retention_v1.js', retain_sha256: sha(path.join(HERE, 'retain_n_v1.js')),
  runner_sha256: sha(path.join(HERE, 'retro_search_v1.js')), rows, PASS: ok, cpu_seconds_runner: cpuMs / 1000 };
fs.writeFileSync(path.join(HERE, 'controls', 'control_e_result_v1.json'), JSON.stringify(res, null, 1) + '\n');
console.log(JSON.stringify({ PASS: ok, rows: rows.map(r => [r.part, r.threshold || '', r.case, r.expect, r.got]) }));
process.exit(ok ? 0 : 1);
