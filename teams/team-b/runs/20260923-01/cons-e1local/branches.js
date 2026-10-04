'use strict';
// cons-e1local branch campaigns near E1 (LABELLED LOCAL SEARCH; discovery floats only).
// Usage (from this directory):  node branches.js <campaign> [--limit N] [--out DIR]  (default DIR = campaigns/)
// Campaigns: B0-smallkick, B1-release1, B2-release2, B3-flip, B4-permute, B5-kick, B6-rattler, C1-cluster-angle,
//            C2-sq7-angle, C3-release-continuation, B7-basinhop (3 chains x 120 steps, T=0.004),
//            B8-basinhop-mixed (same moves, hashed seeds, 3 chains x 100 steps)
// Output: campaigns/<campaign>/results.jsonl (append; resumable: finished branch ids are skipped),
//         campaigns/<campaign>/meta.json, FROZEN/<campaign>__<branch>.json if L < U with residuals >= 0.
const P = require('./pack.js');
const fs = require('fs');
const path = require('path');

const HERE = __dirname;
const E1PATH = path.join(HERE, '../../../../../archive/legacy_workspace/candidate_data.json');
const E1 = P.loadE1(E1PATH);
const U = E1.L; // float of the 60-digit E1 side; exact comparison is done only by the exact verifier
const WALLS = ['x>=0', 'y>=0', 'x<=L', 'y<=L'];

function rng(seed) { let s = seed >>> 0 || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; }
// rngMix: seed passed through a splitmix-style integer hash first (used by B8 only; the older
// campaigns keep rng() unchanged for replay).  Reason: xorshift32 with nearby small seeds gives
// strongly correlated FIRST outputs (found in B7: move type constant within each chain).
function rngMix(seed) { let h = (seed >>> 0) + 0x9e3779b9; h = Math.imul(h ^ (h >>> 16), 0x85ebca6b) >>> 0; h = Math.imul(h ^ (h >>> 13), 0xc2b2ae35) >>> 0; h = (h ^ (h >>> 16)) >>> 0; const r = rng(h || 1); for (let k = 0; k < 8; k++) r(); return r; }
function gaussF(r) { return () => Math.sqrt(-2 * Math.log(r() + 1e-300)) * Math.cos(2 * Math.PI * r()); }

// contacts of E1 (tol 1e-9): pairs and (square, wall) groups
const TC = P.tightContacts(E1.z, E1.L, 1e-9);
const CONTACTS = [
  ...TC.pairs.map(([i, j]) => ({ kind: 'pair', i, j, name: `pair ${i}-${j}` })),
  ...TC.walls.map(([i, w]) => ({ kind: 'wall', i, w: WALLS.indexOf(w), name: `wall sq${i} ${w}` })),
];
function releaseExtra(c, delta) { return c.kind === 'pair' ? { type: 'pair', i: c.i, j: c.j, delta } : { type: 'wall', i: c.i, w: c.w, delta }; }

const TILTED = [], AXIS = [];
for (let i = 0; i < 17; i++) (Math.abs(E1.z[3 * i + 2]) > 1e-9 ? TILTED : AXIS).push(i);

