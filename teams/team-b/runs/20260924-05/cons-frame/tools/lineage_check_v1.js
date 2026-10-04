'use strict';
// cons-frame lineage consistency check for lib/retain_v2.js records, version lineage_check_v1 (own code; floats; a
// bookkeeping check, not a certificate). For every retained record given on the command line:
//  (1) every stage config parses to binary64 values that re-serialise to the same 17-digit strings (exact round trip);
//  (2) the stored residuals of every stage equal the residuals recomputed by the verbatim kernel on the parsed raw
//      configuration, bit for bit (comparator/cons_free_search.js residuals; slp_polish.js residuals for 'slp' stages,
//      exactly as the runners compute them);
//  (3) the 'repaired' stage is EXACTLY the dilation repair of the preceding raw stage ('numeric', or 'target_end' for
//      fixed-mode near records): k = max(1, 1/(1+min(pair,0)), 0.5/(0.5+min(wall,0))) (margin 0, formula of every
//      runner's dilateRepair), centres times k, side times k, bit for bit; so the retained raw numeric original is the
//      state from which the retained repaired export was produced;
//  (4) the top-level config is the trigger stage's config and the record class is the most severe stage class.
// usage: node tools/lineage_check_v1.js OUT.json RECORD.json [RECORD.json ...]
const fs = require('fs'), path = require('path');
const CF = require('../comparator/cons_free_search.js');
const { residuals: slpResiduals } = require('../comparator/slp_polish.js');
const RET = require('../lib/retain_v2.js');
function parseCfg(c) {
  const z = new Float64Array(3 * c.squares.length);
  c.squares.forEach((s, i) => { z[3 * i] = parseFloat(s.x); z[3 * i + 1] = parseFloat(s.y); z[3 * i + 2] = parseFloat(s.theta); });
  return { z, L: parseFloat(c.L) };
}
function rt(c) { // (1)
  const { z, L } = parseCfg(c);
  if (L.toPrecision(17) !== c.L) return false;
  for (let i = 0; i < c.squares.length; i++) {
    const s = c.squares[i];
    if (z[3 * i].toPrecision(17) !== s.x || z[3 * i + 1].toPrecision(17) !== s.y || z[3 * i + 2].toPrecision(17) !== s.theta) return false;
  }
  return true;
}
const out = { tool: 'tools/lineage_check_v1.js', records: [] };
let allOk = true;
for (const f of process.argv.slice(3)) {
  const rec = JSON.parse(fs.readFileSync(f, 'utf8'));
  const r = { file: f.replace(/\\/g, '/'), class: rec.retention_class, trigger: rec.trigger_stage, stages: [], ok: true };
  const RANK = { FROZEN: 2, NEAR_U: 1 };
  let worst = null;
  for (const s of rec.lineage) {
    const p = parseCfg(s.config);
    const res = s.stage === 'slp' ? slpResiduals(p.z, p.L) : CF.residuals(p.z, p.L); // runners compute SLP residuals with slp_polish.js
    const st = { stage: s.stage, class: s.stage_class, roundtrip: rt(s.config), L_equal: p.L === s.L_float,
      residuals_equal: res.wall === s.min_wall && res.pair === s.min_pair, class_recomputed: RET.classify(p.L, res.wall, res.pair) === s.stage_class };
    if (s.stage_class && (!worst || RANK[s.stage_class] > RANK[worst])) worst = s.stage_class;
    r.stages.push(st);
    if (!(st.roundtrip && st.L_equal && st.residuals_equal && st.class_recomputed)) r.ok = false;
  }
  const iRep = rec.lineage.findIndex(s => s.stage === 'repaired');
  if (iRep > 0) { // (3)
    const src = rec.lineage[iRep - 1], p = parseCfg(src.config), q = parseCfg(rec.lineage[iRep].config);
    const rr = CF.residuals(p.z, p.L);
    const k = Math.max(1, 1 / (1 + Math.min(rr.pair, 0)), 0.5 / (0.5 + Math.min(rr.wall, 0)));
    let same = q.L === p.L * k;
    for (let i = 0; i < p.z.length / 3; i++) same = same && q.z[3 * i] === p.z[3 * i] * k && q.z[3 * i + 1] === p.z[3 * i + 1] * k && q.z[3 * i + 2] === p.z[3 * i + 2];
    r.repaired_is_dilation_of = src.stage; r.dilation_k = k; r.dilation_reproduced = same;
    if (rec.lineage[iRep].dilation_k !== undefined && rec.lineage[iRep].dilation_k !== k) same = false;
    if (!same) r.ok = false;
  } else r.repaired_is_dilation_of = null;
  const trig = rec.lineage.find(s => s.stage === rec.trigger_stage);
  r.top_config_is_trigger = JSON.stringify(trig.config) === JSON.stringify(rec.config);
  r.class_is_most_severe = worst === rec.retention_class;
  if (!r.top_config_is_trigger || !r.class_is_most_severe) r.ok = false;
  if (!r.ok) allOk = false;
  out.records.push(r);
}
out.n = out.records.length; out.all_ok = allOk && out.n > 0;
fs.writeFileSync(process.argv[2], JSON.stringify(out, null, 1) + '\n');
console.log(JSON.stringify({ n: out.n, all_ok: out.all_ok }));
