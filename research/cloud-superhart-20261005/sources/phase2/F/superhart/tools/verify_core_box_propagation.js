// Unabhängige rationale Folgerung von Lagegrenzen; keine LP-Abhängigkeit.
const fs=require('fs'),crypto=require('crypto');
const {R}=require('./poly_math.js');
const {cover,boxes}=require('./verify_tilt_core_cavity.js');
function assert(x,m){if(!x)throw Error(m)}
const DEN=1n<<24n,hash=b=>crypto.createHash('sha256').update(b).digest('hex');
function down(x){let n=x.n*DEN,d=x.d;return new R(n>=0n?n/d:(n-d+1n)/d,DEN)}
function up(x){return down(x.neg()).neg()}
const min=(a,b)=>a.cmp(b)<=0?a:b,max=(a,b)=>a.cmp(b)>=0?a:b;
function fresh(old,pieces){if(!pieces.length)return null;let points=pieces.flat();return [0,1].map(k=>[max(old[k][0],down(points.map(p=>p[k]).reduce(min))),min(old[k][1],up(points.map(p=>p[k]).reduce(max)))])}
function verify(path){
 let raw=fs.readFileSync(path),d=JSON.parse(raw);
 assert(d.type==='tilt_core_box_propagation_v1'&&d.T==='4675530093604551/1000000000000000','type/T');
 assert(JSON.stringify(d.labels)===JSON.stringify(Array.from({length:d.n},(_,i)=>i)),'labels');
 let B=boxes(d),closed=false;
 for(let index=0;index<d.steps.length;index++){
  let step=d.steps[index];assert(!closed,'step after contradiction');
  assert(Number.isInteger(step.target)&&step.target>=0&&step.target<B.length,'target');
  let [proof,pieces]=cover(B,step.target,new R(step.proof.epsilon),true);
  assert(JSON.stringify(proof)===JSON.stringify(step.proof),'cavity reconstruction');
  let expected=fresh(B[step.target],pieces),out=expected===null?null:expected.map(axis=>axis.map(v=>v.str()));
  assert(JSON.stringify(step.new_bounds)===JSON.stringify(out),'outer rational position hull');
  if(expected===null){closed=true;assert(index===d.steps.length-1,'last contradiction')}
  else{assert(expected.every(([a,b])=>a.cmp(b)<=0),'nonempty bounds');B[step.target][0]=expected[0];B[step.target][1]=expected[1]}
 }
 let remaining=closed?null:B.map(b=>b.map(axis=>axis.map(v=>v.str())));
 assert(JSON.stringify(remaining)===JSON.stringify(d.remaining_boxes)&&d.chart_closed===closed&&d.open_leaves===(closed?0:1),'remaining box scope');
 return {status:'PASS_EXACT_'+(closed?'CLOSED':'PARTIAL')+'_TILT_CORE_BOX_PROPAGATION',certificate_sha256:hash(raw),n:d.n,steps:d.steps.length,chart_closed:closed,open_leaves:closed?0:1,full_test_node_closed:false};
}
module.exports={verify};
if(require.main===module){let path=process.argv[2],out=verify(path);fs.writeFileSync(path.replace(/\.json$/,'_js_verify.json'),JSON.stringify(out,null,2));console.log(JSON.stringify(out))}
