// Eigenständige rationale Prüfung positiver Rahmen, keine 17er-Behauptung.
const fs=require('fs'),crypto=require('crypto');
function check(c,m){if(!c)throw Error(m)}
function gcd(a,b){a=a<0n?-a:a;while(b){[a,b]=[b,a%b]}return a}
function R(n,d=1n){n=BigInt(n);d=BigInt(d);check(d!==0n,'Nenner');if(d<0n){n=-n;d=-d}const g=gcd(n,d);return[n/g,d/g]}
function parse(x){const s=x.split('/');return R(s[0],s[1]||'1')}
function add(a,b){return R(a[0]*b[1]+b[0]*a[1],a[1]*b[1])}
function sub(a,b){return R(a[0]*b[1]-b[0]*a[1],a[1]*b[1])}
function cmp(a,b){const k=a[0]*b[1]-b[0]*a[1];return k<0n?-1:k>0n?1:0}
function abs(a){return R(a[0]<0n?-a[0]:a[0],a[1])}
function str(a){return a[1]===1n?String(a[0]):`${a[0]}/${a[1]}`}
function min(a,b){return cmp(a,b)<=0?a:b}
const path=process.argv[2],raw=fs.readFileSync(path),d=JSON.parse(raw),T=R(4675530093604551n,1000000000000000n);
const h=R(1,2),one=R(1),D=R(4,5),A=R(6,5);
check(d.type==='axis_frame_count_sharpness_examples_v1'&&d.whole_17_packing_claim===false&&d.T===str(T),'Semantik');
let expected=[];
for(const kind of ['corner4','corner3_hugR1'])for(const total of [5,6,7,8])
 for(let b=0;b<=2;b++)for(let r=0;r<=2;r++)for(let t=0;t<=2;t++)for(let l=0;l<=2;l++){
  const counts=[b,r,t,l];if(counts.reduce((a,b)=>a+b,0)!==total)continue;
  let centers=[[h,h],[sub(T,h),h],[sub(T,h),sub(T,h)],[h,sub(T,h)]];
  if(kind==='corner3_hugR1')centers[1]=[sub(T,one),h];
  let poses=centers.map(([x,y],i)=>({role:kind==='corner3_hugR1'&&i===1?'hugR':'corner',x:str(x),y:str(y),t:'0'}));
  for(let w=0;w<4;w++)for(let j=0;j<counts[w];j++){
   let a=R(3+2*j,2),[x,y]=[[a,h],[sub(T,h),a],[a,sub(T,h)],[h,a]][w];
   poses.push({role:'mid',wall:w,x:str(x),y:str(y),t:'0'});
  }
  expected.push({anchors:kind,counts,poses});
 }
check(expected.length===62&&JSON.stringify(expected)===JSON.stringify(d.examples),'Vollständige Beispielliste');
for(const e of d.examples){
 let seen=[0,0,0,0];
 for(const p of e.poses){
  const x=parse(p.x),y=parse(p.y);check(p.t==='0','Achsenlage');
  check(cmp(x,h)>=0&&cmp(x,sub(T,h))<=0&&cmp(y,h)>=0&&cmp(y,sub(T,h))<=0,'Behälter');
  if(p.role==='mid'){
   const w=p.wall;seen[w]++;const[a,n]=[[x,y],[y,sub(T,x)],[x,sub(T,y)],[y,x]][w];
   check(cmp(a,A)>=0&&cmp(a,sub(T,A))<=0&&cmp(n,D)<=0,'Mid');
  }else if(p.role==='hugR')check(cmp(x,sub(T,A))>=0&&cmp(x,sub(T,D))<=0&&cmp(y,R(0))>=0&&cmp(y,D)<=0,'HugR');
  else check(p.role==='corner'&&cmp(min(x,sub(T,x)),D)<=0&&cmp(min(y,sub(T,y)),D)<=0,'Ecke');
 }
 check(JSON.stringify(seen)===JSON.stringify(e.counts),'Wandzahlen');
 for(let i=0;i<e.poses.length;i++)for(let j=i+1;j<e.poses.length;j++){
  const p=e.poses[i],q=e.poses[j];
  check(cmp(abs(sub(parse(p.x),parse(q.x))),one)>=0||cmp(abs(sub(parse(p.y),parse(q.y))),one)>=0,'Paartrennung');
 }
}
const out={status:'PASS_EXACT_POSITIVE_FRAME_EXAMPLES',examples:expected.length,sha256:crypto.createHash('sha256').update(raw).digest('hex'),whole_17_packing_claim:false};
if(!process.argv.includes('--no-write'))fs.writeFileSync(path.replace('.json','_js_verify.json'),JSON.stringify(out,null,2)+'\n');console.log(JSON.stringify(out));
