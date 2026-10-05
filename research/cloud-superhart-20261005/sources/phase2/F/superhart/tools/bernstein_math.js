// Rationale Bernstein-Untergrenzen; unabhängige JS-Arithmetik.
const {R,Z,terms,choose}=require('./poly_math.js');
function assert(x,m){if(!x)throw Error(m)}
function lower(p,box){
 let degrees=[0,0];for(const k of p.keys())for(const [i,n]of terms(k)){assert(i<2,'coordinate');degrees[i]=Math.max(degrees[i],n)}
 let power=new Map(),[a,b]=box.map(x=>x[0]),[wa,wb]=box.map(x=>x[1].add(x[0].neg()));
 for(const [k,v]of p){let m=new Map(terms(k)),n=m.get(0)||0,l=m.get(1)||0;for(let i=0;i<=n;i++)for(let j=0;j<=l;j++){let key=`${i},${j}`,x=v.mul(choose(n,i)).mul(a.pow(n-i)).mul(wa.pow(i)).mul(choose(l,j)).mul(b.pow(l-j)).mul(wb.pow(j));power.set(key,(power.get(key)||Z).add(x))}}
 let low=null;for(let i=0;i<=degrees[0];i++)for(let j=0;j<=degrees[1];j++){let x=Z;for(const [k,v]of power){let [n,l]=k.split(',').map(Number);if(n<=i&&l<=j)x=x.add(v.mul(new R(choose(i,n),choose(degrees[0],n))).mul(new R(choose(j,l),choose(degrees[1],l))))}if(low===null||x.cmp(low)<0)low=x}return low;
}

module.exports={lower};
