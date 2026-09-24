'use strict';
// cons-obst obstacle-set generator, version gen_obstacles_v1. DISCOVERY (floats). Deterministic: every random
// choice comes from core_v1.makeRng(FAMILY_SEED, index) (xoshiro128**), no clock, no Math.random.
//
// Families (exact rules; also written into every record's "rule" field):
//  (a) E1 tilted cluster S = {0,3,4,5,7,8,13} of E1 (archive/legacy_workspace/candidate_data.json, L_ref = U):
//      a1 all subsets of S of size 3..7 (99 sets, E1 positions);
//      a2 in-place transforms of the cluster (and of its 7 leave-one-out subsets) about the cluster centroid:
//         mirror-x, mirror-y, rot90, rot180, rot270, transpose; placement "centroid" (centroid kept, then clamped
//         into the container) and, for the full cluster, also "corner" (bbox snapped to the corner nearest the centroid);
//      a3 rigid shifts of the full cluster by (dx,dy) in {-0.3,-0.15,0,0.15,0.3}^2 minus (0,0), clamped;
//      a4 jitter (seed 1101, index t): subset size k = 3 + (t mod 5) (random subset; k = 7 is the full cluster),
//         centres + N(0, 0.08^2), angles + N(0, (2 deg)^2);
//      a5 full cluster plus one extra tilted square (seed 1102): angle from {36.62, 39.81, U[10,45]} deg,
//         centre uniform in [0.5, L-0.5]^2 subject to no overlap with the cluster (rejection, <= 2000 tries).
//  (b) tilted parts (folded tilt > 5 deg) of the cons-pt reference structures refs_v1.json with L <= 4.70, excluding
//      the E1 reference and every reference with trimmed distance to E1 <= 0.08 (seed 1201, index = ref rank):
//      b1 T itself if 3 <= |T| <= 8, else two random 8-subsets; b2 two random leave-one-out subsets (if |T|-1 >= 3,
//      of the b1 set); b3 one jittered copy of the b1 set (0.08, 2 deg).
//  (c) stratified random tilted groups (seed 1301, index = stratum): strata k in 3..8 x angle stratum
//      [10,15),...,[40,45] deg x angle mode {common, two} x anchor {corner, wall} (168 strata, one sample each).
//      Groups: g = 1 if k <= 4, else 1 or 2 (fair coin); group sizes split uniformly; each group is a random connected
//      polyomino on the lattice of its angle alpha (spacing 1.02, random row shear in [0,1)), rigidly translated so
//      that its bbox touches a random corner (anchor corner) or a random wall at a uniform position (anchor wall).
//      Mode common: all squares at alpha ~ U(stratum). Mode two: beta = alpha +- U[2,10] deg clipped to [10,45];
//      g = 2: group 2 at beta; g = 1: every square alpha or beta by coin, at least one of each.
// Every raw set is repaired at each target side L_t by an obstacle-only L-BFGS of the actual-square penalty
// (centres first scaled by L_t / L_ref about the origin); sets whose repair ends with E > 1e-20 are kept with
// status repair_failed and are not screened.
//
// Usage: node gen_obstacles_v1.js OUT.json

const fs = require('fs'), path = require('path');
const C = require('./lib/core_v1.js');

const U_FLOAT = 4.675530093604551;
const TARGETS = { 'U-1e-4': U_FLOAT - 1e-4, 'U-1e-3': U_FLOAT - 1e-3 };
const ROOT = path.join(__dirname, '../../../../..');
const E1_PATH = 'archive/legacy_workspace/candidate_data.json';
const REFS_PATH = 'teams/team-b/runs/20260923-02/cons-pt/refs/refs_v1.json';
const S = [0, 3, 4, 5, 7, 8, 13];
const DEG = Math.PI / 180;

