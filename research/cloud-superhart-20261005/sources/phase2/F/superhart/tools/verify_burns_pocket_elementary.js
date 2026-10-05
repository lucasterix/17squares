// Unabhängige BigInt-Rekonstruktion der elementaren Taschenungleichung.
const fs=require('fs'),crypto=require('crypto');
const {R,Z,ONE,HALF,add,scale,C,V,mul,shift}=require('./poly_math.js');
function assert(v,m){if(!v)throw Error(m)}
function coeff(p,i){return p.get(i?`0:${i}`:'')||Z}
function verify(d){
 assert(d.type==='burns_pocket_elementary_positive_v1'&&d.conditional===true&&d.whole_root_closed===false,'scope');
 let T=new R('4675530093604551/1000000000000000'),B=T.add(new R(1,100000));assert(d.T===T.str()&&d.B===B.str(),'target');
 let t=V(0),tt=mul(t,t),cn=add(C(1),scale(tt,-1)),sn=scale(t,2),w=add(C(1),tt),k=add(mul(w,w),mul(cn,sn));
 let n=add(scale(k,ONE.add(B.neg())),mul(sn,cn),mul(sn,sn),scale(mul(sn,w),3),scale(mul(cn,cn),2),scale(mul(cn,w),2));
 assert(d.N.length===5&&d.K.length===5&&d.shift.length===5,'length');
 let p=shift(n,[HALF]);for(let i=0;i<5;i++)assert(coeff(n,i).str()===d.N[i]&&coeff(k,i).str()===d.K[i]&&coeff(p,i).str()===d.shift[i],'rebuilt coefficients');
 let A=B.add(ONE.neg());assert(A.cmp(Z)>0&&coeff(p,4).cmp(A.neg())===0&&coeff(p,3).cmp(4)===0,'concave quadratic');
 assert(coeff(p,0).cmp(new R(3,10000))>0&&coeff(p,1).abs().cmp(new R(27,1000))<0,'constant/linear bound');
 assert(coeff(p,2).add(new R(-2)).add(A.mul(new R(-1,4))).cmp(new R(6,5))>0,'endpoint curvature bound');
 let factor=mul(add(C(1),scale(t,-1)),add(mul(tt,t),scale(tt,-1),t,C(3)));
 assert(add(C(4),scale(k,-1),scale(factor,-1)).size===0,'denominator upper bound identity');
 let lower=new R(3,10000).add(new R(6,5).mul(new R(9,800).pow(2)).neg());assert(lower.str()===d.N_lower&&lower.cmp(Z)>0,'completed square');
 let h=lower.mul(new R(1,4));assert(h.str()===d.h_minus_B_lower,'h bound');
 let E=new R(7,200000);assert(d.E_max===E.str(),'weighted errors');let margin=new R(1,100000).add(h).add(E.neg());assert(margin.cmp(Z)>0&&margin.str()===d.L_minus_T_lower,'strict exclusion');
 return {status:'PASS_EXACT_ELEMENTARY_BURNS_POCKET',conditional:true,whole_root_closed:false,L_minus_T_lower:margin.str()};
}
let path=process.argv[2],d=JSON.parse(fs.readFileSync(path)),start=process.cpuUsage(),result=verify(d),controls=[];
for(let [name,mutate] of [['target',q=>q.B='4676000000000000/1000000000000000'],['polynomial',q=>q.N[0]='0'],['curvature',q=>q.shift[2]='0'],['margin',q=>q.L_minus_T_lower='1']]){
 let q=JSON.parse(JSON.stringify(d));mutate(q);let rejected=false;try{verify(q)}catch{rejected=true}assert(rejected,'negative control '+name);controls.push(name);
}
let cpu=process.cpuUsage(start);result={...result,certificate_sha256:crypto.createHash('sha256').update(fs.readFileSync(path)).digest('hex'),negative_controls:controls,cpu_seconds:(cpu.user+cpu.system)/1e6};fs.writeFileSync(path.replace(/\.json$/,'_js_verify.json'),JSON.stringify(result,null,2));console.log(JSON.stringify(result));
