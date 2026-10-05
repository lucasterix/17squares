// Unabhängige rationale Rekonstruktion: vier zweivariate Bernsteinbelege.
const fs=require('fs'),crypto=require('crypto');
const {R,Z,add,scale,C,V,mul,terms,choose}=require('./poly_math.js');
function assert(b,s){if(!b)throw Error(s)}
const E=new R(1,100);
function numerator(owner,order){
 const s=V(0),d=V(1),a=order==='A_ge_C'?add(s,d):s,c=order==='A_ge_C'?s:add(s,d);
 const aa=mul(a,a),cc=mul(c,c),Da=add(C(1),aa),Dc=add(C(1),cc),Ca=add(C(1),scale(aa,-1)),Cc=add(C(1),scale(cc,-1));
 const Ha=add(Ca,scale(a,2)),Hc=add(Cc,scale(c,2)),o=owner==='A'?a:c,Do=owner==='A'?Da:Dc,ko=add(C(1),scale(mul(o,o),-1));
 const cd=add(mul(Ca,Cc),scale(mul(a,c),4)),sd=scale(mul(add(a,scale(c,-1)),add(C(1),mul(a,c))),2),rel=add(cd,scale(sd,order==='A_ge_C'?1:-1));
 return add(mul(mul(Hc,Da),ko),scale(mul(mul(o,Hc),Da),2),scale(mul(mul(o,Ha),Dc),-2),mul(add(mul(Da,Dc),rel),Do),scale(mul(mul(Ca,Dc),ko),2),scale(mul(mul(Da,Dc),ko),-5));
}
function record(owner,order){
 const p=numerator(owner,order),power=Array.from(p,([k,v])=>{const m=new Map(terms(k));return [m.get(0)||0,m.get(1)||0,v.str()]}).sort((x,y)=>x[0]-y[0]||x[1]-y[1]);
 const degrees=[0,1].map(i=>Math.max(0,...power.map(x=>x[i]))),bernstein=[];
 for(let i=0;i<=degrees[0];i++)for(let j=0;j<=degrees[1];j++){
  let b=Z;for(const [a,c,v]of power)if(a<=i&&c<=j)b=b.add(new R(v).mul(E.pow(a+c)).mul(new R(choose(i,a),choose(degrees[0],a))).mul(new R(choose(j,c),choose(degrees[1],c))));
  assert(b.cmp(Z)>=0,'negative Bernstein coefficient');bernstein.push([i,j,b.str()]);
 }
 return {owner,order,degrees,power,bernstein};
}
function expected(){return {type:'axis_pair_dominance_constants_v1',angle_bound:E.str(),cases:['A','C'].flatMap(o=>['A_ge_C','A_le_C'].map(k=>record(o,k)))}}
function verify(path){
 const d=JSON.parse(fs.readFileSync(path));assert(JSON.stringify(d)===JSON.stringify(expected()),'constant reconstruction');
 return {status:'PASS_EXACT_AXIS_PAIR_DOMINANCE_CONSTANTS',certificate_sha256:crypto.createHash('sha256').update(fs.readFileSync(path)).digest('hex'),cases:4,coefficients:d.cases.reduce((s,r)=>s+r.bernstein.length,0)};
}
module.exports={verify};
if(require.main===module){const path=process.argv[2],out=verify(path);fs.writeFileSync(path.replace(/\.json$/,'_js_verify.json'),JSON.stringify(out,null,2)+'\n');console.log(JSON.stringify(out));}
