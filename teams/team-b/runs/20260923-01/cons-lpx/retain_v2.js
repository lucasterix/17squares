'use strict';
// cons-lpx retention path v2 (CONSTRUCTION_RULES_v2.md section 1).  DISCOVERY floats; no gate, no tolerance.
//   float side L <  U_float                 -> <root>/FROZEN/<batch>.apparent.jsonl   (APPARENT improvement)
//   U_float <= L <= U_float + 1e-6           -> <root>/NEAR_U/<batch>.near.jsonl       (near-threshold)
// U_float = 4.675530093604551 = the double nearest the algebraic U = 4.6755300936045509516... (reference_U.json).
// Every retained line is written immediately (appendFileSync) with the numeric original (all digits: JSON
// shortest round-trip repr + toPrecision(17)), residuals, state, RNG/start seed and batch provenance.
// Exact identity (same L bits, same branch vector, same centres) is counted instead of re-written.
// The exact decision is made later on SEPARATE files (exact_lpx.py + master verifier --require-improvement).
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const U_FLOAT = 4.675530093604551;
const NEAR_BAND = 1e-6;
const RETAIN_VERSION = 'cons-lpx-retain-v2';

function classify(L) {
  if (!(typeof L === 'number') || Number.isNaN(L)) return null;
  if (L < U_FLOAT) return 'apparent';
  if (L <= U_FLOAT + NEAR_BAND) return 'near';
  return null;
}

function makeRetainer(root, batchId, provenance) {
  const fa = path.join(root, 'FROZEN'), fn = path.join(root, 'NEAR_U');
  const seen = new Map();
  const counts = { apparent: 0, near: 0, apparent_distinct: 0, near_distinct: 0 };
  function check(st, meta, residualsFn) {
    const c = classify(st.L);
    if (!c) return null;
    counts[c]++;
    const h = crypto.createHash('sha256');
    h.update(Buffer.from(new Float64Array([st.L]).buffer));
    if (st.beta) h.update(Buffer.from(Int8Array.from(st.beta).buffer));
    if (st.x) h.update(Buffer.from(Float64Array.from(st.x).buffer));
    if (st.y) h.update(Buffer.from(Float64Array.from(st.y).buffer));
    const key = h.digest('hex');
    if (seen.has(key)) { seen.get(key).n++; return c; }
    seen.set(key, { n: 1, cls: c });
    counts[c + '_distinct']++;
    const rec = {
      type: 'retained', class: c, batch: batchId, retain_version: RETAIN_VERSION, U_float: U_FLOAT, near_band: NEAR_BAND,
      L: st.L, L_p17: st.L.toPrecision(17), U_float_minus_L: U_FLOAT - st.L, state_key: key,
      residuals: residualsFn ? residualsFn() : null, meta, provenance,
      state: { L: st.L, x: st.x ? Array.from(st.x) : null, y: st.y ? Array.from(st.y) : null, beta: st.beta ? Array.from(st.beta) : null,
        basis: st.basis ? Array.from(st.basis) : null, yB: st.yB ? Array.from(st.yB) : null },
      written: new Date().toISOString()
    };
    const dir = c === 'apparent' ? fa : fn;
    fs.mkdirSync(dir, { recursive: true });
    fs.appendFileSync(path.join(dir, `${batchId}.${c}.jsonl`), JSON.stringify(rec) + '\n');
    return c;
  }
  function dupCounts() { const o = {}; for (const [k, v] of seen) if (v.n > 1) o[k] = v.n; return o; }
  return { check, counts, dupCounts };
}

function sha256File(p) { return crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex'); }

module.exports = { U_FLOAT, NEAR_BAND, RETAIN_VERSION, classify, makeRetainer, sha256File };
