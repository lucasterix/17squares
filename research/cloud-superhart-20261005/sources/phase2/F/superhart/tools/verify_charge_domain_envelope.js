// Unabhängiger vollständiger BigInt-Replay der rationalen Niedrigladungskacheln.
// Aus der unabhängigen JS-Ladungsgeometrie abgeleitet; liest keine Python-Zellen.
const fs=require('fs'),crypto=require('crypto');const begin=Date.now();const file=process.argv[2],out=process.argv[3],from=Number(process.argv[4]||0),count=Number(process.argv[5]||1e9),audit=process.argv[6]==='audit',minimaOnly=process.argv.includes('--minima-only');const raw=fs.readFileSync(file,'utf8');const d=JSON.parse(raw.replace(/([:\[,]\s*)(-?\d+)(?=\s*[,}\]])/g,'$1"$2"'));
const coverRaw=fs.readFileSync(process.argv[3],'utf8'),cover=JSON.parse(coverRaw),coverOut=process.argv[4];
const N=cover.grid, INF=2**60,M=cover.fine_grid;
if(!Number.isInteger(M)||M%N!==0||M< N||M>1000000)throw Error('fine grid');
function allocHull(){const v=new Int32Array(N*N*4);for(let i=0;i<v.length;i+=4){v[i]=v[i+2]=M+1;v[i+1]=v[i+3]=-1;}return v;}
const hulls=cover.profile.map(()=>Array.from({length:18},allocHull));let activeHull=null;
if(cover.mass_run_mode!==undefined&&!['constant_integer_charge','bucketed_integer_charge'].includes(cover.mass_run_mode))throw Error('mass run mode');
const massBucket=cover.mass_run_mode==='bucketed_integer_charge'?BigInt(cover.mass_bucket_units):1n;if(massBucket<1n||massBucket>=2n**50n)throw Error('mass bucket');
const grids=cover.profile.map(()=>Array.from({length:18},()=>new Float64Array(N*N).fill(INF)));
let activeCanonical=null,runCount=0;
const need=(v,s)=>{if(!v)throw Error(s)};const abs=a=>a<0n?-a:a;function gcd(a,b){a=abs(a);b=abs(b);while(b)[a,b]=[b,a%b];return a}function lcm(a,b){return a/gcd(a,b)*b}function q(a,b=1n){a=BigInt(a);b=BigInt(b);need(b!==0n,'denominator');if(b<0n){a=-a;b=-b}const g=gcd(a,b);return[a/g,b/g]}function p(s){const a=String(s).split('/');return q(a[0],a[1]||1)}function add(a,b){return q(a[0]*b[1]+b[0]*a[1],a[1]*b[1])}function sub(a,b){return add(a,[-b[0],b[1]])}function mul(a,b){return q(a[0]*b[0],a[1]*b[1])}function div(a,b){return q(a[0]*b[1],a[1]*b[0])}const cmp=(a,b)=>a<b?-1:a>b?1:0;const le=(a,b)=>a[0]*b[1]<=b[0]*a[1];const eq=(a,b)=>a[0]*b[1]===b[0]*a[1];const positive=a=>a[0]>0n;const str=a=>a.join('/');function floor(a,b){const r=a/b;return a<0n&&a%b!==0n?r-1n:r}const ceil=(a,b)=>-floor(-a,b);function trig(t){return[q(t[1]*t[1]-t[0]*t[0],t[1]*t[1]+t[0]*t[0]),q(2n*t[0]*t[1],t[1]*t[1]+t[0]*t[0])]}
const A=p(d.A),L=p(d.L),D=BigInt(d.coordinate_denominator),LD=L[0]*D/L[1];need(positive(A)&&le(A,L)&&d.normalized_target&&eq(div(L,A),p(d.normalized_target))&&eq(L,q(4613,1000))&&D>0n&&L[0]*D%L[1]===0n,'container/scale');let pts=[],pw=[];
for(const rr of d.point_orbits){const[x,y,w]=rr.map(BigInt);need(x>=0n&&x<=LD&&y>=0n&&y<=LD&&w>=0n,'orbit');const m=new Map();for(const[u,v]of[[x,y],[y,x]])for(const a of[u,LD-u])for(const b of[v,LD-v])m.set(`${a},${b}`,[a,b]);const oo=[...m.values()].sort((a,b)=>cmp(a[0],b[0])||cmp(a[1],b[1]));pts.push(...oo);pw.push(...oo.map(()=>Number(w)));}
const lookup=new Map(pts.map((p,i)=>[p.join(','),i]));need(lookup.size===pts.length,'distinct physical sites');let atoms=[],budget=pw.reduce((a,b)=>a+BigInt(b),0n),absolute=pw.reduce((a,b)=>a+BigInt(b),0n);
for(let i=0;i<pw.length;i++)if(pw[i])atoms.push([[i],pw[i]]);
function comb(n,k){if(k<0||k>n)return 0;let z=1;for(let j=1;j<=k;j++)z=z*(n+1-j)/j;return z}function combinations(a,k,start=0,acc=[],out=[]){if(acc.length===k){out.push([...acc]);return out}for(let i=start;i<=a.length-(k-acc.length);i++){acc.push(a[i]);combinations(a,k,i+1,acc,out);acc.pop()}return out}
// Weighted threshold expansion by exact Boolean Mobius inversion.
function weightedExpansion(co,k,rules=[]){const n=co.length;need(n<=20,'bounded Boolean rule');const v=Array.from({length:2**n},(_,mask)=>Number(rules.length?rules.some(w=>(mask&w)===w):co.reduce((z,a,j)=>z+((mask>>j)&1)*a,0)>=k));for(let j=0;j<n;j++)for(let mask=0;mask<v.length;mask++)if((mask>>j)&1)v[mask]-=v[mask^(1<<j)];const out=[];for(let mask=1;mask<v.length;mask++)if(v[mask])out.push([Array.from({length:n},(_,j)=>j).filter(j=>(mask>>j)&1),v[mask]]);return out;}
for(const g of d.threshold_orbits){
 const w=BigInt(g.weight),k=Number(g.threshold),ss=g.sets.map(s=>s.map(Number)),n=ss[0].length,co=g.coefficients?g.coefficients.map(Number):Array(n).fill(1),total=co.reduce((z,a)=>z+a,0);
 need(w>=0n&&Number.isSafeInteger(k)&&k>=1&&k<=total&&co.length===n&&co.every((a,i)=>Number.isSafeInteger(a)&&a>0&&(i===0||co[i-1]>=a))&&Number.isSafeInteger(total),'weighted threshold');
 for(const ss0 of ss)need(ss0.length===n&&new Set(ss0).size===n&&ss0.every(i=>Number.isInteger(i)&&i>=0&&i<pts.length),'set');
 const rules=(g.winning_masks||[]).map(Number);need(!rules.length||(n<=12&&new Set(rules).size===rules.length&&rules.every(w=>Number.isInteger(w)&&w>0&&w<2**n)&&rules.every(a=>rules.every(b=>(a&b)!==0))),'valid intersecting rule');
 const canonical=ids=>rules.length?ids.join(','):ids.map((i,j)=>[co[j],i]).sort((a,b)=>b[0]-a[0]||a[1]-b[1]).map(z=>z[1]).join(',');
 const expected=new Set();
 for(const swap of[false,true])for(const sx of[false,true])for(const sy of[false,true]){
  const im=ss[0].map(i=>{let[x,y]=pts[i];if(swap)[x,y]=[y,x];if(sx)x=LD-x;if(sy)y=LD-y;const j=lookup.get(`${x},${y}`);need(j!==undefined,'D4 sites');return j});expected.add(canonical(im));
 }
 need(new Set(ss.map(canonical)).size===ss.length&&expected.size===ss.length&&ss.every(s=>expected.has(canonical(s))),'complete weighted D4 feature orbit');
 budget+=w*BigInt(ss.length*(rules.length?1:Math.floor(total/k)));const expansion=weightedExpansion(co,k,rules);
 for(const s of ss)for(const[pos,coefficient]of expansion){atoms.push([pos.map(j=>s[j]),Number(w)*coefficient]);absolute+=w*BigInt(Math.abs(coefficient));}
}
need(budget===BigInt(d.budget_units)&&absolute<2n**50n,'exact budget / safe integer bound');let jobs=[];const L2=q(4613,2000),T=p(d.target);need(eq(div(L,T),A),'A = L/T');
for(let ci=0;ci<d.classes.length;ci++){const cl=d.classes[ci];const bx=cl.box.map(p).map(v=>mul(v,A));let cursor=p(cl.chain_start);
 for(const row of cl.entries){const[a,b,t,B]=row.map(p);need(eq(a,cursor)&&le(q(0),a)&&!eq(a,b)&&le(a,b)&&positive(B)&&le(B,A)&&!eq(B,A),'interval chain');const[c,s]=trig(t);let f=[],support=[];for(const u of[a,b]){const[cu,su]=trig(u),dot=add(mul(c,cu),mul(s,su));let cross=sub(mul(c,su),mul(s,cu));cross=[abs(cross[0]),cross[1]];need(positive(dot)&&le(cross,dot),'angular span');f.push(add(cu,su));support.push(add(dot,cross));}const max=le(support[0],support[1])?support[1]:support[0],min=le(f[0],f[1])?f[0]:f[1];need(positive(sub(A,mul(B,max))),'strict core');const rrExact=mul(mul(A,min),q(1,2)),rden=BigInt(d.r_denominator),rr=q(floor(rrExact[0]*rden,rrExact[1]),rden);need(le(mul(mul(B,add(c,s)),q(1,2)),rr)&&le(rr,mul(L,q(1,2))),'parent envelope');const H=sub(mul(L,q(1,2)),rr);
  // centred box region intersected with the envelope [-H,H]^2
  const mx=(u,v)=>le(u,v)?v:u,mn=(u,v)=>le(u,v)?u:v;const lo=[-H[0],H[1]];const reg=[mx(lo,sub(bx[0],L2)),mn(H,sub(bx[1],L2)),mx(lo,sub(bx[2],L2)),mn(H,sub(bx[3],L2))];
  jobs.push([t,B,H,reg,ci,a,b]);cursor=b;}
 need(eq(cursor,p(cl.chain_end)),'chain end');}
