// Unabhängig: direkte Aufzählung aller Eckfärbungen und vier Wandbelegungen.
const fs=require('fs'),path=require('path'),S=process.env.S;
const pilots=JSON.parse(fs.readFileSync(path.join(S,'data/remote_preflight_snapshot.json'))).pilots;
const expected=JSON.parse(fs.readFileSync(path.join(S,'data/wall_assignment_probe.json')));
function assert(c,m){if(!c)throw Error(m)}
function convolve(a,b){let r=Array(a.length+b.length-1).fill(0n);for(let i=0;i<a.length;i++)for(let j=0;j<b.length;j++)r[i+j]+=a[i]*b[j];return r}
function multiplicity(n){return Array.from({length:n+1},(_,h)=>BigInt((h+1)*(n-h+1)))}
function choose(n,k){let r=1n;for(let j=1;j<=k;j++)r=r*BigInt(n-j+1)/BigInt(j);return r}
const reports=[];
for(let index=0;index<pilots.length;index++){
 const p=pilots[index],e=expected[index];let C=[1n],D=[1n],imult=1n,c=0,s=0;
 for(const cl of p.classes){if(cl.name.startsWith('corner')){C=convolve(C,multiplicity(cl.n));c+=cl.n}else if(cl.name.startsWith('int'))imult*=choose(cl.n+3,3);else{D=convolve(D,multiplicity(cl.n));s+=cl.n}}
 const allowed=new Set();
 for(let mask=0;mask<81;mask++){
  let k=mask,col=[];for(let j=0;j<4;j++){col.push(k%3);k=Math.floor(k/3)}
  if(col.filter(x=>x>0).length!==c)continue;
  const hc=col.filter(x=>x===2).length;
  const opts=[];
  for(let wall=0;wall<4;wall++){
   const a=col[wall],b=col[(wall+3)%4],lo0=Number(a===1)+Number(b===1),hi0=Number(a===2)+Number(b===2),o=[];
   for(let lo=0;lo<=s;lo++)for(let hi=0;hi<=s-lo;hi++)if(lo+hi+lo0+hi0<=4&&500*(lo+lo0)+613*(hi+hi0)<=2337)o.push([lo,hi]);opts.push(o)
  }
  for(const a of opts[0])for(const b of opts[1])for(const d of opts[2])for(const f of opts[3]){
   const lo=a[0]+b[0]+d[0]+f[0],hi=a[1]+b[1]+d[1]+f[1];if(lo+hi===s)allowed.add(hc+','+hi)
  }
 }
 let bad=[],empty=0n,total=0n;
 for(let hc=0;hc<C.length;hc++)for(let hs=0;hs<D.length;hs++){
  const n=C[hc]*D[hs]*imult;total+=n;if(!allowed.has(hc+','+hs)){bad.push([hc,hs]);empty+=n}
 }
 assert(total===BigInt(e.V),'total');assert(empty===BigInt(e.geometrically_empty),'pruned');assert(JSON.stringify(bad)===JSON.stringify(e.bad_high_counts),'bad table');
 reports.push({index,node:p.node,V:total.toString(),geometrically_empty:empty.toString(),remaining:(total-empty).toString(),status:'PASS_DIRECT_WALL_ENUMERATION'})
}
fs.writeFileSync(path.join(S,'data/wall_assignment_verify_js.json'),JSON.stringify(reports,null,2));console.log(JSON.stringify(reports));
