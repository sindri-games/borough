#!/usr/bin/env node
// Bakes Borough's island into assets/scripts/island.decay.
//
//     node tools/island.mjs
//
// The grid is organic: a hexagon of triangles, randomly paired into quads,
// subdivided, then relaxed until every cell is nearly square. Working that out
// is far past a script's budget, so the game ships the answer. A save counts
// cells by number, so changing the seed or the size makes every saved town
// meaningless: give the save a new name if you do.
import fs from 'node:fs'

const SEED = 7

function rng(seed){let a=seed>>>0;return()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
function hash(a,b=0){let h=Math.imul(a+1,374761393)+Math.imul(b+7,668265263)|0;h=Math.imul(h^h>>>13,1274126177);h=Math.imul(h^h>>>16,1103515245);return((h^h>>>15)>>>0)/4294967296}

function makeGrid(seed,R=10,size=2.1){
  const rand=rng(seed),P=[],id=new Map(),key=(q,r)=>q+','+r
  for(let q=-R;q<=R;q++)for(let r=Math.max(-R,-q-R);r<=Math.min(R,-q+R);r++){id.set(key(q,r),P.length);P.push([size*(q+r/2),size*r*Math.sqrt(3)/2])}
  const tris=[]
  for(const k of id.keys()){const[q,r]=k.split(',').map(Number),a=id.get(k),b=id.get(key(q+1,r)),c=id.get(key(q,r+1)),d=id.get(key(q+1,r-1))
    if(b!=null&&c!=null)tris.push([a,b,c]);if(b!=null&&d!=null)tris.push([a,d,b])}
  const ek=(a,b)=>a<b?a+'_'+b:b+'_'+a,E=new Map()
  tris.forEach((t,i)=>{for(let k=0;k<3;k++){const e=ek(t[k],t[(k+1)%3]);E.set(e,[...(E.get(e)||[]),i])}})
  const edges=[...E].filter(e=>e[1].length==2);for(let i=edges.length-1;i>0;i--){const j=rand()*(i+1)|0;[edges[i],edges[j]]=[edges[j],edges[i]]}
  const used=new Set(),faces=[]
  for(const[,[i,j]]of edges){if(used.has(i)||used.has(j))continue;used.add(i);used.add(j)
    const A=tris[i],B=tris[j],o=A.findIndex(v=>!B.includes(v)),far=B.find(v=>!A.includes(v))
    faces.push([A[o],A[(o+1)%3],far,A[(o+2)%3]])}
  tris.forEach((t,i)=>used.has(i)||faces.push(t))
  const mid=new Map(),cells=[]
  const M=(a,b)=>{const k=ek(a,b);if(!mid.has(k)){mid.set(k,P.length);P.push([(P[a][0]+P[b][0])/2,(P[a][1]+P[b][1])/2])}return mid.get(k)}
  for(const f of faces){const n=f.length,c=P.length;P.push([f.reduce((s,v)=>s+P[v][0],0)/n,f.reduce((s,v)=>s+P[v][1],0)/n])
    for(let i=0;i<n;i++)cells.push({v:[f[i],M(f[i],f[(i+1)%n]),c,M(f[(i+n-1)%n],f[i])]})}
  for(let it=0;it<90;it++){const F=P.map(()=>[0,0,0])
    for(const{v}of cells){const cx=v.reduce((s,i)=>s+P[i][0],0)/4,cz=v.reduce((s,i)=>s+P[i][1],0)/4;let x=0,z=0
      const area=(P[v[2]][0]-P[v[0]][0])*(P[v[3]][1]-P[v[1]][1])-(P[v[3]][0]-P[v[1]][0])*(P[v[2]][1]-P[v[0]][1]),s=Math.sign(area)
      for(let i=0;i<4;i++){let dx=P[v[i]][0]-cx,dz=P[v[i]][1]-cz;for(let k=0;k<i;k++)[dx,dz]=[s*dz,-s*dx];x+=dx/4;z+=dz/4}
      const l=Math.hypot(x,z)||1,t=.72;x*=t/l;z*=t/l
      for(let i=0;i<4;i++){const f=F[v[i]];f[0]+=cx+x-P[v[i]][0];f[1]+=cz+z-P[v[i]][1];f[2]++;[x,z]=[-s*z,s*x]}}
    P.forEach((p,i)=>{const f=F[i];if(f[2]){p[0]+=f[0]/f[2]*.3;p[1]+=f[1]/f[2]*.3}})}
  const ec=new Map(),vc=P.map(()=>[])
  cells.forEach((c,i)=>{c.id=i;c.nb=[-1,-1,-1,-1];c.x=c.v.reduce((s,k)=>s+P[k][0],0)/4;c.z=c.v.reduce((s,k)=>s+P[k][1],0)/4
    c.v.forEach((v,k)=>{vc[v].push(i);const e=ek(v,c.v[(k+1)%4]),o=ec.get(e);if(o){c.nb[k]=o[0];cells[o[0]].nb[o[1]]=i}else ec.set(e,[i,k])})})
  for(const c of cells)c.ring=[...new Set(c.v.flatMap(v=>vc[v]))].filter(i=>i!=c.id)
  // Bucketed point lookup.
  const B=new Map();for(const c of cells){const k=Math.floor(c.x)+','+Math.floor(c.z);B.set(k,[...(B.get(k)||[]),c])}
  const inside=(c,x,z)=>{let s=0;for(let k=0;k<4;k++){const a=P[c.v[k]],b=P[c.v[(k+1)%4]],d=(b[0]-a[0])*(z-a[1])-(b[1]-a[1])*(x-a[0]);if(!s)s=Math.sign(d);else if(d&&Math.sign(d)!=s)return false}return true}
  const at=(x,z)=>{const i=Math.floor(x),j=Math.floor(z);for(let a=-1;a<2;a++)for(let b=-1;b<2;b++)for(const c of B.get((i+a)+','+(j+b))||[])if(inside(c,x,z))return c.id;return-1}
  return{P,cells,vc,at}
}
// Island outline: smooth value noise under a falloff, with a creek through it.
function makeLand(g,seed){
  const n=(x,z,s)=>{const i=Math.floor(x),j=Math.floor(z),f=x-i,h=z-j,u=f*f*(3-2*f),v=h*h*(3-2*h),q=(a,b)=>hash(a*57+s,b*131+s);return(q(i,j)*(1-u)+q(i+1,j)*u)*(1-v)+(q(i,j+1)*(1-u)+q(i+1,j+1)*u)*v}
  const a=hash(seed,3)*6.28
  for(const c of g.cells){const d=Math.hypot(c.x,c.z*1.1)/15.5,u=c.x*Math.cos(a)+c.z*Math.sin(a),w=-c.x*Math.sin(a)+c.z*Math.cos(a)
    const creek=Math.abs(w-3.2-2.2*Math.sin(u*.27+seed))
    c.land=1.02-d*d+(n(c.x*.17+50,c.z*.17+50,seed)-.5)*1.1>.28&&creek>1.25
    c.wild=n(c.x*.3+90,c.z*.3+90,seed+9)}
  for(let k=0;k<3;k++){const a=g.cells.map(c=>c.ring.filter(i=>g.cells[i].land).length/c.ring.length);g.cells.forEach((c,i)=>{if(a[i]>.56)c.land=true;else if(a[i]<.44)c.land=false})}
  for(const c of g.cells)if(c.land&&c.nb.filter(i=>i>=0&&g.cells[i].land).length<2)c.land=false
}

const g = makeGrid(SEED)
makeLand(g, SEED)
// Every cell's corners run the same way round, so a wall knows which way is out.
for (const c of g.cells) {
  let a = 0
  for (let k = 0; k < 4; k++) { const p = g.P[c.v[k]], q = g.P[c.v[(k + 1) % 4]]; a += p[0] * q[1] - q[0] * p[1] }
  if (a > 0) { const v = c.v, n = c.nb; c.v = [v[0], v[3], v[2], v[1]]; c.nb = [n[3], n[2], n[1], n[0]] }
}
const n = x => { const s = (+x.toFixed(4)).toString(); return s.includes('.') ? s : s + '.0' }
const list = (f, a) => { if (a.length > 10000) throw Error(f + ' is longer than a Decay list'); return `shared fn ${f}() -> List<number> { return [${a.map(n).join(',')}]; }\n` }
const starts = xs => { const s = [0]; for (const x of xs) s.push(s.at(-1) + x.length); return s }
const rings = g.cells.map(c => c.ring), half = rings.length >> 1
// Cells by 3.3-wide ward, 14 by 14, so finding one never walks the whole island.
const wards = Array.from({ length: 196 }, () => [])
const ward = x => Math.min(13, Math.max(0, Math.floor((x + 23.1) / 3.3)))
for (const c of g.cells) wards[ward(c.z) * 14 + ward(c.x)].push(c.id)
const out = [
  "// Baked by tools/island.mjs; do not edit. The island's cells, corners and neighbours.\n",
  // Where corners are, a cell's four corners, and the cell across each edge.
  list('grid_px', g.P.map(p => p[0])), list('grid_pz', g.P.map(p => p[1])),
  list('grid_corners', g.cells.flatMap(c => c.v)), list('grid_beside', g.cells.flatMap(c => c.nb)),
  // The cells touching each cell, corners included, in two halves.
  list('grid_ring_at', starts(rings)), list('grid_ring_a', rings.slice(0, half).flat()), list('grid_ring_b', rings.slice(half).flat()),
  // The cells round each corner.
  list('grid_round_at', starts(g.vc)), list('grid_round', g.vc.flat()),
  list('grid_land', g.cells.map(c => +c.land)), list('grid_wild', g.cells.map(c => c.wild)),
  list('grid_ward_at', starts(wards)), list('grid_ward', wards.flat()),
  list('grid_x', g.cells.map(c => c.x)), list('grid_z', g.cells.map(c => c.z)),
].join('')
fs.writeFileSync(new URL('../assets/scripts/island.decay', import.meta.url), out)
console.log(`${g.cells.length} cells, ${g.cells.filter(c => c.land).length} of them land`)
