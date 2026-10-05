// Unabhängige BigInt-Rekonstruktion der sechs gemischten Aufwärtsachsen.
const fs=require('fs'),crypto=require('crypto'),{R,Z,add,scale,mul,C,V,terms,choose}=require('./poly_math.js');
const DX=new R(4,29);function assert(b,s){if(!b)throw Error(s)}
function polynomial(owner,which){const s=V(0),v=V(1);let a,b,aa,bb,box,sign;
 if(which==='negative_other'){a=owner==='A'?s:scale(s,-1);b=owner==='A'?scale(v,-1):v;aa=s;bb=v;box=[new R(2,5),new R(1,2)];sign=owner==='A'?1:-1}
 else if(which==='A_ge_B'){a=add(s,mul(add(C(new R(2,5)),scale(s,-1)),v));b=s;aa=a;bb=b;box=[new R(2,5),new R(1)];sign=1}
 else{a=s;b=add(s,mul(add(C(new R(1,2)),scale(s,-1)),v));aa=a;bb=b;box=[new R(2,5),new R(1)];sign=-1}
 const Da=add(C(1),mul(a,a)),Db=add(C(1),mul(b,b)),Ca=add(C(1),scale(mul(a,a),-1)),Cb=add(C(1),scale(mul(b,b),-1)),Ha=add(Ca,scale(aa,2)),Hb=add(Cb,scale(bb,2)),rel=add(mul(Ca,Cb),scale(mul(a,b),4),scale(mul(add(a,scale(b,-1)),add(C(1),mul(a,b))),2*sign)),co=owner==='A'?Ca:Cb,Do=owner==='A'?Da:Db,o=owner==='A'?a:b;
 const p=add(mul(mul(Ha,Db),co),mul(mul(Da,Db),Do),mul(rel,Do),scale(mul(mul(Hb,Da),co),-1),scale(mul(mul(Da,Db),co),-2),scale(mul(mul(o,Da),Db),DX.mul(4)));return [p,box];
}
function record(owner,which){const [p,box]=polynomial(owner,which),power=Array.from(p,([k,v])=>{const m=new Map(terms(k));return [m.get(0)||0,m.get(1)||0,v.str()]}).sort((a,b)=>a[0]-b[0]||a[1]-b[1]),degree=[0,1].map(i=>Math.max(0,...power.map(r=>r[i]))),bernstein=[];
 for(let i=0;i<=degree[0];i++)for(let j=0;j<=degree[1];j++){let b=Z;for(const [a,c,v]of power)if(a<=i&&c<=j)b=b.add(new R(v).mul(box[0].pow(a)).mul(box[1].pow(c)).mul(new R(choose(i,a),choose(degree[0],a))).mul(new R(choose(j,c),choose(degree[1],c))));assert(b.cmp(Z)>=0,'negative Bernstein');bernstein.push([i,j,b.str()])}
 return {owner,case:which,parameter_upper:box.map(v=>v.str()),degree,power,bernstein};
}
function expected(){const cases=[];for(const o of ['A','B'])for(const c of ['negative_other','A_ge_B','A_le_B'])cases.push(record(o,c));return {type:'mixed_vertical_escape_constants_v1',angle_A_bound:'2/5',angle_B_bound:'1/2',dx_lower:DX.str(),cases}}
function verify(path){const d=JSON.parse(fs.readFileSync(path));assert(JSON.stringify(d)===JSON.stringify(expected()),'independent mixed axis reconstruction');return {status:'PASS_EXACT_MIXED_VERTICAL_ESCAPE_CONSTANTS',certificate_sha256:crypto.createHash('sha256').update(fs.readFileSync(path)).digest('hex'),cases:6,coefficients:d.cases.reduce((s,r)=>s+r.bernstein.length,0)}}
module.exports={verify};if(require.main===module){const p=process.argv[2],out=verify(p);fs.writeFileSync(p.replace(/\.json$/,'_js_verify.json'),JSON.stringify(out,null,2)+'\n');console.log(JSON.stringify(out))}
