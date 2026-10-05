// Unabhängige rationale positive Gegenkontrolle eines freien Unterkastens.
const fs=require('fs'),crypto=require('crypto');
const {R,Z,ONE,HALF}=require('./poly_math.js');
function assert(b,s){if(!b)throw Error(s)}
function sha(p){return crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')}
function sub(a,b){return a.add(b.neg())}
function div(a,b){assert(b.n!==0n,'zero denominator');return a.mul(new R(b.d,b.n))}
function min(a,b){return a.cmp(b)<=0?a:b}function max(a,b){return a.cmp(b)>=0?a:b}
let path=process.argv[2],d=JSON.parse(fs.readFileSync(path)),T=new R('4675530093604551/1000000000000000');
assert(d.type==='free_rational_subpacking_witness_v1'&&new R(d.T).cmp(T)===0&&sha(d.input)===d.input_sha256,'witness binding');
let inp=JSON.parse(fs.readFileSync(d.input)),n=inp.labels.length;
assert(n>0&&n<17&&d.poses.length===n&&inp.center.length===3*n&&inp.radii.length===3*n,'subpacking dimension');
let boxes=inp.center.map((c,i)=>{let C=new R(c),r=new R(inp.radii[i]);return [sub(C,r),C.add(r)]});
let poses=d.poses.map(p=>p.map(x=>new R(x))),axes=[],margins=[];
for(let i=0;i<n;i++){
 assert(poses[i].length===3,'pose dimension');let [x,y,t]=poses[i];
 for(let k=0;k<3;k++)assert(boxes[3*i+k][0].cmp(poses[i][k])<=0&&poses[i][k].cmp(boxes[3*i+k][1])<=0,'input containment');
 let den=ONE.add(t.pow(2)),co=div(sub(ONE,t.pow(2)),den),si=div(t.mul(2),den),h=co.abs().add(si.abs()).mul(HALF);
 margins.push(sub(x,h),sub(sub(T,x),h),sub(y,h),sub(sub(T,y),h));axes.push([[co,si],[si.neg(),co]]);
}
for(let j=0;j<n;j++)for(let i=0;i<j;i++){
 let dx=sub(poses[j][0],poses[i][0]),dy=sub(poses[j][1],poses[i][1]),sep=[];
 for(let [own,other]of [[i,j],[j,i]])for(let [u,v]of axes[own]){
  let support=axes[other].reduce((s,[a,b])=>s.add(u.mul(a).add(v.mul(b)).abs()),Z).mul(HALF).add(HALF);
  sep.push(sub(u.mul(dx).add(v.mul(dy)).abs(),support));
 }
 margins.push(sep.reduce(max));
}
let margin=margins.reduce(min);assert(margin.cmp(Z)>=0,'strict nonintersection / walls');
let out={status:'PASS_EXACT_SUBPACKING_WITNESS',certificate_sha256:sha(path),n,min_margin:margin.str(),full_17_counterexample:false,scope:'Nur positive Gegenkontrolle des angegebenen freien Unterpackungskastens'};
fs.writeFileSync(path.replace(/\.json$/,'_js_verify.json'),JSON.stringify(out,null,2)+'\n');console.log(JSON.stringify(out));
