// a1-inventory independent re-check (node, IEEE double) of frame_patterns.py; compares every variant; negative controls.
// Usage: node check_frame.mjs <frame_patterns.json>
import fs from 'fs';
const ROOT = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo';
const T = 4.675530093604551, D = 0.8;
function pat(L, cs, thr = D) {
  const lam = T / L; let f = 0; const corners = []; const sides = { L: 0, R: 0, B: 0, T: 0 };
  for (const [x, y] of cs) {
    const d = { L: x * lam, R: (L - x) * lam, B: y * lam, T: (L - y) * lam };
    const n = Object.keys(d).filter(k => d[k] < thr).sort();
    if (n.length) f++;
    if (n.length === 2) corners.push(n.join('')); else if (n.length === 1) sides[n[0]]++;
    if (n.length > 2) throw new Error('3 walls');
  }
  corners.sort();
  const sv = Object.values(sides).sort();
  return { f, corners, sides, e1: corners.length === 4 && sv.join() === '1,2,2,2' };
}
const ref = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const atlas = fs.readFileSync(ROOT + '/phase2/E/le4-atlas-exact/data/atlas_configs.jsonl', 'utf8').trim().split('\n').map(l => JSON.parse(l));
const ball = JSON.parse(fs.readFileSync(ROOT + '/work/probe-structure/basins_all.json', 'utf8'));
let n = 0, agree = 0, e1 = 0; const bad = [];
const groups = { le4_atlas: {}, basins_all: {} };
for (const d of atlas) { const k = Number(d.L).toFixed(6); const P = typeof d.P === 'string' ? JSON.parse(d.P) : d.P; (groups.le4_atlas[k] ??= []).push([Number(d.L), P]); }
for (const d of ball) { const k = d.L.toFixed(6); (groups.basins_all[k] ??= []).push([d.L, d.sq]); }
for (const lev of Object.keys(ref)) for (const src of ['le4_atlas', 'basins_all']) {
  const rows = ref[lev][src]; const mine = groups[src][lev] ?? [];
  if (rows.length !== mine.length) { bad.push(`${lev} ${src} count ${rows.length} vs ${mine.length}`); continue; }
  rows.forEach((r, i) => {
    n++; const p = pat(mine[i][0], mine[i][1]);
    const ok = p.f === r.f && p.corners.join() === r.corners.join() && ['L', 'R', 'B', 'T'].every(w => p.sides[w] === r.sides[w]) && p.e1 === r.e1_pattern;
    if (ok) agree++; else bad.push(`${lev} ${src} #${i}`);
    if (p.e1) e1++;
  });
}
console.log(`variants ${n}, agree ${agree}, E1-pattern ${e1}, disagreements ${bad.length}`, bad.slice(0, 5).join('; '));
// negative controls
let nc = 0, ncok = 0;
const e1v = groups.le4_atlas['4.675530'][0];
// NC1: push the centre of one side square (not a corner) to the container centre -> f must drop to 10, E1 pattern lost
{ const P = e1v[1].map(p => [...p]); const base = pat(e1v[0], P);
  const idx = P.findIndex(([x, y]) => { const q = pat(e1v[0], [[x, y]]); return q.f === 1 && q.corners.length === 0; });
  P[idx] = [e1v[0] / 2, e1v[0] / 2, P[idx][2]]; const q = pat(e1v[0], P); nc++; if (q.f === base.f - 1 && !q.e1) ncok++;
  console.log('NC1 side square moved to centre: f', base.f, '->', q.f, 'E1pat', q.e1); }
// NC2: threshold 0.5 (wall contact only) must change the pattern of E1
{ const q = pat(e1v[0], e1v[1], 0.5); nc++; if (!(q.f === 11 && q.e1)) ncok++; console.log('NC2 threshold 1/2: f', q.f, 'E1pat', q.e1); }
// NC3: tampered side length (L/2 instead of L) must destroy the E1 pattern
{ let q; try { q = pat(e1v[0] / 2, e1v[1]); } catch (e) { q = { f: -1, e1: false }; } nc++; if (!(q.f === 11 && q.e1)) ncok++; console.log('NC3 side L/2: f', q.f, 'E1pat', q.e1); }
// INFO: threshold 1.2 leaves f = 11 for E1 (no square has scaled wall distance in [0.8, 1.2))
{ const q = pat(e1v[0], e1v[1], 1.2); console.log('INFO threshold 1.2: f', q.f, 'E1pat', q.e1); }
// NC4: mirror x -> L - x must keep f and the corner count and swap the L/R side counts
{ const P = e1v[1].map(([x, y, a]) => [e1v[0] - x, y, -a]); const a = pat(e1v[0], e1v[1]), b = pat(e1v[0], P); nc++;
  if (a.f === b.f && a.sides.L === b.sides.R && a.sides.R === b.sides.L && a.sides.B === b.sides.B) ncok++;
  console.log('NC4 mirror consistency', JSON.stringify(a.sides), JSON.stringify(b.sides)); }
console.log(`controls ${nc}, behave ${ncok}`);
process.exit(agree === n && bad.length === 0 && ncok === nc ? 0 : 1);