function bisect(a,v,right){let lo=0,hi=a.length;while(lo<hi){const mid=(lo+hi)>>1;if(a[mid]<v||(right&&a[mid]===v))lo=mid+1;else hi=mid}return lo}
function sweep(job){const[t,B,H,reg,ci]=job;if(!(reg[0][0]*reg[1][1]<reg[1][0]*reg[0][1])||!(reg[2][0]*reg[3][1]<reg[3][0]*reg[2][1]))return {minimum_units:null,cells:0};const a=t[0],b=t[1],C=b*b-a*a,S=2n*a*b,T=b*b+a*a;let scale=lcm(lcm(lcm(2n*D,div(B,q(2))[1]),H[1]),lcm(lcm(reg[0][1],reg[1][1]),lcm(reg[2][1],reg[3][1])));const factor=scale/(2n*D),h=H[0]*(scale/H[1]),bh=div(B,q(2));const half=bh[0]*(scale/bh[1])*T;const uv=pts.map(([x,y])=>[(C*(2n*x-LD)+S*(2n*y-LD))*factor,(-S*(2n*x-LD)+C*(2n*y-LD))*factor]);const map=new Map();
 for(const[ids,w]of atoms){let u0=uv[ids[0]][0],u1=u0,v0=uv[ids[0]][1],v1=v0;for(const i of ids){const[u,v]=uv[i];if(u>u0)u0=u;if(u<u1)u1=u;if(v>v0)v0=v;if(v<v1)v1=v;}const r=[u0-half,u1+half,v0-half,v1+half];if(r[0]>=r[1]||r[2]>=r[3])continue;const key=r.join(',');let z=map.get(key);if(z)z[4]+=w;else map.set(key,[...r,w]);}
 let rect=[...map.values()].filter(r=>r[4]);const sc=v=>v[0]*(scale/v[1]);const X0=sc(reg[0]),X1=sc(reg[1]),Y0=sc(reg[2]),Y1=sc(reg[3]);const poly=[[X0,Y0],[X1,Y0],[X1,Y1],[X0,Y1]].map(([x,y])=>[C*x+S*y,-S*x+C*y]);const px0=poly.reduce((v,p)=>p[0]<v?p[0]:v,poly[0][0]),px1=poly.reduce((v,p)=>p[0]>v?p[0]:v,poly[0][0]),py0=poly.reduce((v,p)=>p[1]<v?p[1]:v,poly[0][1]),py1=poly.reduce((v,p)=>p[1]>v?p[1]:v,poly[0][1]);rect=rect.filter(r=>!(r[1]<px0||r[0]>px1||r[3]<py0||r[2]>py1));const xs=new Set(poly.map(p=>p[0])),ys=new Set(poly.map(p=>p[1]));for(const r of rect){xs.add(r[0]);xs.add(r[1]);ys.add(r[2]);ys.add(r[3]);}const xe=[...xs].sort(cmp),ye=[...ys].sort(cmp),xi=new Map(xe.map((v,i)=>[v,i])),yi=new Map(ye.map((v,i)=>[v,i]));let events=Array.from({length:xe.length},()=>[]);for(const r of rect){const lo=yi.get(r[2]),hi=yi.get(r[3]);events[xi.get(r[0])].push([lo,hi,r[4]]);events[xi.get(r[1])].push([lo,hi,-r[4]]);}const edges=[];for(let k=0;k<4;k++){let[u,v]=poly[k],[z,w]=poly[(k+1)%4];if(z===u)continue;if(z<u){[u,z]=[z,u];[v,w]=[w,v];}edges.push([u,z,w-v,v*(z-u)-u*(w-v),z-u]);}const left=poly.reduce((v,p)=>p[0]<v?p[0]:v,poly[0][0]),right=poly.reduce((v,p)=>p[0]>v?p[0]:v,poly[0][0]);let n=1;while(n<ye.length-1)n*=2;const mn=new Float64Array(2*n),lazy=new Float64Array(2*n);
 function update(k,a,b,lo,hi,w){if(hi<=a||b<=lo)return;if(lo<=a&&b<=hi){mn[k]+=w;lazy[k]+=w;return}const mid=(a+b)>>1;update(2*k,a,mid,lo,hi,w);update(2*k+1,mid,b,lo,hi,w);mn[k]=lazy[k]+Math.min(mn[2*k],mn[2*k+1]);}
 function query(k,a,b,lo,hi){if(hi<=a||b<=lo)return Infinity;if(lo<=a&&b<=hi)return mn[k];const mid=(a+b)>>1;return lazy[k]+Math.min(query(2*k,a,mid,lo,hi),query(2*k+1,mid,b,lo,hi));}
 const threshold=Number(BigInt(cover.gamma_units[ci])+BigInt(cover.gap_units));
 const original=d.classes[ci].box.map(p).map(v=>sub(mul(v,A),L2));
 const nativeBounds=original.map((v,i)=>{
  const num=v[0]*scale*T*T;
  return i%2===0?floor(num,v[1]):ceil(num,v[1]);
 });
 const r2=T*T,denom=9226n*r2*scale,offset=4613n*r2*scale;
 function emit(k,lo,hi,mass){
  runCount++;
  const u0=xe[k],u1=xe[k+1],v0=ye[lo],v1=ye[hi];
  let x0=C*u0-S*v1,x1=C*u1-S*v0,y0=S*u0+C*v0,y1=S*u1+C*v1;
  if(x0<nativeBounds[0])x0=nativeBounds[0];if(x1>nativeBounds[1])x1=nativeBounds[1];
  if(y0<nativeBounds[2])y0=nativeBounds[2];if(y1>nativeBounds[3])y1=nativeBounds[3];
  if(x0>x1||y0>y1)return;
  const ix0=Math.max(0,Number(ceil(BigInt(N)*(offset+2000n*x0),denom))-1);
  const ix1=Math.min(N-1,Number(floor(BigInt(N)*(offset+2000n*x1),denom)));
  const iy0=Math.max(0,Number(ceil(BigInt(N)*(offset+2000n*y0),denom))-1);
  const iy1=Math.min(N-1,Number(floor(BigInt(N)*(offset+2000n*y1),denom)));
  const xl=Math.max(0,Number(floor(BigInt(M)*(offset+2000n*x0),denom))),xh=Math.min(M,Number(ceil(BigInt(M)*(offset+2000n*x1),denom)));
  const yl=Math.max(0,Number(floor(BigInt(M)*(offset+2000n*y0),denom))),yh=Math.min(M,Number(ceil(BigInt(M)*(offset+2000n*y1),denom))),step=M/N;
  for(let x=ix0;x<=ix1;x++)for(let y=iy0;y<=iy1;y++){
   const a=Math.max(xl,x*step),b=Math.min(xh,(x+1)*step),c=Math.max(yl,y*step),e=Math.min(yh,(y+1)*step);
   if(a>b||c>e)continue;const z=(x*N+y)*4;
   activeHull[z]=Math.min(activeHull[z],a);activeHull[z+1]=Math.max(activeHull[z+1],b);
   activeHull[z+2]=Math.min(activeHull[z+2],c);activeHull[z+3]=Math.max(activeHull[z+3],e);
  }
 }
 function collect(k,lo,hi){
  let rf=-1,rl=-2,rm=Infinity;
  function visit(p,a,b,extra){
   if(a>=hi||b<=lo||mn[p]+extra>threshold)return;
   if(p>=n){
    const mass=mn[p]+extra;need(Number.isSafeInteger(mass),'exact low cell mass');
    if((a!==rl+1||(cover.mass_run_mode!==undefined&&rf>=0&&BigInt(mass)/massBucket!==BigInt(rm)/massBucket))&&rf>=0){emit(k,rf,rl+1,rm);rf=-1;}
    if(rf<0){rf=a;rm=mass;}rl=a;rm=Math.min(rm,mass);
   }else{const m=(a+b)>>1;const v=extra+lazy[p];visit(2*p,a,m,v);visit(2*p+1,m,b,v);}
  }
  visit(1,0,n,0);if(rf>=0)emit(k,rf,rl+1,rm);
 }
 let best=Infinity,cells=0;for(let i=0;i<xe.length-1;i++){for(const[l,h,w]of events[i])update(1,0,n,l,h,w);const a=xe[i],b=xe[i+1];if(a<left||b>right)continue;const crossing=[];for(const[u,z,m,j,dd]of edges)if(u<=a&&b<=z){crossing.push([m*a+j,dd],[m*b+j,dd]);}need(crossing.length===4,'polygon crossings');let[bn,bd]=crossing[0],[tn,td]=crossing[0];for(const[v,z]of crossing){if(v*bd<bn*z){bn=v;bd=z}if(v*td>tn*z){tn=v;td=z}}const lo=bisect(ye,floor(bn,bd),true)-1,hi=bisect(ye,ceil(tn,td),false);need(lo>=0&&lo<hi&&hi<=ye.length-1,'query limits');const v=query(1,0,n,lo,hi);need(Number.isSafeInteger(v),'integer sweep');if(v<best)best=v;cells+=hi-lo;if(v<=threshold)collect(i,lo,hi);}
 return {minimum_units:String(best),cells};
}

