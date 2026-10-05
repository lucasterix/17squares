// Unabhängige Rekonstruktion aller zwölf signierten Bernsteinbelege.
const fs=require('fs'),crypto=require('crypto'),{R,Z,add,scale,C,V,mul,terms,choose}=require('./poly_math.js');
function assert(b,s){if(!b)throw Error(s)}
const E=new R(1,100),CYMAX=new R(3,5);
function numerator(sa,sc,order,owner,CYMAX=new R(3,5)){
 const s=V(0),d=V(1),av=order==='independent'?s:order==='A_ge_C'?add(s,d):s,cv=order==='independent'?d:order==='A_ge_C'?s:add(s,d),a=scale(av,sa),c=scale(cv,sc),aa=mul(a,a),cc=mul(c,c),Da=add(C(1),aa),Dc=add(C(1),cc),Ca=add(C(1),scale(aa,-1)),Cc=add(C(1),scale(cc,-1));
 const Ha=add(Ca,scale(av,2)),Hc=add(Cc,scale(cv,2)),o=owner==='A'?a:c,os=owner==='A'?sa:sc,Do=owner==='A'?Da:Dc,ko=add(C(1),scale(mul(o,o),-1)),rel=add(mul(Ca,Cc),scale(mul(a,c),4),scale(mul(add(a,scale(c,-1)),add(C(1),mul(a,c))),2*(sa===sc?sa*(order==='A_ge_C'?1:-1):sa)));
 const N=add(mul(mul(Hc,Da),ko),os===1?scale(mul(mul(o,Hc),Da),2):scale(mul(mul(o,Da),Dc),CYMAX.mul(4)),scale(mul(mul(o,Ha),Dc),-2),mul(add(mul(Da,Dc),rel),Do));
 return sa===1?add(N,scale(mul(mul(Ca,Dc),ko),2),scale(mul(mul(Da,Dc),ko),-5)):add(N,scale(mul(mul(Ca,Dc),ko),5),scale(mul(mul(a,Dc),ko),-2),scale(mul(mul(Da,Dc),ko),-8));
}
function record(sa,sc,order,owner,E=new R(1,100),CYMAX=new R(3,5)){
 const p=numerator(sa,sc,order,owner,CYMAX),power=Array.from(p,([k,v])=>{const m=new Map(terms(k));return [m.get(0)||0,m.get(1)||0,v.str()]}).sort((x,y)=>x[0]-y[0]||x[1]-y[1]),degrees=[0,1].map(i=>Math.max(0,...power.map(x=>x[i]))),bernstein=[];
 for(let i=0;i<=degrees[0];i++)for(let j=0;j<=degrees[1];j++){let b=Z;for(const [a,c,v]of power)if(a<=i&&c<=j)b=b.add(new R(v).mul(E.pow(a+c)).mul(new R(choose(i,a),choose(degrees[0],a))).mul(new R(choose(j,c),choose(degrees[1],c))));assert(b.cmp(Z)>=0,'negative Bernstein');bernstein.push([i,j,b.str()])}
 return {sign_A:sa,sign_C:sc,order,owner,degrees,power,bernstein};
}
function expected(wide=false){const E=wide?new R(17,100):new R(1,100),CYMAX=wide?new R(4,5):new R(3,5),cases=[];for(const sa of [1,-1])for(const sc of [1,-1])for(const order of sa===sc?['A_ge_C','A_le_C']:['independent'])for(const owner of ['A','C'])cases.push(record(sa,sc,order,owner,E,CYMAX));return {type:wide?'signed_axis_pair_dominance_constants_v2':'signed_axis_pair_dominance_constants_v1',angle_bound:E.str(),corner_y_upper:CYMAX.str(),cases}}
function verify(path){const d=JSON.parse(fs.readFileSync(path));assert(['signed_axis_pair_dominance_constants_v1','signed_axis_pair_dominance_constants_v2'].includes(d.type),'constant type');assert(JSON.stringify(d)===JSON.stringify(expected(d.type==='signed_axis_pair_dominance_constants_v2')),'independent signed constants');return {status:'PASS_EXACT_SIGNED_AXIS_PAIR_DOMINANCE_CONSTANTS',certificate_sha256:crypto.createHash('sha256').update(fs.readFileSync(path)).digest('hex'),cases:12,coefficients:d.cases.reduce((s,r)=>s+r.bernstein.length,0)}}
module.exports={verify};if(require.main===module){const path=process.argv[2],out=verify(path);fs.writeFileSync(path.replace(/\.json$/,'_js_verify.json'),JSON.stringify(out,null,2)+'\n');console.log(JSON.stringify(out));}
