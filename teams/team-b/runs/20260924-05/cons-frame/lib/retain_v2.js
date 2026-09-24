'use strict';
// cons-frame retention path, version retain_v2 (CONSTRUCTION_RULES_v2 section 1; no tolerance gate).
// Classes and thresholds are those of retain_v1 (cons-obst @e51c611d), unchanged:
//   float side L < U_FLOAT                                           -> APPARENT IMPROVEMENT -> FROZEN/
//   U_FLOAT <= L <= U_FLOAT + 1e-6, or some residual in (-1e-9, 0)   -> UNCERTAIN NEAR-THRESHOLD -> NEAR_U/
//   otherwise not retained.
// v2 repairs the raw-retention gap found by the non-author check of run 20260924-05 (N2, N3): the runners called
// retain_v1 only with the repaired (dilated) and the SLP outputs, so the polished numeric original was classified and
// stored only after dilation, and runs without --retainBase retained nothing.
//
// retainLineage(baseDir, label, stages, meta): `stages` is the ordered lineage of ONE start, e.g.
//   mbh_end (search end state) -> numeric (polished, BEFORE repair/dilation) -> repaired (dilated) -> slp.
// Each stage is {stage, L, wall, pair, z, extra?}; z holds the RAW coordinates (x, y, theta per square, theta NOT
// wrapped) exactly as the runner has them. EVERY stage is classified. If at least one stage is retained, ONE record is
// written to the most severe class (FROZEN over NEAR_U) holding the whole lineage: for every stage its class, float
// side, residuals and its configuration in the exact_admit_v1 input format ({L, squares: [{x, y, theta}]}) with
// 17 significant digits, which round-trips every binary64 value exactly (checked here: each string is re-parsed and
// compared with the raw value; a mismatch throws). Hence a retained repaired/dilated export always carries the raw
// numeric original from before repair, and a retained numeric original always carries its repaired export.
// The top-level `config`, `L_float`, `min_wall`, `min_pair` are those of the TRIGGER stage (the first stage in lineage
// order that has the record's class), so a v1-style reader (tools/exact_admit_v1.py) admits the trigger stage; every
// other stage's `config` is in the same format for per-stage admission.
// Records are written once (flag 'wx'); an existing name gets a numeric suffix. Returns {cls, file, trigger,
// stage_classes} or null (nothing retained).
const fs = require('fs'), path = require('path');
const U_FLOAT = 4.675530093604551;
const VERSION = 'retain_v2';
function classify(L, wall, pair) {
  if (L < U_FLOAT) return 'FROZEN';
  if (L <= U_FLOAT + 1e-6) return 'NEAR_U';
  if ((wall < 0 && wall > -1e-9) || (pair < 0 && pair > -1e-9)) return 'NEAR_U';
  return null;
}
function exact17(v) {
  const s = v.toPrecision(17);
  if (parseFloat(s) !== v) throw new Error(`retain_v2: 17-digit serialisation does not round-trip: ${v}`);
  return s;
}
function rawConfig(z, L) {
  const n = z.length / 3, sq = [];
  for (let i = 0; i < n; i++) sq.push({ x: exact17(z[3 * i]), y: exact17(z[3 * i + 1]), theta: exact17(z[3 * i + 2]) });
  return { L: exact17(L), squares: sq, serialisation: 'raw binary64 values, 17 significant digits (exact round trip), theta not wrapped' };
}
const RANK = { FROZEN: 2, NEAR_U: 1 };
function retainLineage(baseDir, label, stages, meta) {
  if (!baseDir) throw new Error('retain_v2: retention base directory is mandatory');
  const st = stages.map(s => Object.assign({ stage: s.stage, stage_class: classify(s.L, s.wall, s.pair), L_float: s.L, L_minus_U_float: s.L - U_FLOAT,
    min_wall: s.wall, min_pair: s.pair, config: rawConfig(s.z, s.L) }, s.extra || {}));
  let cls = null;
  for (const s of st) if (s.stage_class && (!cls || RANK[s.stage_class] > RANK[cls])) cls = s.stage_class;
  if (!cls) return null;
  const trig = st.find(s => s.stage_class === cls);
  const dir = path.join(baseDir, cls); fs.mkdirSync(dir, { recursive: true });
  let f = path.join(dir, label + '.json'), q = 1;
  while (fs.existsSync(f)) { f = path.join(dir, `${label}__${q}.json`); q++; }
  const rec = Object.assign({ retention_class: cls, retention_tool: 'lib/retain_v2.js', U_float: U_FLOAT, trigger_stage: trig.stage,
    L_float: trig.L_float, L_minus_U_float: trig.L_minus_U_float, min_wall: trig.min_wall, min_pair: trig.min_pair,
    stage_classes: st.map(s => [s.stage, s.stage_class]), config: trig.config, lineage: st }, meta);
  fs.writeFileSync(f, JSON.stringify(rec, null, 1) + '\n', { flag: 'wx' });
  return { cls, file: path.relative(baseDir, f).replace(/\\/g, '/'), trigger: trig.stage, stage_classes: rec.stage_classes };
}
module.exports = { classify, retainLineage, rawConfig, U_FLOAT, VERSION };
