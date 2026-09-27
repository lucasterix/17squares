// geom.mjs -- a3: E1 squares in K, vertices, edge normals, chart-B' rows (own construction from the written spec
// CHART_Bprime.md), exact values and gradients at E1. No code of other agents is imported.
import { E1JSON, parseK, K, Kq, Q, kadd, ksub, kmul, kneg, kscale, KZERO, KONE, kiszero } from './klib.mjs';

export const U = parseK(E1JSON.K.L);           // side U as K element
export const SQ = E1JSON.squares.map((s) => ({
  i: s.i, x: parseK(s.x), y: parseK(s.y), c: parseK(s.cos), s: parseK(s.sin), float: s.float, vertices: s.vertices,
}));
const HALF = Q(1n, 2n);
// vertex offsets (e1,e2) for k=0..3
export const EPS = [[1, 1], [-1, 1], [-1, -1], [1, -1]];
export const u = (i) => [SQ[i].c, SQ[i].s];
export const v = (i) => [kneg(SQ[i].s), SQ[i].c];
export const J = (w) => [kneg(w[1]), w[0]];      // rotation by +90 deg
export function rho(i, k) { // P_{i,k} - a_i = (e1 u + e2 v)/2
  const [e1, e2] = EPS[k]; const uu = u(i), vv = v(i);
  const f = (a, b) => kscale(kadd(e1 > 0 ? a : kneg(a), e2 > 0 ? b : kneg(b)), HALF);
  return [f(uu[0], vv[0]), f(uu[1], vv[1])];
}
export function vert(i, k) { const r = rho(i, k); return [kadd(SQ[i].x, r[0]), kadd(SQ[i].y, r[1])]; }
export function normal(i, m) { const uu = u(i), vv = v(i); return [uu, vv, [kneg(uu[0]), kneg(uu[1])], [kneg(vv[0]), kneg(vv[1])]][m]; }
export const dot = (a, b) => kadd(kmul(a[0], b[0]), kmul(a[1], b[1]));
export const vsub = (a, b) => [ksub(a[0], b[0]), ksub(a[1], b[1])];
export const center = (i) => [SQ[i].x, SQ[i].y];

// ---------------- chart B' (spec: CHART_Bprime.md tables; transcribed, not imported) ----------------
export const CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16];
export const VARS = []; for (const i of CORE) VARS.push(`x${i}`, `y${i}`, `t${i}`);
export const VIDX = Object.fromEntries(VARS.map((s, n) => [s, n]));
export const NV = VARS.length; // 39
export const FIXED_ROWS = [
  'wall:1:0:y<=L', 'wall:1:1:x>=0', 'wall:1:1:y<=L', 'wall:1:2:x>=0', 'wall:5:3:x<=L', 'wall:6:1:x>=0', 'wall:6:2:x>=0',
  'wall:10:0:y<=L', 'wall:10:1:y<=L', 'wall:11:0:x<=L', 'wall:11:2:y>=0', 'wall:11:3:y>=0', 'wall:11:3:x<=L',
  'wall:12:2:y>=0', 'wall:12:3:y>=0', 'wall:14:0:x<=L', 'wall:14:0:y<=L', 'wall:14:1:y<=L', 'wall:14:3:x<=L',
  'wall:15:1:x>=0', 'wall:15:2:x>=0', 'wall:16:0:x<=L', 'wall:16:3:x<=L',
  'strut:8:3:16:1', 'strut:3:3:12:1', 'shelfmid:6',
  'pair:0:1:10:3', 'pair:0:0:14:2', 'pair:7:1:1:3', 'pair:3:2:6:0', 'pair:3:1:15:3', 'pair:16:1:5:2', 'pair:8:1:7:3',
  'pair:7:0:10:2', 'pair:7:2:15:0',
];
export const MULTI = [
  [[0, 5], [['pair:0:3:5:0', 'pair:0:3:5:1'], ['pair:5:1:0:2', 'pair:5:1:0:3']]],
  [[0, 8], [['pair:0:2:8:0', 'pair:0:2:8:3'], ['pair:8:0:0:1', 'pair:8:0:0:2']]],
  [[3, 8], [['pair:3:0:8:1', 'pair:3:0:8:2'], ['pair:8:2:3:0', 'pair:8:2:3:3']]],
  [[11, 12], [['pair:11:2:12:0', 'pair:11:2:12:3'], ['pair:12:0:11:1', 'pair:12:0:11:2']]],
  [[11, 16], [['pair:11:1:16:2', 'pair:11:1:16:3'], ['pair:16:3:11:0', 'pair:16:3:11:1']]],
  [[12, 16], [['pair:12:0:16:1', 'pair:12:0:16:2'], ['pair:12:1:16:2', 'pair:12:1:16:3'], ['pair:16:2:12:0', 'pair:16:2:12:3'], ['pair:16:3:12:0', 'pair:16:3:12:1']]],
];
export function* selections(multi = MULTI) {
  const sizes = multi.map((m) => m[1].length);
  const idx = sizes.map(() => 0);
  while (true) {
    const rows = FIXED_ROWS.slice();
    multi.forEach((m, a) => rows.push(...m[1][idx[a]]));
    yield [idx.slice(), rows];
    let a = sizes.length - 1;
    while (a >= 0) { idx[a]++; if (idx[a] < sizes[a]) break; idx[a] = 0; a--; }
    if (a < 0) return;
  }
}

