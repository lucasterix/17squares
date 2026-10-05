// Unabhängige Komposition notwendiger Normalformen mit geschlossenem Endkasten.
const fs=require('fs'),crypto=require('crypto'),cp=require('child_process'),{R,Z}=require('./poly_math.js');
function assert(b,s){if(!b)throw Error(s)}
function sha(p){return crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')}
const NF={axis_pair_normalform_v1:'./verify_axis_pair_normalform.js',upper_left_corner_normalform_v1:'./verify_upper_left_corner_normalform.js',right_wall_axis_normalform_v1:'./verify_right_wall_axis_normalform.js',monotone_wall_push_v1:'./verify_monotone_wall_push.js'};
NF.axis_pair_normalform_v2='./verify_axis_pair_normalform.js';
NF.axis_pair_normalform_v3='./verify_axis_pair_normalform.js';
NF.axis_pair_normalform_v4='./verify_axis_pair_normalform.js';
NF.axis_pair_quadrant_normalform_v1='./verify_axis_pair_quadrant_normalform.js';
NF.axis_pair_quadrant_normalform_v2='./verify_axis_pair_quadrant_normalform.js';
NF.axis_pair_quadrant_normalform_v3='./verify_axis_pair_quadrant_normalform.js';
NF.upper_left_corner_quadrant_normalform_v1='./verify_upper_left_corner_quadrant_normalform.js';
NF.wall_angle_restriction_v1='./verify_wall_angle_restriction.js';
NF.upper_left_corner_normalform_v3='./verify_upper_left_corner_normalform.js';
NF.right_wall_axis_normalform_v3='./verify_right_wall_axis_normalform.js';
NF.upper_left_corner_normalform_v2='./verify_upper_left_corner_normalform.js';
NF.right_wall_axis_normalform_v2='./verify_right_wall_axis_normalform.js';
function same(a,b){return JSON.stringify(a)===JSON.stringify(b)}
const T=new R('4675530093604551/1000000000000000');
function verify(path){
 const d=JSON.parse(fs.readFileSync(path)),n=d.n;assert(d.type==='normalform_poly_cover_v1'&&new R(d.T).cmp(T)===0,'cover type/container');assert(n>=1&&same(d.labels,Array.from({length:n},(_,i)=>i))&&d.normalforms.length,'cover labels');assert(d.center.length===3*n&&d.radii.length===3*n&&d.radii.every(r=>new R(r).cmp(Z)>=0),'cover boxes');
 let c=d.center,r=d.radii;for(const rec of d.normalforms){assert(sha(rec.path)===rec.sha256,'normalform SHA');const nf=JSON.parse(fs.readFileSync(rec.path));assert(NF[nf.type]&&new R(nf.T).cmp(T)===0&&same(nf.labels,d.labels)&&same(nf.center,c)&&same(nf.radii,r),'normalform chain');
  let v;if(nf.type==='monotone_wall_push_v1'){const q=cp.spawnSync('/opt/homebrew/bin/node',['tools/verify_monotone_wall_push.js',rec.path],{encoding:'utf8',maxBuffer:1024*1024});assert(q.status===0,q.stderr);v=JSON.parse(q.stdout)}else v=require(NF[nf.type]).verify(rec.path);
  assert(v.certificate_sha256===rec.sha256,'fresh normalform replay');c=nf.proof.inner_center;r=nf.proof.inner_radii;
 }
 const p=d.polynomial_certificate;assert(sha(p)===d.polynomial_certificate_sha256,'polynomial SHA');const b=JSON.parse(fs.readFileSync(p));assert(['geometric_local_poly_farkas_v1','rotated_poly_cover_v1'].includes(b.type)&&new R(b.T).cmp(T)===0&&b.n===n&&same(b.labels,d.labels),'free endpoint body');assert(!(b.orders||[]).length&&!(b.wall_contacts||[]).length&&!b.class_pose_cover&&!(b.class_angle_caps||[]).length,'endpoint hypotheses');assert(b.center.length===3*n&&b.radii.length===3*n,'endpoint dimensions');
 for(let i=0;i<3*n;i++){const cc=new R(c[i]),rr=new R(r[i]),bc=new R(b.center[i]),br=new R(b.radii[i]);assert(br.cmp(Z)>=0&&bc.add(br.neg()).cmp(cc.add(rr.neg()))<=0&&cc.add(rr).cmp(bc.add(br))<=0,'endpoint containment')}
 const tool=b.type==='rotated_poly_cover_v1'?'tools/verify_rotated_poly_cover.js':'tools/verify_poly_chart.js',q=cp.spawnSync('/opt/homebrew/bin/node',[tool,p],{encoding:'utf8',maxBuffer:1024*1024});assert(q.status===0,q.stderr);const v=JSON.parse(q.stdout);assert(v.certificate_sha256===d.polynomial_certificate_sha256&&v.chart_closed&&v.open_leaves===0&&d.chart_closed&&d.open_leaves===0,'fresh closed endpoint');
 return {status:'PASS_EXACT_CLOSED_NORMALFORM_POLY_COVER',certificate_sha256:sha(path),n,normalforms:d.normalforms.length,chart_closed:true,closed_leaves:v.closed_leaves,open_leaves:0,full_test_node_closed:false};
}
module.exports={verify};
if(require.main===module){const path=process.argv[2],out=verify(path);fs.writeFileSync(path.replace(/\.json$/,'_js_verify.json'),JSON.stringify(out,null,2)+'\n');console.log(JSON.stringify(out));}