function* gen(campaign) {
  if (campaign === 'B1-release1') {
    for (const c of CONTACTS) for (const delta of [0.01, 0.03, 0.1, 0.25])
      yield { id: `${c.name}|d=${delta}`, family: 'release-one-contact', desc: `open contact ${c.name} to margin ${delta}, re-optimise all 17 squares; then drop the constraint and re-optimise`, stages: [{ extras: [releaseExtra(c, delta)] }, { extras: [] }] };
    // disjunction flips at the two corner-corner contacts: force a specific separating face
    const flips = [[6, 0, 9], [6, 3, 9], [9, 1, 6], [9, 2, 6], [12, 0, 16], [12, 1, 16], [16, 2, 12], [16, 3, 12]];
    for (const [o, f, j] of flips) for (const delta of [0, 0.03, 0.1])
      yield { id: `face F${f}(sq${o})<-sq${j}|d=${delta}`, family: 'disjunction-flip', desc: `force separation of sq${j} from sq${o} by face F${f} of sq${o} with margin ${delta}; then drop and re-optimise`, stages: [{ extras: [{ type: 'face', o, f, j, delta }] }, { extras: [] }] };
  } else if (campaign === 'B2-release2') {
    for (let a = 0; a < CONTACTS.length; a++) for (let b = a + 1; b < CONTACTS.length; b++) for (const delta of [0.03, 0.15])
      yield { id: `${CONTACTS[a].name}+${CONTACTS[b].name}|d=${delta}`, family: 'release-two-contacts', desc: `open two contacts to margin ${delta}; then drop constraints and re-optimise`, stages: [{ extras: [releaseExtra(CONTACTS[a], delta), releaseExtra(CONTACTS[b], delta)] }, { extras: [] }] };
  } else if (campaign === 'B3-flip') {
    const sets = [];
    for (const i of TILTED) sets.push([i]);
    for (let a = 0; a < TILTED.length; a++) for (let b = a + 1; b < TILTED.length; b++) sets.push([TILTED[a], TILTED[b]]);
    sets.push(TILTED.slice()); sets.push(TILTED.filter(i => i !== 7)); sets.push([7]);
    for (const S of sets) yield { id: `flip{${S.join(',')}}`, family: 'orientation-sign-flip', desc: `theta -> -theta for squares ${S.join(',')} (centres kept), feasibility repair, re-optimise`, mods: [{ flip: S }], stages: [{ extras: [] }] };
    for (const i of AXIS) for (const deg of [-20, -8, -3, 3, 8, 20])
      yield { id: `tilt-axis sq${i} ${deg}deg`, family: 'axis-square-tilt', desc: `set theta_${i} = ${deg} deg (was 0), re-optimise`, mods: [{ setAngle: [i, deg * Math.PI / 180] }], stages: [{ extras: [] }] };
  } else if (campaign === 'B4-permute') {
    for (const a of AXIS) for (const t of TILTED)
      yield { id: `swap sq${a}<->sq${t}`, family: 'permute-axis-tilted', desc: `exchange centres of axis square ${a} and tilted square ${t} (orientations stay with the squares), re-optimise`, mods: [{ swap: [a, t] }], stages: [{ extras: [] }] };
    const r = rng(20260923);
    for (let q = 0; q < 60; q++) {
      const a1 = AXIS[Math.floor(r() * AXIS.length)], t1 = TILTED[Math.floor(r() * TILTED.length)];
      let a2 = AXIS[Math.floor(r() * AXIS.length)], t2 = TILTED[Math.floor(r() * TILTED.length)];
      if (a2 === a1 || t2 === t1) continue;
      yield { id: `swap2 sq${a1}<->sq${t1},sq${a2}<->sq${t2}`, family: 'permute-two-swaps', desc: 'two simultaneous axis/tilted centre exchanges (seeded 20260923), re-optimise', mods: [{ swap: [a1, t1] }, { swap: [a2, t2] }], stages: [{ extras: [] }] };
    }
  } else if (campaign === 'B0-smallkick') {
    for (const sig of [1e-4, 1e-3, 1e-2]) for (let s = 1; s <= 30; s++)
      yield { id: `smallkick sigma=${sig} seed=${s}`, family: 'small-random-kick', desc: `nonlinear local-optimality probe: Gaussian kick of all 51 variables (sigma ${sig}), re-optimise`, mods: [{ kick: [sig, 5000 * s + 7] }], stages: [{ extras: [] }] };
  } else if (campaign === 'B5-kick') {
    for (const sig of [0.03, 0.1, 0.2, 0.35]) for (let s = 1; s <= 40; s++)
      yield { id: `kick sigma=${sig} seed=${s}`, family: 'random-kick', desc: `Gaussian kick of all centres (sigma ${sig}) and angles (sigma ${sig} rad), re-optimise`, mods: [{ kick: [sig, 1000 * s + Math.round(sig * 100)] }], stages: [{ extras: [] }] };
  } else if (campaign === 'B6-rattler') {
    const r = rng(777);
    for (let s = 0; s < 80; s++) {
      const x = 0.5 + r() * (U - 1), y = 0.5 + r() * (U - 1), t = (r() - 0.5) * Math.PI / 2;
      yield { id: `rattler9 -> (${x.toFixed(3)},${y.toFixed(3)},${(t * 180 / Math.PI).toFixed(1)}deg)`, family: 'rattler-relocation', desc: 'move rattler square 9 to a seeded random position/angle (seed 777), feasibility repair, re-optimise', mods: [{ place: [9, x, y, t] }], stages: [{ extras: [] }] };
    }
    for (const sq of [4, 13, 2]) for (const s of [-0.3, -0.15, 0.15, 0.3])
      yield { id: `slide sq${sq} by ${s}`, family: 'slider-move', desc: `translate square ${sq} by ${s} along its own u axis, re-optimise`, mods: [{ slide: [sq, s] }], stages: [{ extras: [] }] };
  }
}