// ---------------- rows: value, gradient (K), aL ----------------
export function parseRow(id) {
  const p = id.split(':');
  if (p[0] === 'wall') return { type: 'wall', i: +p[1], k: +p[2], w: p[3] };
  if (p[0] === 'pair' || p[0] === 'strut') return { type: p[0], o: +p[1], m: +p[2], q: +p[3], k: +p[4], cst: p[0] === 'pair' ? Q(1n, 2n) : Q(3n, 2n) };
  if (p[0] === 'shelfmid') return { type: 'shelfmid', i: +p[1] };
  if (p[0] === 'shelf') return { type: 'shelfvert', i: +p[1], k: +p[2] }; // refuted vertex row y(P_{i,k}) - 1 (controls only)
  throw new Error('unknown row ' + id);
}
// returns {val: K, grad: Map var->K, aL: 0|1}
export function rowData(id) {
  const r = parseRow(id); const g = new Map(); let val, aL = 0;
  const add = (name, x) => { if (!kiszero(x)) g.set(name, g.has(name) ? kadd(g.get(name), x) : x); };
  if (r.type === 'wall') {
    const P = vert(r.i, r.k); const dP = J(rho(r.i, r.k)); // dP/dphi_i
    const ax = r.w[0] === 'x' ? 0 : 1;
    if (r.w.endsWith('>=0')) { val = P[ax]; add(`${ax ? 'y' : 'x'}${r.i}`, KONE); add(`t${r.i}`, dP[ax]); }
    else if (r.w.endsWith('<=L')) { val = ksub(U, P[ax]); add(`${ax ? 'y' : 'x'}${r.i}`, kneg(KONE)); add(`t${r.i}`, kneg(dP[ax])); aL = 1; }
    else throw new Error('bad wall ' + id);
  } else if (r.type === 'pair' || r.type === 'strut') {
    const n = normal(r.o, r.m), P = vert(r.q, r.k), ao = center(r.o), rq = rho(r.q, r.k);
    val = ksub(dot(n, vsub(P, ao)), Kq(r.cst));
    add(`x${r.q}`, n[0]); add(`y${r.q}`, n[1]); add(`x${r.o}`, kneg(n[0])); add(`y${r.o}`, kneg(n[1]));
    add(`t${r.q}`, dot(n, J(rq))); add(`t${r.o}`, dot(J(n), vsub(P, ao)));
  } else if (r.type === 'shelfmid') {
    const i = r.i; // y_i - cos(th_i)/2 - 1 ; derivative wrt phi: sin(th_i)/2
    val = ksub(ksub(SQ[i].y, kscale(SQ[i].c, Q(1n, 2n))), KONE);
    add(`y${i}`, KONE); add(`t${i}`, kscale(SQ[i].s, Q(1n, 2n)));
  } else if (r.type === 'shelfvert') {
    const P = vert(r.i, r.k); val = ksub(P[1], KONE); add(`y${r.i}`, KONE); add(`t${r.i}`, J(rho(r.i, r.k))[1]);
  }
  return { id, val, grad: g, aL };
}
