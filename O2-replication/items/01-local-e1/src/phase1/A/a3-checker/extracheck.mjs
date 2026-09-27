// extracheck.mjs -- a3 positive controls: a1b's exact nonzero first-order cone directions for the relaxed charts
// (Bp-noS4, Bp-noS13, Bp-noshelf) re-verified with own rows: v != 0 and A_b v >= 0 exactly (signs at t0). This shows
// that the zero-cone property of B' genuinely depends on S4, S13 and the midpoint shelf row. Also checks that each such
// v violates the omitted row (so the omitted row is what kills v).
import fs from 'node:fs';
import { parseK, kadd, kmul, kiszero, ksign, KZERO } from './klib.mjs';
import { VIDX, NV, rowData } from './geom.mjs';
const P = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime/cones_extra_Bprime.json';
const D = JSON.parse(fs.readFileSync(P, 'utf8'));
let nChecks = 0, nFail = 0; const fails = [];
const check = (name, ok, info = '') => { nChecks++; if (!ok) { nFail++; fails.push(name + ' ' + info); if (nFail < 20) console.log('FAIL', name, info); } return ok; };
const RC = new Map(); const R = (id) => { if (!RC.has(id)) RC.set(id, rowData(id)); return RC.get(id); };
const cv = (s) => { const [i, v] = s.split(':'); return `${v}${i}`; };
const omitted = { 'Bp-noS4': 'strut:8:3:16:1', 'Bp-noS13': 'strut:3:3:12:1', 'Bp-noshelf': 'shelfmid:6' };
const stats = {};
for (const e of D.nonzero_cone_controls) {
  const v = new Map(Object.entries(e.direction).map(([k, x]) => [cv(k), parseK(x)]));
  const nonzero = [...v.values()].some((x) => !kiszero(x));
  const dot = (id) => { let s = KZERO; for (const [k, g] of R(id).grad) if (v.has(k)) s = kadd(s, kmul(g, v.get(k))); return s; };
  let allNonneg = true, npos = 0;
  for (const id of e.rows) { const sg = ksign(dot(id)); if (!(sg === 0 || sg === 1)) allNonneg = false; if (sg === 1) npos++; }
  const om = omitted[e.chart]; check(`${e.chart}: omitted row absent from the control chart`, !e.rows.includes(om));
  const sOm = ksign(dot(om));
  check(`${e.chart} sel ${JSON.stringify(e.selections[0])}: v != 0 and A v >= 0 exactly`, nonzero && allNonneg);
  check(`${e.chart} sel ${JSON.stringify(e.selections[0])}: v violates the omitted row ${om}`, sOm === -1, `${sOm}`);
  const st = stats[e.chart] ||= { n: 0, ok: 0 }; st.n++; if (nonzero && allNonneg && sOm === -1) st.ok++;
}
const out = { stats, nChecks, nFail, fails };
fs.writeFileSync(new URL('./out/extracheck.json', import.meta.url), JSON.stringify(out, null, 1));
console.log('extracheck', JSON.stringify(stats), `${nChecks} checks, ${nFail} failures`);
process.exit(nFail ? 1 : 0);