// continuation families: sequential, warm-started
function contFamilies(campaign) {
  const fam = [];
  if (campaign === 'C1-cluster-angle') {
    const clus = TILTED.filter(i => i !== 7), th0 = E1.z[3 * clus[0] + 2];
    for (const dir of [1, -1]) { const steps = []; for (let k = 0; k <= 30; k++) steps.push(dir * k * 0.5); fam.push({ name: `cluster angle ${dir > 0 ? '+' : '-'}`, squares: clus, base: th0, stepsDeg: steps }); }
  } else if (campaign === 'C2-sq7-angle') {
    const th7 = E1.z[3 * 7 + 2];
    for (const dir of [1, -1]) { const steps = []; for (let k = 0; k <= 30; k++) steps.push(dir * k * 0.5); fam.push({ name: `sq7 angle ${dir > 0 ? '+' : '-'}`, squares: [7], base: th7, stepsDeg: steps }); }
  }
  else if (campaign === 'C3-release-continuation') {
    for (const c of CONTACTS) { const steps = []; for (let k = 0; k <= 20; k++) steps.push(k * 0.02); fam.push({ name: `release ${c.name}`, contact: c, steps }); }
  }
  return fam;
}

function applyMods(z0, mods) {
  const z = Float64Array.from(z0);
  for (const m of mods || []) {
    if (m.flip) for (const i of m.flip) z[3 * i + 2] = -z[3 * i + 2];
    if (m.setAngle) z[3 * m.setAngle[0] + 2] = m.setAngle[1];
    if (m.swap) { const [a, b] = m.swap; for (const q of [0, 1]) { const t = z[3 * a + q]; z[3 * a + q] = z[3 * b + q]; z[3 * b + q] = t; } }
    if (m.kick) { const g = gaussF(rng(m.kick[1])); for (let q = 0; q < 51; q++) z[q] += m.kick[0] * g(); for (let i = 0; i < 17; i++) { z[3 * i] = Math.min(Math.max(z[3 * i], 0.5), U - 0.5); z[3 * i + 1] = Math.min(Math.max(z[3 * i + 1], 0.5), U - 0.5); } }
    if (m.place) { const [i, x, y, t] = m.place; z[3 * i] = x; z[3 * i + 1] = y; z[3 * i + 2] = t; }
    if (m.slide) { const [i, s] = m.slide; z[3 * i] += s * Math.cos(z[3 * i + 2]); z[3 * i + 1] += s * Math.sin(z[3 * i + 2]); }
  }
  return z;
}

function summarize(o) {
  const d = P.distanceTo(o.z, o.L, E1.z, E1.L);
  const tc = P.tightContacts(o.z, o.L, 1e-9);
  return { L: o.L, L_minus_U: o.L - U, min_wall_residual: o.res.wall, min_pair_residual: o.res.pair, dist_E1: d.d, dist_sym: d.sym, n_tight_pairs: tc.pairs.length, n_tight_walls: tc.walls.length, slp_it: o.it, accepted: o.accepted };
}

