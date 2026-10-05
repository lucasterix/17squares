// Independent exact replay: core restrictions preserve every feasible pose.
const fs=require('fs'),crypto=require('crypto'),cp=require('child_process');
const {R}=require('./poly_math.js'),core=require('./verify_tilt_core_cavity.js');
const boxCheck=require('./verify_core_box_propagation.js');
const sha=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
function check(v,m){if(!v)throw Error(m)}
function equal(a,b){return a.length===b.length&&a.every((box,i)=>box.every((axis,k)=>axis.every((v,j)=>v.cmp(b[i][k][j])===0)))}
function verify(path){
 const raw=fs.readFileSync(path),d=JSON.parse(raw);
 check(d.type==='core_constraint_chain_cover_v1'&&d.T==='4675530093604551/1000000000000000','scope');
 check(JSON.stringify(d.labels)===JSON.stringify(Array.from({length:d.n},(_,i)=>i))&&!(d.wall_contacts||[]).length&&!d.class_pose_cover,'unconditional product');
 let current=core.boxes(d);check(d.restrictions.length>0,'restriction chain');
 for(let step of d.restrictions){
  check(sha(step.file)===step.sha256,'restriction SHA');const a=JSON.parse(fs.readFileSync(step.file));
  check(a.n===d.n&&JSON.stringify(a.labels)===JSON.stringify(d.labels)&&!(a.wall_contacts||[]).length&&equal(core.boxes(a),current),'full restriction parent');
  if(a.type==='tilt_core_angle_cover_v1'){
   let r=core.verify(step.file);check(r.remaining_bounds!==null,'angle residual');
   current[a.target][2]=r.remaining_bounds.map(x=>new R(x));
  }else{
   check(a.type==='tilt_core_box_propagation_v1','restriction type');let r=boxCheck.verify(step.file);
   check(!r.chart_closed&&a.remaining_boxes!==null,'box residual');
   current=a.remaining_boxes.map(b=>b.map(axis=>axis.map(x=>new R(x))));
  }
 }
 check(sha(d.polynomial_certificate)===d.polynomial_certificate_sha256,'polynomial SHA');
 const p=JSON.parse(fs.readFileSync(d.polynomial_certificate));
 check(p.n===d.n&&JSON.stringify(p.labels)===JSON.stringify(d.labels)&&!(p.wall_contacts||[]).length&&!p.class_pose_cover,'residual hypotheses');
 let outer=core.boxes(p);check(current.every((b,i)=>b.every((axis,k)=>outer[i][k][0].cmp(axis[0])<=0&&axis[1].cmp(outer[i][k][1])<=0)),'full residual containment');
 let q=cp.spawnSync('/opt/homebrew/bin/node',['tools/verify_poly_chart.js',d.polynomial_certificate],{encoding:'utf8',maxBuffer:1024*1024});check(q.status===0,q.stderr);
 let r=JSON.parse(q.stdout);check(r.certificate_sha256===d.polynomial_certificate_sha256&&r.chart_closed&&r.open_leaves===0&&d.chart_closed&&d.open_leaves===0&&d.full_test_node_closed===false,'entire residual excluded');
 return {status:'PASS_EXACT_CLOSED_CORE_CONSTRAINT_CHAIN_COVER',certificate_sha256:crypto.createHash('sha256').update(raw).digest('hex'),n:d.n,chart_closed:true,open_leaves:0,closed_leaves:r.closed_leaves,restrictions:d.restrictions.length,contact_restricted:false,full_test_node_closed:false};
}
module.exports={verify};if(require.main===module){let p=process.argv[2],r=verify(p);fs.writeFileSync(p.replace(/\.json$/,'_js_verify.json'),JSON.stringify(r,null,2));console.log(JSON.stringify(r))}
