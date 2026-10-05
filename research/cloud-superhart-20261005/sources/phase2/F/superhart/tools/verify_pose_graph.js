// Unabhängiger BigInt-Replay: Geometrie aller Selbst-/Kantenpaare und kein unabhängiges Tripel.
const fs=require('fs'),crypto=require('crypto'),{R}=require('./poly_math.js'),{witness,max}=require('./pose_math.js');
function assert(x,m){if(!x)throw Error(m)}
const path=process.argv[2],raw=fs.readFileSync(path),d=JSON.parse(raw),M=d.center_matrix;
assert(d.type==='pose_graph_union_capacity_v1'&&d.capacity===2&&d.whole_test_node_closed===false,'semantics');
assert(['[[1,0],[0,1]]','[[1,-1],[1,1]]'].includes(JSON.stringify(M)),'matrix');
const cells=d.cells.map(c=>c.map(a=>a.map(x=>new R(x)))),n=cells.length;
assert(n>0&&cells.every(c=>c.length===3&&c.every(a=>a.length===2&&a[0].cmp(a[1])<=0)),'cells');
let seen=new Set(),edges=0,worst=null,all=(1n<<BigInt(n))-1n,comp=Array.from({length:n},(_,i)=>all^(1n<<BigInt(i)));
for(const r of d.pairs){
 let [i,j]=r.pair,id=`${i},${j}`;
 assert(Number.isInteger(i)&&Number.isInteger(j)&&0<=i&&i<=j&&j<n&&!seen.has(id),'pair');seen.add(id);
 let [H,U]=witness(cells[i],cells[j],M);
 assert(H.str()===r.support_lower&&JSON.stringify(U.map(v=>v.str()))===JSON.stringify(r.projection_upper),'bounds');
 let gap=U.reduce(max).add(H.neg());assert(gap.cmp(0)<0,'not universally overlapping');worst=worst===null?gap:max(worst,gap);
 if(i!==j){comp[i]&=~(1n<<BigInt(j));comp[j]&=~(1n<<BigInt(i));edges++}
}
for(let i=0;i<n;i++)assert(seen.has(`${i},${i}`),'missing self pair');
for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)if(comp[i]&(1n<<BigInt(j)))assert((comp[i]&comp[j])===0n,'independent triple');
const out={status:'PASS_EXACT_POSE_GRAPH_UNION_CAPACITY2',sha256:crypto.createHash('sha256').update(raw).digest('hex'),cells:n,edges,self_pairs:n,largest_projection_minus_support:worst.str(),whole_test_node_closed:false};
fs.writeFileSync(path.replace('.json','_js_verify.json'),JSON.stringify(out,null,2));console.log(JSON.stringify(out));
