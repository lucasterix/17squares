'use strict';
// start_stats.js OUT.json [NSTARTS]     (descriptive statistics of the START layouts only; no optimisation)
// For each family of assembly.js, generate NSTARTS starts exactly as the runner does (seed mixSeed(9000+f, i))
// and measure the structure a start carries before any optimisation:
//   axis     = squares with folded tilt |t| < 2 deg
//   cogroup  = size of the largest set of TILTED squares (|t| >= 2 deg) whose signed folded tilts lie within 3 deg
//   wallrow  = squares with |t| < 2 deg whose centre is within 0.75 (scaled to side 4.7) of a wall
// A uniform start has independent angles, so a large co-oriented tilted group or many axis squares along
// walls is exponentially rare; the structured families put such groups in by construction.
const fs = require('fs');
const path = require('path');
const Module = require('module');
const file = path.join(__dirname, 'assembly.js');
const src = fs.readFileSync(file, 'utf8').replace(/\nmain\(\);\s*$/, '\nmodule.exports = { FAMILIES, makeRng, mixSeed, fold, N };\n');
const m = new Module(file, module); m.filename = file; m.paths = Module._nodeModulePaths(__dirname); m._compile(src, file);
const A = m.exports;
const [out, nS] = process.argv.slice(2);
const NS = Number(nS || 2000);
const res = {};
Object.keys(A.FAMILIES).forEach((fam, f) => {
  const acc = { axis: 0, cogroup: 0, wallrow: 0, cogroup_ge5: 0, cogroup_ge7: 0 };
  for (let i = 0; i < NS; i++) {
    const rng = A.makeRng(A.mixSeed(9000 + f, i));
    const st = A.FAMILIES[fam](rng, i);
    const z = st.z, sc = 4.7 / st.L0;
    const t = [], tilted = [];
    let axis = 0, wallrow = 0;
    for (let k = 0; k < A.N; k++) {
      const a = A.fold(z[3 * k + 2]) * 180 / Math.PI; t.push(a);
      const x = z[3 * k] * sc, y = z[3 * k + 1] * sc;
      if (Math.abs(a) < 2) { axis++; if (Math.min(x, y, 4.7 - x, 4.7 - y) < 0.75) wallrow++; } else tilted.push(a);
    }
    tilted.sort((p, q) => p - q);
    let best = 0;
    for (let a = 0, b = 0; b < tilted.length; b++) { while (tilted[b] - tilted[a] > 3) a++; best = Math.max(best, b - a + 1); }
    acc.axis += axis; acc.wallrow += wallrow; acc.cogroup += best; if (best >= 5) acc.cogroup_ge5++; if (best >= 7) acc.cogroup_ge7++;
  }
  res[fam] = { starts: NS, mean_axis: acc.axis / NS, mean_wallrow_axis: acc.wallrow / NS, mean_largest_cooriented_tilted_group: acc.cogroup / NS,
    frac_group_ge5: acc.cogroup_ge5 / NS, frac_group_ge7: acc.cogroup_ge7 / NS };
  console.log(fam, JSON.stringify(res[fam]));
});
fs.writeFileSync(out, JSON.stringify({ method: 'start_stats.js: structure of START layouts (before optimisation); descriptive only', families: res }, null, 1) + '\n');
