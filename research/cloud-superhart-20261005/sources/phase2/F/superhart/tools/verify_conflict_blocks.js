// Unabhängiger Replay der gespeicherten endlichen Graphblöcke. Keine Float-Geometrieprüfung.
const fs=require('fs'),zlib=require('zlib'),crypto=require('crypto');
function assert(x,m){if(!x)throw Error(m)}
function sha(p){return crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')}
function npz(path){
 const raw=fs.readFileSync(path);let end=-1;
 for(let i=raw.length-22;i>=Math.max(0,raw.length-65557);i--)if(raw.readUInt32LE(i)===0x06054b50){end=i;break}
 assert(end>=0,'ZIP end');let at=raw.readUInt32LE(end+16),n=raw.readUInt16LE(end+10),out={};
 for(let i=0;i<n;i++){
  assert(raw.readUInt32LE(at)===0x02014b50,'ZIP central directory');let mode=raw.readUInt16LE(at+10),size=raw.readUInt32LE(at+20),length=raw.readUInt16LE(at+28),extra=raw.readUInt16LE(at+30),comment=raw.readUInt16LE(at+32),local=raw.readUInt32LE(at+42),name=raw.subarray(at+46,at+46+length).toString();
  assert(raw.readUInt32LE(local)===0x04034b50,'ZIP local header');let begin=local+30+raw.readUInt16LE(local+26)+raw.readUInt16LE(local+28),packed=raw.subarray(begin,begin+size),data=mode===8?zlib.inflateRawSync(packed):packed;assert(mode===8||mode===0,'ZIP compression');
  assert(data.subarray(0,6).equals(Buffer.from([147,78,85,77,80,89])),'NPY magic');let v=data[6],hs=v===1?10:12,hlen=v===1?data.readUInt16LE(8):data.readUInt32LE(8),header=data.subarray(hs,hs+hlen).toString();assert(/'fortran_order': False/.test(header),'row-major');let dtype=header.match(/'descr': '([^']+)'/)[1],shape=header.match(/'shape': \(([^)]*)\)/)[1].split(',').filter(x=>x.trim()).map(Number),b=data.subarray(hs+hlen),array;
  if(dtype==='|u1')array=b;
  else if(dtype==='<i4'){assert(b.byteOffset%4===0,'int alignment');array=new Int32Array(b.buffer,b.byteOffset,b.length/4)}
  else throw Error('unsupported NPY dtype '+dtype);
  assert(shape.reduce((a,b)=>a*b,1)===array.length,'NPY extent');out[name.replace(/\.npy$/,'')]={array,shape};at+=46+length+extra+comment;
 }return out;
}
const started=process.cpuUsage(),path=process.argv[2],r=JSON.parse(fs.readFileSync(path));assert(r.type==='finite_pose_graph_hierarchical_blocks_v1'&&r.complete_edge_cover&&r.whole_test_node_closed===false,'report scope');assert(sha(r.blocks_file)===r.blocks_sha256&&sha(r.source_graph)===r.source_graph_sha256,'input binding');
let q=npz(r.blocks_file),g=npz(r.source_graph).graph,K=g.shape[0];assert(g.shape.length===2&&g.shape[1]===K,'graph shape');let G=g.array,t=q.tree.array,live=q.live_variables.array,b=q.block_pairs.array,N=live.length,M=t.length/4;assert(M===2*N-1&&new Set(live).size===N&&live.every(j=>j>=0&&j<K),'variables');
let seenNodes=new Set(),leaves=new Set();function walk(i,lo,hi){assert(i>=0&&i<M&&!seenNodes.has(i),'tree cycle');seenNodes.add(i);assert(t[4*i]===lo&&t[4*i+1]===hi&&lo<hi,'tree interval');let l=t[4*i+2],rr=t[4*i+3];if(l<0){assert(rr<0&&hi===lo+1,'leaf');leaves.add(lo)}else{assert(rr>=0&&l<M,'children');let mid=t[4*l+1];assert(lo<mid&&mid<hi,'split');walk(l,lo,mid);walk(rr,mid,hi)}}walk(0,0,N);assert(seenNodes.size===M&&leaves.size===N,'tree cover');
let visited=new Uint8Array(Math.ceil(N*N/8)),covered=0;
for(let k=0;k<b.length;k+=2){let i=b[k],j=b[k+1];assert(i>=0&&i<M&&j>=0&&j<M,'block indices');let lo=t[4*i],hi=t[4*i+1],jl=t[4*j],jh=t[4*j+1];assert(hi<=jl,'oriented disjoint sides');for(let u=lo;u<hi;u++)for(let v=jl;v<jh;v++){assert(G[live[u]*K+live[v]]===1,'nonedge in block');let p=u*N+v,byte=Math.floor(p/8),mask=1<<(p%8);assert(!(visited[byte]&mask),'duplicate edge');visited[byte]|=mask;covered++}}
let edges=0;for(let u=0;u<N;u++){assert(G[live[u]*K+live[u]]===0,'graph diagonal');for(let v=u+1;v<N;v++){let edge=G[live[u]*K+live[v]],reverse=G[live[v]*K+live[u]];assert((edge===0||edge===1)&&edge===reverse,'simple symmetric graph');let p=u*N+v;assert(Boolean(visited[Math.floor(p/8)]&(1<<(p%8)))===Boolean(edge),'complete edge replay');edges+=edge}}
assert(edges===covered&&edges===r.total_edges&&covered===r.covered_edges&&b.length/2===r.block_pairs,'counts');let cpu=process.cpuUsage(started);let out={status:'PASS_EXACT_FINITE_GRAPH_BLOCK_COVER',report_sha256:sha(path),blocks_sha256:r.blocks_sha256,source_graph_sha256:r.source_graph_sha256,active_variables:N,covered_edges:covered,blocks:b.length/2,graph_geometry_verified_exact:false,whole_test_node_closed:false,cpu_seconds:(cpu.user+cpu.system)/1e6};fs.writeFileSync(path.replace(/\.json$/,'_js_verify.json'),JSON.stringify(out,null,2));console.log(JSON.stringify(out));