need(cover.type==='rational_low_charge_pose_envelope_pilot_v1'&&Number.isInteger(N)&&N>=2&&N<=1000&&cover.full_angle_chain&&JSON.stringify(cover.complete_angle_bands)===JSON.stringify(Array.from({length:18},(_,i)=>i)),'full envelope format');
need(cover.T===d.target&&cover.source_certificate_sha256===crypto.createHash('sha256').update(raw).digest('hex'),'bound certificate');
need(JSON.stringify(cover.classes)===JSON.stringify(JSON.parse(raw).classes),'bound classes');
need(cover.profile.length===d.profile.length&&cover.profile.every((v,i)=>v===Number(d.profile[i])),'profile');
need(cover.gamma_units.length===d.classes.length&&String(cover.budget_units)===String(d.budget_units),'budget/count');
let deficit=budget;for(let ci=0;ci<cover.profile.length;ci++)deficit-=BigInt(cover.profile[ci])*BigInt(cover.gamma_units[ci]);
need(deficit>=0n&&deficit===BigInt(cover.gap_units),'deficit');
const angles=cover.angle_bounds.map(a=>a.map(p));need(angles.length===18,'angle count');
for(let i=0;i<18;i++){need(le(angles[i][0],angles[i][1])&&!eq(angles[i][0],angles[i][1]),'angle interval');if(i)need(le(angles[i][0],angles[i-1][1]),'angle gap');}
for(const h of[q(-angles[0][0][0],angles[0][0][1]),angles[17][1]])need(positive(h)&&!le(add(mul(h,h),mul(q(2),h)),q(1))&&le(h,q(1)),'45 degree cover');
const mins=d.classes.map(()=>null);let classIndex=-1,interval=0;const stats=[];
for(let i=0;i<jobs.length;i++){
 const job=jobs[i],ci=job[4];if(ci!==classIndex){classIndex=ci;interval=0;stats.push({name:d.classes[ci].name,intervals:0,low_runs:0,minimum_units:null,physical_pose_tiles:0});}
 const k=interval++;if(!cover.full_angle_chain&&!cover.sampled_intervals.includes(k))continue;
 activeCanonical=new Float64Array(N*N).fill(INF);activeHull=allocHull();const oldRuns=runCount;const z=sweep(job);
 need(z.minimum_units!==null,'degenerate centre polygon unsupported');
 const mass=BigInt(z.minimum_units);if(mins[ci]===null||mass<mins[ci])mins[ci]=mass;
 stats[ci].intervals++;stats[ci].low_runs+=runCount-oldRuns;if(mass<=BigInt(cover.gamma_units[ci])+BigInt(cover.gap_units)){const v=Number(mass);stats[ci].minimum_units=stats[ci].minimum_units===null?v:Math.min(v,stats[ci].minimum_units);}
 for(const sign of[1,-1]){
  const a=sign===1?job[5]:q(-job[6][0],job[6][1]),b=sign===1?job[6]:q(-job[5][0],job[5][1]);
  for(let ab=0;ab<18;ab++)if(le(angles[ab][0],b)&&le(a,angles[ab][1])){
   const grid=hulls[ci][ab];
   for(let x=0;x<N;x++)for(let y=0;y<N;y++){
    const z=(x*N+y)*4;if(activeHull[z]>activeHull[z+1]||activeHull[z+2]>activeHull[z+3])continue;
    let xx=sign===1?x:N-1-x,yy=y;
    let xl=sign===1?activeHull[z]:M-activeHull[z+1],xh=sign===1?activeHull[z+1]:M-activeHull[z];
    let yl=activeHull[z+2],yh=activeHull[z+3];
    for(let rot=0;rot<4;rot++){
     const k=(xx*N+yy)*4;grid[k]=Math.min(grid[k],xl);grid[k+1]=Math.max(grid[k+1],xh);grid[k+2]=Math.min(grid[k+2],yl);grid[k+3]=Math.max(grid[k+3],yh);
     [xx,yy]=[N-1-yy,xx];[xl,xh,yl,yh]=[M-yh,M-yl,xl,xh];
    }
   }
  }
 }
 if(k%100===0)console.error(JSON.stringify({class_index:ci,interval:k,low_runs:runCount,seconds:(Date.now()-begin)/1000}));
}
const records=[];
for(let ci=0;ci<hulls.length;ci++){
 need(String(mins[ci])===String(cover.gamma_units[ci]),'recomputed full class minimum');
 need(stats[ci].intervals===cover.history[ci].processed_intervals.length&&stats[ci].low_runs===cover.history[ci].low_runs,'event run counts');
 for(let ab=0;ab<18;ab++)for(let x=0;x<N;x++)for(let y=0;y<N;y++){
  const z=(x*N+y)*4,g=hulls[ci][ab];if(g[z]<=g[z+1]&&g[z+2]<=g[z+3])records.push({pose:[ci,ab,x,y],fine_bounds:Array.from(g.slice(z,z+4))});
 }
}
if(JSON.stringify(records)!==JSON.stringify(cover.records))fs.writeFileSync(coverOut+'.mismatch.json',JSON.stringify({records}));
need(JSON.stringify(records)===JSON.stringify(cover.records),'independent exact hull reconstruction');
const result={status:'PASS_EXACT_FULL_LOW_CHARGE_ENVELOPE',sha256:crypto.createHash('sha256').update(coverRaw).digest('hex'),source_certificate_sha256:cover.source_certificate_sha256,complete_angle_bands:cover.complete_angle_bands,records:records.length,class_intervals:stats.map(s=>s.intervals),seconds:(Date.now()-begin)/1000,source_pose_domains_validity_replayed:false,whole_test_node_closed:false};
fs.writeFileSync(coverOut,JSON.stringify(result,null,2));console.log(JSON.stringify(result));
