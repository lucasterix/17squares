'use strict';
// cons-infl: slp_post_v1.js -- DISCOVERY (floats). Post-hoc SLP polish of runner records, applied identically to
// the GR comparator's records and to the baseline's records, using the baseline's polisher
// baseline/slp_polish.js (cons-free @1908b1a, sha256 6ed31667...132b) UNCHANGED.  Purpose: resolve each record's
// local optimum (structure identification); the raw runner values are reported separately.
// Retention (CONSTRUCTION_RULES_v2 section 1) is applied to every polished output: side < U_FLOAT -> FROZEN/,
// side in [U_FLOAT, U_FLOAT+1e-6] or a residual in (-1e-9,0) -> NEAR_U/ (append-only files).
// Usage: node tools/slp_post_v1.js --below 4.70 --tag TAG --batch ID [--iters 300] [--retainRoot .] DIR [DIR ...]
//   reads DIR/starts.jsonl (GR records: field "config"; baseline records: "config" when ok), writes DIR/TAG.jsonl.
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const { polishSLP, residuals } = require('../baseline/slp_polish.js');
const N = 17;
const U_FLOAT = 4.675530093604551, NEAR_BAND = 1e-6;
const sha = p => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const argv = process.argv.slice(2); const opt = { below: Infinity, tag: 'slp', iters: 300, batch: 'adhoc', retainRoot: '.' }; const dirs = [];
for (let k = 0; k < argv.length; k++) { if (argv[k].startsWith('--')) { opt[argv[k].slice(2)] = argv[k + 1]; k++; } else dirs.push(argv[k]); }
opt.below = +opt.below; opt.iters = +opt.iters;
const toolSha = sha(__filename), slpSha = sha(path.join(__dirname, '..', 'baseline', 'slp_polish.js'));
fs.mkdirSync(path.join(opt.retainRoot, 'FROZEN'), { recursive: true }); fs.mkdirSync(path.join(opt.retainRoot, 'NEAR_U'), { recursive: true });
function classify(L, r) {
  if (L < U_FLOAT) return 'FROZEN';
  if ((L >= U_FLOAT && L <= U_FLOAT + NEAR_BAND) || (r.wall < 0 && r.wall > -1e-9) || (r.pair < 0 && r.pair > -1e-9)) return 'NEAR_U';
  return null;
}
let nret = { FROZEN: 0, NEAR_U: 0 };
for (const dir of dirs) {
  const src = path.join(dir, 'starts.jsonl'); if (!fs.existsSync(src)) continue;
  const srcSha = sha(src);
  const out = path.join(dir, opt.tag + '.jsonl'); fs.writeFileSync(out, '');
  const tagR = (opt.batch + '_' + opt.tag + '_' + dir.replace(/[\\/:.]+/g, '_')).slice(0, 150);
  let n = 0;
  for (const line of fs.readFileSync(src, 'utf8').split('\n')) {
    if (!line.trim()) continue; const r = JSON.parse(line);
    const Lr = r.L_repaired; const cfg = r.config;
    if (!cfg || !(Lr < opt.below) || (r.ok === false)) continue;
    const z = new Float64Array(3 * N); cfg.squares.forEach((s, i) => { z[3 * i] = +s.x; z[3 * i + 1] = +s.y; z[3 * i + 2] = +s.theta; });
    const t0 = Date.now();
    const p = polishSLP(z, +cfg.L, { iters: opt.iters });
    const res = residuals(p.z, p.L);
    const oc = { L: p.L.toPrecision(17), squares: [] };
    for (let i = 0; i < N; i++) oc.squares.push({ x: p.z[3 * i].toPrecision(17), y: p.z[3 * i + 1].toPrecision(17), theta: p.z[3 * i + 2].toPrecision(17) });
    const rec = { source: src, source_sha256: srcSha, start: r.start, seed: r.seed, family: r.family, rank: r.rank, L_in: +cfg.L, L_slp: p.L, L_slp_str: p.L.toPrecision(17), L_slp_minus_Ufloat: p.L - U_FLOAT,
      res_slp: res, accepted: p.hist.length, failed: p.failed || null, ms: Date.now() - t0, tool_sha256: toolSha, slp_polish_sha256: slpSha, iters: opt.iters, config: oc };
    const cls = classify(p.L, res);
    if (cls) { rec.retained = cls; nret[cls]++; fs.appendFileSync(path.join(opt.retainRoot, cls, tagR + '.jsonl'), JSON.stringify(Object.assign({ class: cls, where: 'post_hoc_slp', batch: opt.batch }, rec)) + '\n'); }
    if (cls === 'FROZEN') console.log('*** FROZEN (post-hoc SLP): L=' + p.L.toPrecision(17) + ' ' + src + ' start ' + r.start);
    fs.appendFileSync(out, JSON.stringify(rec) + '\n');
    n++;
  }
  console.log('done', dir, n);
}
console.log(JSON.stringify({ retained: nret }));
