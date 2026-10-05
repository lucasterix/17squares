// Unabhängige BigInt-Rekonstruktion der 24 Quadranten-Stützpolynome.
const fs=require('fs'),crypto=require('crypto'),{R,Z,add,scale,C,V,mul,terms,choose}=require('./poly_math.js');
function assert(b,s){if(!b)throw Error(s)}
const E=new R(17,100),Y=new R(4,5);
function polynomials(sa,sc,order,owner){
 const s=V(0),d=V(1),av=order==='independent'?s:order==='A_ge_C'?add(s,d):s,cv=order==='independent'?d:order==='A_ge_C'?s:add(s,d),a=scale(av,sa),c=scale(cv,sc),aa=mul(a,a),cc=mul(c,c),Da=add(C(1),aa),Dc=add(C(1),cc),Ca=add(C(1),scale(aa,-1)),Cc=add(C(1),scale(cc,-1)),Ha=add(Ca,scale(av,2)),Hc=add(Cc,scale(cv,2)),o=owner==='A'?a:c,os=owner==='A'?sa:sc,Do=owner==='A'?Da:Dc,ko=add(C(1),scale(mul(o,o),-1));
 const rel=add(mul(Ca,Cc),scale(mul(a,c),4),scale(mul(add(a,scale(c,-1)),add(C(1),mul(a,c))),2*(sa===sc?sa*(order==='A_ge_C'?1:-1):sa)));
 const N=add(mul(mul(Hc,Da),ko),os===1?scale(mul(mul(o,Hc),Da),2):scale(mul(mul(o,Da),Dc),Y.mul(4)),scale(mul(mul(o,Ha),Dc),-2),mul(add(mul(Da,Dc),rel),Do));
 const atY=base=>add(base,scale(mul(mul(o,Ha),Dc),2),scale(mul(mul(o,Da),Dc),Y.mul(-4)));
 const Nx=os===1?atY(N):N,east=add(Nx,mul(mul(Ha,Dc),ko),scale(mul(mul(Da,Dc),ko),-4));let face;
 if(sa===1){const useY=owner==='C'&&sc===1&&order==='A_le_C',Nf=useY?atY(N):N;
 face=add(mul(Ca,Nf),scale(mul(mul(mul(Ca,Da),Dc),ko),-4),scale(mul(mul(mul(a,Ha),Dc),ko),2),scale(mul(mul(mul(a,Da),Dc),ko),-4),mul(mul(mul(Da,Da),Dc),ko));
 if(useY)face=add(face,scale(mul(mul(mul(a,Ha),Dc),ko),-2),scale(mul(mul(mul(a,Da),Dc),ko),Y.mul(4)));
 }else face=add(scale(mul(a,N),-2),scale(mul(mul(mul(a,Da),Dc),ko),8),mul(mul(mul(Ca,Ha),Dc),ko),scale(mul(mul(mul(Ca,Da),Dc),ko),-2),mul(mul(mul(Da,Da),Dc),ko));
 return {east,positive_face:face};
}
function record(sa,sc,order,owner,kind,p,E=new R(17,100)){
 const power=Array.from(p,([k,v])=>{const m=new Map(terms(k));return [m.get(0)||0,m.get(1)||0,v.str()]}).sort((x,y)=>x[0]-y[0]||x[1]-y[1]),degrees=[0,1].map(i=>Math.max(0,...power.map(x=>x[i]))),bernstein=[];
 for(let i=0;i<=degrees[0];i++)for(let j=0;j<=degrees[1];j++){let b=Z;for(const [a,c,v]of power)if(a<=i&&c<=j)b=b.add(new R(v).mul(E.pow(a+c)).mul(new R(choose(i,a),choose(degrees[0],a))).mul(new R(choose(j,c),choose(degrees[1],c))));assert(b.cmp(Z)>=0,'negative coefficient');bernstein.push([i,j,b.str()])}
 return {sign_A:sa,sign_C:sc,order,owner,kind,degrees,power,bernstein};
}
function expected(large=false){const E=large?new R(2,5):new R(17,100);const cases=[];for(const sa of [1,-1])for(const sc of [1,-1])for(const order of sa===sc?['A_ge_C','A_le_C']:['independent'])for(const owner of ['A','C'])for(const [kind,p]of Object.entries(polynomials(sa,sc,order,owner)))cases.push(record(sa,sc,order,owner,kind,p,E));return {type:large?'axis_pair_quadrant_dominance_constants_v2':'axis_pair_quadrant_dominance_constants_v1',angle_bound:E.str(),both_y_upper:Y.str(),cases}}
function verify(path){const d=JSON.parse(fs.readFileSync(path));assert(['axis_pair_quadrant_dominance_constants_v1','axis_pair_quadrant_dominance_constants_v2'].includes(d.type)&&JSON.stringify(d)===JSON.stringify(expected(d.type==='axis_pair_quadrant_dominance_constants_v2')),'independent quadrant reconstruction');return {status:'PASS_EXACT_AXIS_PAIR_QUADRANT_DOMINANCE_CONSTANTS',certificate_sha256:crypto.createHash('sha256').update(fs.readFileSync(path)).digest('hex'),polynomials:24,coefficients:d.cases.reduce((s,r)=>s+r.bernstein.length,0)}}
module.exports={verify};if(require.main===module){const path=process.argv[2],out=verify(path);fs.writeFileSync(path.replace(/\.json$/,'_js_verify.json'),JSON.stringify(out,null,2)+'\n');console.log(JSON.stringify(out))}