function freezeIfBelow(campaign, id, o, extra) {
  if (!(o.L < U) || o.res.wall < 0 || o.res.pair < 0) return false;
  const dir = path.join(HERE, 'FROZEN'); fs.mkdirSync(dir, { recursive: true });
  const fn = path.join(dir, `${campaign}__${id.replace(/[^A-Za-z0-9=.+-]+/g, '_')}.json`);
  if (fs.existsSync(fn)) return true;
  fs.writeFileSync(fn, JSON.stringify({ note: 'FROZEN numerical candidate with float L < U(float); NOT certified; see REPORT.md', campaign, branch: id, runner: 'teams/team-b/runs/20260923-01/cons-e1local/branches.js', U_float: U, ...exportCfgFull(o), summary: summarize(o), extra }, null, 1));
  return true;
}
function exportCfgFull(o) { return { config: P.exportCfg(o.z, o.L), all_pair_residuals: P.allPairRes(o.z).filter(p => p[2] < 0.05) }; }

// Basin-hopping chains near E1 (campaign B7-basinhop): deterministic per (chain seed, step).
function runChains(campaign, resf, done, limit) {
  const B8 = campaign === 'B8-basinhop-mixed';
  const chains = B8 ? [{ c: 1, seed: 8001 }, { c: 2, seed: 8002 }, { c: 3, seed: 8003 }] : [{ c: 1, seed: 7001 }, { c: 2, seed: 7002 }, { c: 3, seed: 7003 }];
  const STEPS = B8 ? 100 : 120, T = 0.004;
  const RNG = B8 ? rngMix : rng;
  let n = 0, best = null;
  const prev = fs.existsSync(resf) ? fs.readFileSync(resf, 'utf8').split('\n').filter(l => l.trim()).map(l => JSON.parse(l)) : [];
  for (const ch of chains) {
    let cur = { z: Float64Array.from(E1.z), L: E1.L }, start = 1;
    const mine = prev.filter(r => r.chain === ch.c).sort((a, b) => a.step - b.step);
    if (mine.length) { const last = mine[mine.length - 1]; const cz = last.current_config; cur = { z: Float64Array.from(cz.squares.flatMap(q => [parseFloat(q.x), parseFloat(q.y), parseFloat(q.theta)])), L: parseFloat(cz.L) }; start = last.step + 1; }
    for (let step = start; step <= STEPS; step++) {
      if (n >= limit) return { n, best, exhausted: false };
      const r = RNG(ch.seed * 100003 + step);
      const u = r(); let mods, mdesc;
      if (u < 0.7) { const sig = [0.05, 0.1, 0.15, 0.25][Math.floor(r() * 4)]; mods = [{ kick: [sig, Math.floor(r() * 1e9)] }]; mdesc = `kick sigma ${sig}`; }
      else if (u < 0.85) {
        const tilted = [], axis = []; for (let i = 0; i < 17; i++) (Math.abs(fold0(cur.z[3 * i + 2])) > 0.05 ? tilted : axis).push(i);
        if (!tilted.length || !axis.length) { mods = [{ kick: [0.1, Math.floor(r() * 1e9)] }]; mdesc = 'kick sigma 0.1 (no swap possible)'; }
        else { const a = axis[Math.floor(r() * axis.length)], t = tilted[Math.floor(r() * tilted.length)]; mods = [{ swap: [a, t] }, { kick: [0.02, Math.floor(r() * 1e9)] }]; mdesc = `swap ${a}<->${t} + kick 0.02`; }
      } else { const i = Math.floor(r() * 17); mods = [{ flip: [i] }, { kick: [0.02, Math.floor(r() * 1e9)] }]; mdesc = `flip ${i} + kick 0.02`; }
      const ts = Date.now();
      const z0 = applyModsFrom(cur.z, mods, cur.L);
      const o = P.optimize(z0, cur.L, { maxit: 600 });
      const rec = { id: `chain ${ch.c} step ${step}`, family: 'basin-hopping-chain', chain: ch.c, step, move: mdesc, T };
      if (!o) { rec.status = 'failed'; rec.accepted = false; }
      else {
        const sm = summarize(o); Object.assign(rec, { stages: [sm], final_L: o.L, final_L_minus_U: o.L - U, config: P.exportCfg(o.z, o.L) });
        const acc = o.L < cur.L || r() < Math.exp(-(o.L - cur.L) / T);
        rec.accepted = acc; if (acc) cur = { z: o.z, L: o.L };
        if (!best || o.L < best.L) best = { L: o.L, id: rec.id };
        if (freezeIfBelow(campaign, rec.id, o, { chain: ch.c, step })) rec.frozen = true;
      }
      rec.current_L = cur.L; rec.current_config = P.exportCfg(cur.z, cur.L); rec.ms = Date.now() - ts;
      fs.appendFileSync(resf, JSON.stringify(rec) + '\n'); n++;
      if (n % 10 === 0) console.log(rec.id, rec.move, rec.final_L_minus_U, 'acc', rec.accepted, 'cur', (cur.L - U).toExponential(3));
    }
  }
  return { n, best, exhausted: true };
}
function fold0(a) { const q = Math.PI / 2; let r = ((a % q) + q) % q; return r > q / 2 ? r - q : r; }
function applyModsFrom(z0, mods, L) { // like applyMods but clamps kicks to the current container
  const z = applyMods(z0, mods.filter(m => !m.kick));
  for (const m of mods) if (m.kick) { const g = gaussF(rng(m.kick[1])); for (let q = 0; q < 51; q++) z[q] += m.kick[0] * g(); for (let i = 0; i < 17; i++) { z[3 * i] = Math.min(Math.max(z[3 * i], 0.5), L - 0.5); z[3 * i + 1] = Math.min(Math.max(z[3 * i + 1], 0.5), L - 0.5); } }
  return z;
}