function foldRad(t) { const q = Math.PI / 2; let a = t % q; if (a < 0) a += q; return Math.min(a, q - a); }
function loadE1() {
  const d = JSON.parse(fs.readFileSync(path.join(ROOT, E1_PATH), 'utf8'));
  return { L: Number(d.L), sq: d.squares.map(s => [Number(s.x), Number(s.y), Math.atan2(Number(s.sin), Number(s.cos))]) };
}
function centroid(ob) { let x = 0, y = 0; for (const o of ob) { x += o[0]; y += o[1]; } return [x / ob.length, y / ob.length]; }
function halfW(t) { return (Math.abs(Math.cos(t)) + Math.abs(Math.sin(t))) / 2; }
function bbox(ob) { let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity; for (const [x, y, t] of ob) { const h = halfW(t); x0 = Math.min(x0, x - h); x1 = Math.max(x1, x + h); y0 = Math.min(y0, y - h); y1 = Math.max(y1, y + h); } return [x0, x1, y0, y1]; }
function translate(ob, dx, dy) { return ob.map(([x, y, t]) => [x + dx, y + dy, t]); }
function clamp(ob, L) { const [x0, x1, y0, y1] = bbox(ob); let dx = 0, dy = 0; if (x0 < 0) dx = -x0; else if (x1 > L) dx = L - x1; if (y0 < 0) dy = -y0; else if (y1 > L) dy = L - y1; return translate(ob, dx, dy); }
function snapCorner(ob, L) { const [x0, x1, y0, y1] = bbox(ob); const [cx, cy] = centroid(ob); const dx = cx < L / 2 ? -x0 : L - x1, dy = cy < L / 2 ? -y0 : L - y1; return translate(ob, dx, dy); }
const TRANSFORMS = {
  'mirror-x': ([x, y, t], c) => [2 * c[0] - x, y, -t],
  'mirror-y': ([x, y, t], c) => [x, 2 * c[1] - y, -t],
  'rot90': ([x, y, t], c) => [c[0] - (y - c[1]), c[1] + (x - c[0]), t + Math.PI / 2],
  'rot180': ([x, y, t], c) => [2 * c[0] - x, 2 * c[1] - y, t + Math.PI],
  'rot270': ([x, y, t], c) => [c[0] + (y - c[1]), c[1] - (x - c[0]), t - Math.PI / 2],
  'transpose': ([x, y, t], c) => [c[0] + (y - c[1]), c[1] + (x - c[0]), Math.PI / 2 - t],
};
function applyT(ob, name) { const c = centroid(ob); return ob.map(o => TRANSFORMS[name](o, c)); }
function combos(arr, k) { const out = []; const rec = (s, cur) => { if (cur.length === k) { out.push(cur.slice()); return; } for (let i = s; i < arr.length; i++) { cur.push(arr[i]); rec(i + 1, cur); cur.pop(); } }; rec(0, []); return out; }
function shuffle(a, rng) { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = rng.int(i + 1); const t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
function jitter(ob, rng, sp, sa) { return ob.map(([x, y, t]) => [x + sp * rng.normal(), y + sp * rng.normal(), t + sa * rng.normal()]); }
const K2 = C.makeKernel(2);
function overlapsAny(o, ob) { // float SAT test (discovery): true if o overlaps some square of ob (gap < 0)
  for (const s of ob) { const z = new Float64Array([s[0], s[1], s[2], o[0], o[1], o[2]]); if (K2.residuals(z, 1e9).pair < 0) return true; }
  return false;
}

// obstacle-only repair at side Lt (deterministic)
function repair(raw, Lref, Lt) {
  const k = raw.length, K = C.makeKernel(k), z = new Float64Array(3 * k);
  raw.forEach((o, i) => { z[3 * i] = o[0] * Lt / Lref; z[3 * i + 1] = o[1] * Lt / Lref; z[3 * i + 2] = o[2]; });
  const z0 = Float64Array.from(z);
  let r = K.lbfgs(z, Lt, 5000, 1e-24);
  const rng = C.makeRng(99, k);
  for (let t = 0; t < 20 && r.E > 1e-20; t++) { const w = Float64Array.from(z); for (let q = 0; q < 3 * k; q++) w[q] += 0.01 * rng.normal(); const rw = K.lbfgs(w, Lt, 5000, 1e-24); if (rw.E < r.E) { z.set(w); r = rw; } }
  const res = K.residuals(z, Lt);
  let disp = 0; for (let i = 0; i < k; i++) disp = Math.max(disp, Math.hypot(z[3 * i] - z0[3 * i], z[3 * i + 1] - z0[3 * i + 1]));
  const ok = r.E <= 1e-20;
  return { status: ok ? 'ok' : 'repair_failed', E: r.E, wall: res.wall, pair: res.pair, max_centre_displacement: disp,
    obstacles: Array.from({ length: k }, (_, i) => [z[3 * i], z[3 * i + 1], C.wrapAngle(z[3 * i + 2])]) };
}

function main() {
  const out = process.argv[2] || 'obstacles/sets_v1.json';
  const E1 = loadE1(); const cl = S.map(i => E1.sq[i]);
  const sets = [];
  const add = (family, sub, rule, seed, raw, Lref, source) => sets.push({ id: `${family}${sets.length.toString().padStart(4, '0')}`, family, sub, rule, seed, k: raw.length, L_ref: Lref, source, raw });
  // (a1)
  for (let k = 3; k <= 7; k++) for (const c of combos(S, k)) add('a', 'a1', `E1 subset ${JSON.stringify(c)}`, null, c.map(i => E1.sq[i]), E1.L, 'E1');
  // (a2)
  for (const name of Object.keys(TRANSFORMS)) {
    const T = applyT(cl, name);
    add('a', 'a2', `full cluster ${name} about centroid, clamped`, null, clamp(T, E1.L), E1.L, 'E1');
    add('a', 'a2', `full cluster ${name} about centroid, bbox snapped to nearest corner`, null, snapCorner(T, E1.L), E1.L, 'E1');
    for (const r of S) { const sub = S.filter(i => i !== r).map(i => E1.sq[i]); add('a', 'a2', `cluster minus ${r}, ${name} about centroid, clamped`, null, clamp(applyT(sub, name), E1.L), E1.L, 'E1'); }
  }
  // (a3)
  for (const dx of [-0.3, -0.15, 0, 0.15, 0.3]) for (const dy of [-0.3, -0.15, 0, 0.15, 0.3]) { if (dx === 0 && dy === 0) continue; add('a', 'a3', `full cluster shifted by (${dx},${dy}), clamped`, null, clamp(translate(cl, dx, dy), E1.L), E1.L, 'E1'); }
  // (a4)
  for (let t = 0; t < 30; t++) { const rng = C.makeRng(1101, t); const k = 3 + (t % 5); const sub = shuffle(S, rng).slice(0, k).sort((a, b) => a - b); add('a', 'a4', `jitter 0.08/2deg of E1 subset ${JSON.stringify(sub)}`, [1101, t], clamp(jitter(sub.map(i => E1.sq[i]), rng, 0.08, 2 * DEG), E1.L), E1.L, 'E1'); }
  // (a5)
  for (let t = 0; t < 10; t++) {
    const rng = C.makeRng(1102, t); const m = rng.int(3); const ang = m === 0 ? 36.62 * DEG : m === 1 ? 39.81 * DEG : rng.range(10, 45) * DEG;
    let o = null, tries = 0;
    for (; tries < 2000; tries++) { const c = [rng.range(0.5, E1.L - 0.5), rng.range(0.5, E1.L - 0.5), ang]; if (!overlapsAny(c, cl)) { o = c; break; } }
    if (o) add('a', 'a5', `full cluster + one extra tilted square at ${(ang / DEG).toFixed(2)} deg (rejection tries ${tries + 1})`, [1102, t], cl.concat([o]), E1.L, 'E1');
  }
  // (b)
  const refs = JSON.parse(fs.readFileSync(path.join(ROOT, REFS_PATH), 'utf8')).refs.filter(r => r.L <= 4.70 && r.id !== 'E1' && !(r.dist_E1 <= 0.08)).sort((a, b) => a.L - b.L || (a.id < b.id ? -1 : 1));
  refs.forEach((r, idx) => {
    const rng = C.makeRng(1201, idx);
    const T = r.squares.filter(s => foldRad(s[2]) > 5 * DEG).map(s => [s[0], s[1], s[2]]);
    if (T.length < 3) return;
    const base = [];
    if (T.length <= 8) base.push(T); else for (let q = 0; q < 2; q++) base.push(shuffle(T, rng).slice(0, 8));
    base.forEach((B, q) => add('b', 'b1', `tilted part (fold > 5 deg) of ${r.id}${T.length > 8 ? ` random 8-subset #${q}` : ''} (|T| = ${T.length})`, [1201, idx], B, r.L, r.id));
    const B0 = base[0];
    if (B0.length - 1 >= 3) for (let q = 0; q < 2; q++) { const drop = rng.int(B0.length); add('b', 'b2', `tilted part of ${r.id} minus member ${drop} (random leave-one-out #${q})`, [1201, idx], B0.filter((_, i) => i !== drop), r.L, r.id); }
    add('b', 'b3', `jitter 0.08/2deg of the b1 set of ${r.id}`, [1201, idx], clamp(jitter(B0, rng, 0.08, 2 * DEG), r.L), r.L, r.id);
  });
  // (c)
  const Lc = U_FLOAT; let stratum = 0;
  for (let k = 3; k <= 8; k++) for (let s = 0; s < 7; s++) for (const mode of ['common', 'two']) for (const anchor of ['corner', 'wall']) {
    const rng = C.makeRng(1301, stratum); stratum++;
    const alpha = rng.range(10 + 5 * s, 15 + 5 * s) * DEG;
    let beta = alpha + (rng.u() < 0.5 ? -1 : 1) * rng.range(2, 10) * DEG; beta = Math.min(45 * DEG, Math.max(10 * DEG, beta));
    const g = k <= 4 ? 1 : (rng.u() < 0.5 ? 1 : 2);
    const sizes = g === 1 ? [k] : (() => { const a = 1 + rng.int(k - 1); return [a, k - a]; })();
    const groups = []; const usedAnchors = [];
    sizes.forEach((n, gi) => {
      const ang = mode === 'two' && g === 2 && gi === 1 ? beta : alpha;
      // random connected polyomino on the lattice (spacing 1.02), random row shear
      const cells = [[0, 0]]; const has = new Set(['0,0']);
      while (cells.length < n) { const [i, j] = cells[rng.int(cells.length)]; const d = [[1, 0], [-1, 0], [0, 1], [0, -1]][rng.int(4)]; const key = `${i + d[0]},${j + d[1]}`; if (!has.has(key)) { has.add(key); cells.push([i + d[0], j + d[1]]); } }
      const shear = {}; const u = [Math.cos(ang), Math.sin(ang)], v = [-Math.sin(ang), Math.cos(ang)];
      let G = cells.map(([i, j]) => { if (!(j in shear)) shear[j] = rng.u(); const a = 1.02 * (i + shear[j]), b = 1.02 * j; return [a * u[0] + b * v[0], a * u[1] + b * v[1], ang]; });
      if (mode === 'two' && g === 1) { const flags = G.map(() => rng.u() < 0.5); if (flags.every(f => f)) flags[0] = false; if (flags.every(f => !f)) flags[0] = true; G = G.map((o, q) => [o[0], o[1], flags[q] ? beta : alpha]); }
      const [x0, x1, y0, y1] = bbox(G);
      let dx, dy, an;
      for (let tries = 0; tries < 8; tries++) {
        if (anchor === 'corner') { const c = rng.int(4); an = `corner${c}`; dx = (c & 1) ? Lc - x1 : -x0; dy = (c & 2) ? Lc - y1 : -y0; }
        else { const w = rng.int(4); an = `wall${w}`; const pos = rng.u(); if (w < 2) { dx = w === 0 ? -x0 : Lc - x1; dy = -y0 + pos * Math.max(0, Lc - (y1 - y0)); } else { dy = w === 2 ? -y0 : Lc - y1; dx = -x0 + pos * Math.max(0, Lc - (x1 - x0)); } }
        if (!usedAnchors.includes(an)) break;
      }
      usedAnchors.push(an);
      groups.push({ an, ob: translate(G, dx, dy) });
    });
    const raw = [].concat(...groups.map(q => q.ob));
    add('c', 'c', `stratum k=${k} angle[${10 + 5 * s},${15 + 5 * s}) mode=${mode} anchor=${anchor}; alpha=${(alpha / DEG).toFixed(3)} beta=${(beta / DEG).toFixed(3)} groups=${JSON.stringify(sizes)} anchors=${JSON.stringify(groups.map(q => q.an))}`, [1301, stratum - 1], raw, Lc, 'random');
  }
  // repair at both targets
  let nfail = 0;
  for (const st of sets) { st.repaired = {}; for (const [name, Lt] of Object.entries(TARGETS)) { const r = repair(st.raw, st.L_ref, Lt); st.repaired[name] = Object.assign({ L_t: Lt }, r); if (r.status !== 'ok') nfail++; } }
  const meta = { generator: 'gen_obstacles_v1.js', U_float: U_FLOAT, targets: TARGETS, e1_source: E1_PATH, refs_source: REFS_PATH, n_sets: sets.length,
    counts: sets.reduce((a, s) => { a[s.sub] = (a[s.sub] || 0) + 1; return a; }, {}), repair_failures: nfail };
  fs.writeFileSync(out, JSON.stringify({ meta, sets }) + '\n');
  console.log(JSON.stringify(meta));
}
main();
