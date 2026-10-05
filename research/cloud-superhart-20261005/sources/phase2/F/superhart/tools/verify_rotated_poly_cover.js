// Physischer Ausschluss durch frischen gedrehten rationalen Polynom-Replay.
const fs=require('fs'),crypto=require('crypto'),cp=require('child_process');
const api=require('./poly_math.js'),rotation=require('./rotation_chart_math.js').make(api);
function assert(v,s){if(!v)throw Error(s)}
function sha(p){return crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')}
const path=process.argv[2],d=JSON.parse(fs.readFileSync(path)),T=new api.R('4675530093604551/1000000000000000');
assert(d.type==='rotated_poly_cover_v1'&&new api.R(d.T).cmp(T)===0&&JSON.stringify(d.labels)===JSON.stringify(Array.from({length:d.n},(_,i)=>i))&&!(d.wall_contacts||[]).length&&!d.class_pose_cover,'free physical cover');
assert(sha(d.polynomial_certificate)===d.polynomial_certificate_sha256,'rotated body hash');
const b=JSON.parse(fs.readFileSync(d.polynomial_certificate)),rec=b.coordinate_rotation;
assert(b.n===d.n&&JSON.stringify(b.labels)===JSON.stringify(d.labels)&&JSON.stringify(d.center)===JSON.stringify(rec.physical_center)&&JSON.stringify(d.radii)===JSON.stringify(rec.physical_radii),'physical window binding');
const rebuilt=rotation.reconstruct(rec,d.n,T);
assert(JSON.stringify(rebuilt.center.map(x=>x.str()))===JSON.stringify(b.center)&&JSON.stringify(rebuilt.radii.map(x=>x.str()))===JSON.stringify(b.radii),'complete rotated domain');
const q=cp.spawnSync('/opt/homebrew/bin/node',['tools/verify_rotated_poly_chart.js',d.polynomial_certificate],{encoding:'utf8',maxBuffer:1024*1024});assert(q.status===0,q.stderr);
const v=JSON.parse(q.stdout);assert(v.certificate_sha256===d.polynomial_certificate_sha256&&v.chart_closed&&v.open_leaves===0&&d.chart_closed&&d.open_leaves===0,'rotated closure');
const out={status:'PASS_EXACT_CLOSED_ROTATED_POLY_COVER',certificate_sha256:sha(path),n:d.n,chart_closed:true,closed_leaves:v.closed_leaves,open_leaves:0,full_test_node_closed:false};
fs.writeFileSync(path.replace(/\.json$/,'_js_verify.json'),JSON.stringify(out,null,2)+'\n');console.log(JSON.stringify(out));