function main() {
  const campaign = process.argv[2];
  const li = process.argv.indexOf('--limit'); const limit = li > 0 ? parseInt(process.argv[li + 1]) : Infinity;
  const oi = process.argv.indexOf('--out'); const outRoot = oi > 0 ? process.argv[oi + 1] : path.join(HERE, 'campaigns');
  const dir = path.join(outRoot, campaign); fs.mkdirSync(dir, { recursive: true });
  const resf = path.join(dir, 'results.jsonl');
  const done = new Set(), doneRecs = {}; if (fs.existsSync(resf)) for (const line of fs.readFileSync(resf, 'utf8').split('\n')) if (line.trim()) { let r; try { r = JSON.parse(line); } catch (e) { continue; } done.add(r.id); doneRecs[r.id] = r; }
  const t0 = Date.now(); let n = 0, best = null;
  const metaf = path.join(dir, 'meta.json');
  const meta = fs.existsSync(metaf) ? JSON.parse(fs.readFileSync(metaf, 'utf8')) : { campaign, sessions: [] };
  const sha = (f) => require('crypto').createHash('sha256').update(fs.readFileSync(path.join(HERE, f))).digest('hex');
  const sess = { start: new Date().toISOString(), node: process.version, argv: process.argv.slice(2), sha256: { 'pack.js': sha('pack.js'), 'branches.js': sha('branches.js') }, base_commit: '4ea6138 (runner files uncommitted at run time; spawner commits them)' };
  meta.sessions.push(sess);
  fs.writeFileSync(metaf, JSON.stringify(meta, null, 1)); // record session start (interrupted sessions stay visible)
  const fams = contFamilies(campaign);
  if (campaign === 'B7-basinhop' || campaign === 'B8-basinhop-mixed') {
    const out = runChains(campaign, resf, done, limit); n = out.n; best = out.best;
    sess.exhausted = out.exhausted; sess.end = new Date().toISOString(); sess.branches_run = n; sess.wall_s = (Date.now() - t0) / 1000; sess.best_this_session = best;
    fs.writeFileSync(metaf, JSON.stringify(meta, null, 1)); console.log('done', campaign, 'steps', n, 'best', best); return;
  }
  if (fams.length) {
    for (const F of fams) {
      let z = Float64Array.from(E1.z), L = E1.L;
      for (const sd of (F.stepsDeg || F.steps)) {
        const id = F.contact ? `${F.name} delta=${sd}` : `${F.name} delta=${sd}deg`;
        if (done.has(id)) { // resume: warm start from the recorded result of this completed step
          const rr = doneRecs[id]; if (rr && rr.config) { z = Float64Array.from(rr.config.squares.flatMap(q => [parseFloat(q.x), parseFloat(q.y), parseFloat(q.theta)])); L = parseFloat(rr.config.L); }
          continue;
        }
        if (n >= limit) break;
        let fixed = [], extras = [], desc;
        if (F.contact) { extras = [releaseExtra(F.contact, sd)]; desc = `contact ${F.contact.name} forced open to margin ${sd} (extra constraint); all 51 variables free; warm start from previous step`; }
        else { const th = F.base + sd * Math.PI / 180; for (const i of F.squares) z[3 * i + 2] = th; fixed = F.squares.map(i => 3 * i + 2); desc = `angles of squares ${F.squares.join(',')} fixed at E1 value + ${sd} deg; all other variables free; warm start from previous step`; }
        const ts = Date.now();
        const o = P.optimize(z, L, { fixed, extras, maxit: 600 });
        const rec = { id, family: 'continuation-' + campaign, desc, ms: Date.now() - ts };
        if (!o) { rec.status = 'failed'; } else {
          Object.assign(rec, summarize(o)); rec.config = P.exportCfg(o.z, o.L); rec.frozen = freezeIfBelow(campaign, id, o, { fixed_angles: F.squares || null, delta: sd, extras });
          z = Float64Array.from(o.z); L = o.L; if (!best || o.L < best.L) best = { L: o.L, id };
        }
        fs.appendFileSync(resf, JSON.stringify(rec) + '\n'); n++;
        console.log(id, rec.L_minus_U !== undefined ? rec.L_minus_U.toExponential(4) : rec.status, 'd', rec.dist_E1 !== undefined ? rec.dist_E1.toFixed(3) : '', rec.ms + 'ms');
      }
    }
  } else {
    for (const br of gen(campaign)) {
      if (n >= limit) break;
      if (done.has(br.id)) continue;
      const ts = Date.now();
      const z = applyMods(E1.z, br.mods);
      const rec = { id: br.id, family: br.family, desc: br.desc, mods: br.mods || [], stages: [] };
      let cur = null;
      for (let s = 0; s < br.stages.length; s++) {
        const st = br.stages[s];
        const o = s === 0 ? P.optimize(z, E1.L, { extras: st.extras, maxit: 600 }) : P.slp(cur.z, cur.L, { extras: st.extras, maxit: 600 });
        if (!o) { rec.stages.push({ status: 'failed' }); break; }
        const sm = summarize(o); sm.extras = st.extras; sm.extras_ok = o.extrasOK;
        rec.stages.push(sm); cur = o;
        if (freezeIfBelow(campaign, br.id + `|stage${s}`, o, { stage: s, extras: st.extras })) sm.frozen = true;
      }
      if (cur) { rec.final_L = cur.L; rec.final_L_minus_U = cur.L - U; rec.config = P.exportCfg(cur.z, cur.L); if (!best || cur.L < best.L) best = { L: cur.L, id: br.id }; }
      rec.ms = Date.now() - ts;
      fs.appendFileSync(resf, JSON.stringify(rec) + '\n'); n++;
      if (n % 20 === 0) console.log(n, br.id, rec.final_L_minus_U, rec.ms + 'ms', 'elapsed', ((Date.now() - t0) / 1000).toFixed(0) + 's');
    }
  }
  sess.exhausted = !(n >= limit); // true if every branch of the generator is now done
  sess.end = new Date().toISOString(); sess.branches_run = n; sess.wall_s = (Date.now() - t0) / 1000; sess.best_this_session = best;
  fs.writeFileSync(metaf, JSON.stringify(meta, null, 1));
  console.log('done', campaign, 'branches', n, 'wall', ((Date.now() - t0) / 1000).toFixed(1), 's; best', best);
}
main();
