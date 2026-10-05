// Unabhängiger JS-Blattprüfer 'physisches Blatt' (F/schranke, 05.10.2026; Beweis PHYSISCHES_BLATT_BEWEIS.md).
// Gleiche Prüfungen wie tools/verify_physical_leaf.py, eigene exakte Bruchrechnung (BigInt):
//  Struktur des Knotens, Vollständigkeit der Wandzahl-Vertreter, Profil P_c(N) je Zertifikat, PASS und Abgleich der
//  Prüferberichte (Python und JS) samt SHA-256.
// usage: node verify_physical_leaf.js NODE.json CHAIN.json C2111 PY JS C2210 PY JS C2120 PY JS OUT.json
const fs = require('fs'), crypto = require('crypto')
const need = (v, s) => { if (!v) throw Error(s) }
const abs = a => a < 0n ? -a : a
function gcd(a, b) { a = abs(a); b = abs(b); while (b) [a, b] = [b, a % b]; return a }
function q(a, b = 1n) { a = BigInt(a); b = BigInt(b); need(b !== 0n, 'denominator'); if (b < 0n) { a = -a; b = -b } const g = gcd(a, b) || 1n; return [a / g, b / g] }
function p(s) { const t = String(s).split('/'); return q(t[0], t[1] || 1) }
const sub = (a, b) => q(a[0] * b[1] - b[0] * a[1], a[1] * b[1])
const le = (a, b) => a[0] * b[1] <= b[0] * a[1]
const eq = (a, b) => a[0] === b[0] && a[1] === b[1]
const str = a => a[1] === 1n ? String(a[0]) : a[0] + '/' + a[1]
const T = q(4675530093604551n, 10n ** 15n), D = q(4, 5), W6 = q(6, 5), Z = q(0)
const REPS = [[2, 1, 1, 1], [2, 2, 1, 0], [2, 1, 2, 0]]
const rot = b => [sub(T, b[3]), sub(T, b[2]), b[0], b[1]]
function eight(b) { const pos = []; let c = b; for (let i = 0; i < 4; i++) { pos.push(c); c = rot(c) } return pos.map(x => [x, 1]).concat(pos.map(x => [[sub(T, x[1]), sub(T, x[0]), x[2], x[3]], -1])) }
const canon = ps => ps.map(([b, s]) => b.map(str).join(',') + '|' + s).sort()
function dihedral(v) { const out = new Set(); for (let r = 0; r < 4; r++) { const w = v.slice(r).concat(v.slice(0, r)); out.add(w.join(',')); out.add([...w].reverse().join(',')) } return out }
const [nodeF, chainF] = process.argv.slice(2, 4)
const certs = [0, 1, 2].map(i => process.argv.slice(4 + 3 * i, 7 + 3 * i)), outF = process.argv[13]
const node = JSON.parse(fs.readFileSync(nodeF, 'utf8')), chain = JSON.parse(fs.readFileSync(chainF, 'utf8')).full
const corners = node.filter(c => c.name === 'corner'), mids = node.filter(c => c.name === 'mid')
need(corners.length === 1 && mids.length === 1, 'genau eine corner- und eine mid-Klasse')
const corner = corners[0], mid = mids[0]
need(Number(corner.n) === 4 && Number(mid.n) === 5, 'Zahlen')
const cb = corner.box.map(p), mb = mid.box.map(p)
need(le(Z, cb[0]) && le(cb[0], cb[1]) && le(cb[1], D) && le(Z, cb[2]) && le(cb[2], cb[3]) && le(cb[3], D), 'corner-Box')
need(eq(mb[0], W6) && eq(mb[1], sub(T, W6)) && eq(mb[2], Z) && eq(mb[3], D), 'mid-Box')
const ints = node.filter(c => c.name !== 'corner' && c.name !== 'mid')
need(ints.every(c => c.name.startsWith('int')), 'int-Klassen')
const crange = c => [str(p(chain[c.k0][0])), str(p(chain[c.k1 - 1][1]))]
// Wandzahlen
let nvec = 0
for (let a = 0; a < 3; a++) for (let b = 0; b < 3; b++) for (let c = 0; c < 3; c++) for (let d = 0; d < 3; d++) {
  if (a + b + c + d !== 5) continue; nvec++
  const ds = dihedral([a, b, c, d]); const hit = REPS.filter(r => ds.has(r.join(',')))
  need(hit.length === 1, 'Vertreter ' + [a, b, c, d])
}
need(nvec === 16, '16 Wandzahlvektoren')
const zones = [[Z, D, Z, D], [sub(T, D), T, Z, D], [sub(T, D), T, sub(T, D), T], [Z, D, sub(T, D), T]]
const walls = [[W6, sub(T, W6), Z, D]]; for (let i = 0; i < 3; i++) walls.push(rot(walls[walls.length - 1]))
const res = []
for (let i = 0; i < 3; i++) {
  const [cf, pyf, jsf] = certs[i], rep = REPS[i]
  const raw = fs.readFileSync(cf), sha = crypto.createHash('sha256').update(raw).digest('hex')
  const cert = JSON.parse(raw.toString('utf8'))
  need(cert.type === 'physical_profile_v1', 'Typ')
  need(cert.source_node.wall_counts.map(Number).join(',') === rep.join(','), 'Wandzahlen des Zertifikats')
  const expected = []
  for (const c of ints) expected.push(JSON.stringify([canon(eight(c.box.map(p))), crange(c), Number(c.n)]))
  for (const z of zones) expected.push(JSON.stringify([canon([[z, 1], [z, -1]]), crange(corner), 1]))
  walls.forEach((w, k) => { if (rep[k]) expected.push(JSON.stringify([canon([[w, 1], [w, -1]]), crange(mid), rep[k]])) })
  const got = cert.classes.map((cl, j) => JSON.stringify([canon(cl.pieces.map(pc => [pc.box.map(p), Number(pc.sign)])), [str(p(cl.chain_start)), str(p(cl.chain_end))], Number(cert.profile[j])]))
  need(JSON.stringify(got.sort()) === JSON.stringify(expected.sort()), 'Profil weicht ab ' + rep)
  const py = JSON.parse(fs.readFileSync(pyf, 'utf8')), js = JSON.parse(fs.readFileSync(jsf, 'utf8'))
  need(py.status === 'PASS' && js.status === 'PASS', 'Prüferstatus')
  need(py.certificate_sha256 === sha && js.certificate_sha256 === sha, 'SHA-256')
  need(String(py.surplus) === String(js.surplus) && JSON.stringify(py.classes.map(c => String(c.gamma))) === JSON.stringify(js.class_minima.map(String)), 'PY/JS-Abgleich')
  res.push({ counts: rep, certificate: cf, sha256: sha, surplus: String(js.surplus) })
}
const out = { status: 'PASS', node_classes: nodeF, certificates: res }
fs.writeFileSync(outF, JSON.stringify(out, null, 2)); console.log(JSON.stringify(out))
