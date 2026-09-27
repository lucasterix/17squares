// secondorder.mjs -- a3: own count of second-order distinct branches of chart B' (rows as multisets of exact
// (gradient, aL, Hessian at E1) triples in K), to compare with a1b's 128 raw / 32 first-order / 128 second-order.
import { Q, keq, kiszero } from './klib.mjs';
import { selections, rowData } from './geom.mjs';
import { rowHessian } from './hessbound.mjs';
const RC = new Map(); const R = (id) => { if (!RC.has(id)) RC.set(id, { d: rowData(id), h: rowHessian(id, Q(0n)) }); return RC.get(id); };
const sameG = (a, b) => { const ga = R(a).d.grad, gb = R(b).d.grad; if (ga.size !== gb.size || R(a).d.aL !== R(b).d.aL) return false; for (const [k, x] of ga) if (!gb.has(k) || !keq(x, gb.get(k))) return false; return true; };
const sameH = (a, b) => { const ha = R(a).h, hb = R(b).h; const ka = [...ha].filter(([, e]) => !kiszero(e.k)), kb = [...hb].filter(([, e]) => !kiszero(e.k)); if (ka.length !== kb.length) return false; for (const [k, e] of ka) { if (!hb.has(k) || !keq(e.k, hb.get(k).k)) return false; } return true; };
function matchAll(A, B, eq) { const used = new Array(B.length).fill(false); for (const a of A) { let f = -1; for (let q = 0; q < B.length; q++) if (!used[q] && eq(a, B[q])) { f = q; break; } if (f < 0) return false; used[f] = true; } return true; }
const br = [...selections()].map(([, r]) => r);
const cls1 = [], cls2 = [];
for (const r of br) {
  if (!cls1.some((c) => matchAll(r, c, sameG))) cls1.push(r);
  if (!cls2.some((c) => matchAll(r, c, (a, b) => sameG(a, b) && sameH(a, b)))) cls2.push(r);
}
console.log(JSON.stringify({ raw: br.length, first_order_distinct: cls1.length, second_order_distinct: cls2.length }));
process.exit(br.length === 128 && cls1.length === 32 && cls2.length === 128 ? 0 : 1);
