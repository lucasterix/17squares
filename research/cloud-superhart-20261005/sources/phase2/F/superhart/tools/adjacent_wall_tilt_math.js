// Unabhängige rationale Rekonstruktion der Nachbarwand-Neigungsgrenze.
const fs=require('fs'),crypto=require('crypto');
const {R,Z,ONE,HALF}=require('./poly_math.js');
const CERT='data/adjacent_wall_tilt_cap_constants.json',SHA='72e5aacd567e550e162fd130de8cc55575c0c57bf6557f38a53df79325e72519';
function assert(x,m){if(!x)throw Error(m)}
function sha(p){return crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')}
function sub(a,b){return a.add(b.neg())}function min(a,b){return a.cmp(b)<0?a:b}function max(a,b){return a.cmp(b)>0?a:b}
function choose(n,k){let x=1;for(let i=1;i<=k;i++)x=x*(n-i+1)/i;return x}
function check(){
 assert(sha(CERT)===SHA,'analytic cap proof hash');let d=JSON.parse(fs.readFileSync(CERT)),v=new R(53,6000),b=new R(1587,1024),H=new R(20711,50000);
 assert(d.type==='analytic_adjacent_wall_tilt_cap_constants_v1'&&d.T==='4675530093604551/1000000000000000','lemma constants');
 let error=v.add(v.pow(2).mul(new R(3,2)));assert(error.str()===d.support_error_exact&&error.cmp(new R(1,100))<0,'support loss');
 assert(H.add(v).add(H.mul(v)).cmp(1)<0&&H.cmp(new R(5,12))<0,'relative angle sector');let sin=H.mul(2).mul(new R(ONE.add(H.pow(2)).d,ONE.add(H.pow(2)).n));assert(sin.cmp(new R(3,4))<0,'sin upper');
 function h(t){let num=ONE.add(t.pow(2).neg()).add(t.mul(2)),den=ONE.add(t.pow(2)).mul(2);return num.mul(new R(den.d,den.n))}
 assert(h(new R(1,25)).str()==='337/626'&&h(H).cmp(new R(337,626))>0,'concave height lower');
 let gap=HALF.add(new R(337,626).mul(2)).add(new R('-1/100')).add(b.neg()).add(new R('-371/30000'));
 assert(gap.cmp(Z)>0&&gap.str()===d.positive_vertical_gap,'neighbor vertical gap');
 assert(b.cmp(new R(31,20))<0&&new R(149,50).add(new R(-5,6).mul(new R(31,20))).cmp(new R(5,3))>0,'positive polynomial coarse bound');
 let squareMargin=new R(29,100).add(new R(5,3).mul(new R(33,100).pow(2)).neg());assert(squareMargin.str()==='217/2000'&&squareMargin.str()===d.positive_u_coarse_margin,'positive square identity');
 let coeff=[new R(149,100).add(b.neg()),new R(3,5),new R(-1,50),new R(-7,5),b.add(new R(49,100))];assert(JSON.stringify(coeff.map(x=>x.str()))===JSON.stringify(d.negative_polynomial_coefficients),'negative angle polynomial');
 let a=new R(3,25),width=sub(H,a),power=Array.from({length:5},(_,k)=>{let x=Z;for(let j=k;j<5;j++)x=x.add(coeff[j].mul(choose(j,k)).mul(a.pow(j-k)).mul(width.pow(k)));return x}),bern=Array.from({length:5},(_,i)=>{let x=Z;for(let k=0;k<=i;k++)x=x.add(power[k].mul(new R(choose(i,k),choose(4,k))));return x});
 assert(bern.every(x=>x.cmp(Z)>0)&&JSON.stringify(bern.map(x=>x.str()))===JSON.stringify(d.negative_bernstein),'full negative-angle Bernstein rectangle');return d;
}
function image(B,g,T){let pts=[];for(let xx of B[0])for(let yy of B[1]){let x=xx,y=yy;for(let j=0;j<g%4;j++){let nx=sub(T,y);y=x;x=nx}if(g>=4)[x,y]=[y,x];pts.push([x,y])}return [[pts.map(p=>p[0]).reduce(min),pts.map(p=>p[0]).reduce(max)],[pts.map(p=>p[1]).reduce(min),pts.map(p=>p[1]).reduce(max)],g<4?B[2]:[B[2][1].neg(),B[2][0].neg()]]}
function derive(center,radii,n,T){check();let C=center.map(x=>new R(x)),D=radii.map(x=>new R(x)),boxes=Array.from({length:n},(_,i)=>Array.from({length:3},(_,k)=>[sub(C[3*i+k],D[3*i+k]),C[3*i+k].add(D[3*i+k])])),out=new Map();
 for(let a=0;a<n;a++)for(let b=0;b<n;b++){if(a===b)continue;for(let g=0;g<8;g++){let A=image(boxes[a],g,T),B=image(boxes[b],g,T);
  if(!(A[0][0].cmp(sub(T,new R(6,5)))>=0&&A[0][1].cmp(sub(T,new R(4,5)))<=0&&A[1][1].cmp(new R(4,5))<=0))continue;
  if(!(B[0][0].cmp(sub(T,new R(697,1024)))>=0&&B[0][1].cmp(sub(T,HALF))<=0&&B[1][0].cmp(new R(371,256))>=0&&B[1][1].cmp(new R(1587,1024))<=0&&B[2][0].cmp(new R(-53,6000))>=0&&B[2][1].cmp(new R(53,6000))<=0))continue;
  let sign,cap;if(A[2][0].cmp(Z)>=0&&A[2][1].cmp(new R(20711,50000))<=0){sign=1;cap=new R(1,25)}else if(A[2][0].cmp(new R(-20711,50000))>=0&&A[2][1].cmp(Z)<=0){sign=-1;cap=new R(3,25)}else continue;
  let coefficient=sign*(g<4?1:-1);if(max(boxes[a][2][0].mul(coefficient),boxes[a][2][1].mul(coefficient)).cmp(cap)<=0)continue;
  let key=a+','+coefficient,rec={square:a,neighbor:b,g,local_sign:sign,coefficient,cap:cap.str(),certificate:CERT,sha256:SHA};if(!out.has(key)||cap.cmp(new R(out.get(key).cap))<0)out.set(key,rec);
 }}return Array.from(out.values()).sort((a,b)=>a.square-b.square||a.coefficient-b.coefficient);
}
module.exports={check,derive,image,SHA,CERT};
if(require.main===module){check();let out={status:'PASS_EXACT_ADJACENT_WALL_TILT_CAP_CONSTANTS',sha256:SHA,whole_test_node_closed:false};fs.writeFileSync(CERT.replace(/\.json$/,'_js_verify.json'),JSON.stringify(out,null,2));console.log(JSON.stringify(out))}
