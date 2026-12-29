/* ARTIFACTIUM MODELS v7: loads the CAD pieces, gives them real materials, and runs their mechanisms.
   Pieces are built by artifactium-cad/artifactium_cad_pieces.py. Units are millimeters, Y is up. */
import * as THREE from 'three';
const raw=(s,T)=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return new T(u.buffer)};
const cache={};
export async function loadPiece(id){
  if(cache[id])return cache[id];
  const r=await fetch('pieces/artifactium-piece-'+id.replace('art_','')+'-v7.json');if(!r.ok)throw new Error('piece '+id);
  return cache[id]=await r.json();
}
/* geometry for one part, centered on its own middle, multiplied by k */
export function partGeometry(p,k){
  const f=p.s/32767*k,sc=(s)=>{const a=raw(s,Int16Array),o=new Float32Array(a.length);for(let i=0;i<a.length;i++)o[i]=a[i]*f;return o};
  const g=new THREE.BufferGeometry();
  g.setAttribute('position',new THREE.BufferAttribute(sc(p.v),3));
  g.setAttribute('normal',new THREE.BufferAttribute(raw(p.n,Int8Array),3,true));
  g.setIndex(new THREE.BufferAttribute(p.nv>65535?raw(p.f,Uint32Array):raw(p.f,Uint16Array),1));
  const e=new THREE.BufferGeometry();e.setAttribute('position',new THREE.BufferAttribute(p.ne?sc(p.e):new Float32Array(6),3));
  g.userData.edges=e;return g;
}
/* color, metalness, roughness, surface pattern */
export const MATERIALS={
  nickel:[0xcfd3d8,1,.24],steel:[0xb9bfc6,1,.34],spring:[0x9aa1a9,1,.3],brass:[0xc49d60,1,.34],gold:[0xd9b468,1,.23],copper:[0xcf7d52,1,.3],
  alu:[0xd6d9dc,.9,.48],alublue:[0x3f7fd6,.75,.36],iron:[0x8d8a86,.85,.55],blued:[0x2f4c98,.95,.28],carbide:[0x8b9096,1,.18],
  wood:[0x9c6636,0,.62,'wood'],leather:[0x7c4527,0,.7,'leather'],denim:[0x4d6d9c,0,.95,'twill'],canvas:[0x3d5f92,0,.92,'weave'],tarp:[0x5f9bb0,0,.7,'weave'],cord:[0xe3d6ba,0,.9,'twist'],
  plastic:[0x4a5057,0,.45],plasticblue:[0x2f6fd0,0,.32],rubber:[0x3b4047,0,.85],clear:[0xe8f0f4,0,.12],ink:[0x1b3f9c,0,.3]
};
/* finishes a person can try on, and the ones a specimen can bring with it */
export const FINISHES=[['As made',null],['Nickel',[0xcfd3d8,1,.24]],['Brass',[0xb9935a,1,.33]],['Antique brass',[0x8f7443,1,.5]],['Gold',[0xcfa957,1,.2]],['Copper',[0xcf7d52,1,.3]],['Gunmetal',[0x5b616b,1,.32]],['Black oxide',[0x33363b,.8,.5]],['Red powder coat',[0xc23a33,0,.55]],['Blue powder coat',[0x1e6fd9,0,.5]],['White enamel',[0xf4f3ee,0,.25]],['Pink enamel',[0xe58aa9,0,.25]],['Part colors','parts']];
const PATTERN={
  wood:`float gr=sin(vP.y*5.+sin(vP.x*.35)*1.6+sin(vP.z*1.3)*.8)*.5+.5;float fi=fract(sin(dot(floor(vec2(vP.x*1.2,vP.y*14.+vP.z*14.)),vec2(12.98,78.23)))*43758.5);diffuseColor.rgb*=mix(.74,1.08,gr)*mix(.92,1.04,fi);`,
  twill:`float tw=smoothstep(.3,.55,abs(fract((vP.x+vP.z*1.9)*.9)-.5)*2.);diffuseColor.rgb*=mix(.76,1.08,tw);`,
  weave:`vec2 q=vP.xz*1.7;float ch=mod(floor(q.x)+floor(q.y),2.);vec2 fr2=abs(fract(q)-.5);diffuseColor.rgb*=mix(.84,1.08,ch)*(1.05-.35*max(fr2.x,fr2.y));`,
  leather:`vec3 lp=vP*2.2;float lm=9.;for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++){vec2 c=floor(lp.xz)+vec2(a,b);vec2 o=fract(sin(vec2(dot(c,vec2(127.1,311.7)),dot(c,vec2(269.5,183.3))))*43758.5);lm=min(lm,distance(lp.xz,c+o));}diffuseColor.rgb*=mix(.94,1.06,smoothstep(.1,.75,lm));`,
  twist:`float tt=sin((vP.x*1.0+vP.z*1.6+vP.y*1.3)*3.6);diffuseColor.rgb*=.93+.1*tt;`
};
export function material(def,k,planes){
  const [c,me,ro,pat]=def;const clear=def===MATERIALS.clear;
  const m=new THREE.MeshStandardMaterial({color:c,metalness:me,roughness:ro,transparent:true,opacity:1,envMapIntensity:me>.5?1:.42,clippingPlanes:planes,clipShadows:true,side:clear?THREE.DoubleSide:THREE.FrontSide});
  m.userData.base=clear?.38:1;
  if(pat){m.onBeforeCompile=s=>{
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vP;').replace('#include <begin_vertex>','#include <begin_vertex>\nvP=position*'+(1/k).toFixed(4)+';');
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vP;').replace('#include <color_fragment>','#include <color_fragment>\n'+PATTERN[pat]);
  };m.customProgramCacheKey=()=>pat+k}
  return m;
}
/* the inside of a sliced solid: flat color with drafting hatch */
export function sliceMaterial(color,planes){
  const m=new THREE.MeshBasicMaterial({color:new THREE.Color(color).lerp(new THREE.Color(0xffffff),.35),side:THREE.BackSide,clippingPlanes:planes});
  m.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\nfloat h=fract((gl_FragCoord.x+gl_FragCoord.y)/13.);diffuseColor.rgb*=h<.16?.62:1.;')};
  return m;
}
const ss=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)};
const bump=(u,r)=>u<=0||u>=1?0:u<r?ss(u/r):u>1-r?ss((1-u)/r):1;
const wOpen=u=>{const a=ss((u+1)/4.6)*2.35;return a+Math.max(0,u-2.6)*.2};
/* moves every part for cycle position t (0 to 1). parts: name -> {node,home,rec,geo}; home is where the part sits this frame before motion */
const q=new THREE.Quaternion(),ax=new THREE.Vector3(),pv=new THREE.Vector3(),tv=new THREE.Vector3();
export function runMotion(piece,parts,t,k){
  const st={};
  const get=n=>st[n]||(st[n]={d:new THREE.Vector3(),q:new THREE.Quaternion(),s:new THREE.Vector3(1,1,1)});
  const cen=n=>tv.fromArray(parts[n].rec.c);
  const turn=(n,axis,pivot,deg)=>{const o=get(n);q.setFromAxisAngle(ax.fromArray(axis).normalize(),deg*Math.PI/180);pv.fromArray(pivot);const c=cen(n).clone().add(o.d);const c2=c.clone().sub(pv).applyQuaternion(q).add(pv);o.d.add(c2.sub(c));o.q.premultiply(q)};
  const slide=(n,axis,d)=>get(n).d.addScaledVector(ax.fromArray(axis),d);
  (piece.motions||[]).forEach(m=>{
    const u=(t-m.win[0])/(m.win[1]-m.win[0]);let v=m.once?ss(u):bump(u,m.ramp);if(m.invert)v=1-v;
    m.parts.forEach(n=>{if(!parts[n])return;
      if(m.type==='slide')slide(n,m.axis,v*m.amt);
      else if(m.type==='rot')turn(n,m.axis,m.pivot,v*m.amt);
      else if(m.type==='spin')turn(n,m.axis,m.pivot,t*m.amt);
      else if(m.type==='screw'){turn(n,m.axis,m.pivot,v*m.amt/m.pitch*360);slide(n,m.axis,v*m.amt)}
      else if(m.type==='squash'){const o=get(n),i=m.axis.findIndex(x=>Math.abs(x)>.5),key='xyz'[i],s=1-v*m.amt;o.s[key]=s;o.d[key]+=(m.pivot[i]-parts[n].rec.c[i])*(1-s)}
    });
  });
  if(piece.lockMotion){
    const L=piece.lockMotion,ang=bump(t/.44,.35)*90,d=bump((t-.48)/.52,.42)*L.travel;
    const zAt=x=>{const p=L.prof;if(x>=24.5)return L.floor;if(x<=p[0][0])return p[0][1];for(let i=1;i<p.length;i++)if(p[i][0]>=x){const a=p[i-1],b=p[i];return a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]||1)}return L.floor};
    [1,2,3,4,5].forEach((n,i)=>{
      let z=L.floor;for(let j=-2;j<=2;j++)z=Math.max(z,zAt(L.xs[i]+d+j*.17));const dz=z-L.rest[i];
      slide('Key pin '+n,[0,1,0],dz);slide('Driver pin '+n,[0,1,0],dz);
      const o=get('Spring '+n),s=(L.spring-dz)/L.spring;o.s.y=s;o.d.y+=(16.2-parts['Spring '+n].rec.c[1])*(1-s);
      if(ang)turn('Key pin '+n,[1,0,0],[0,0,0],-ang);
    });
    slide('Key',[-1,0,0],d);if(ang){turn('Key',[1,0,0],[0,0,0],-ang);turn('Plug',[1,0,0],[0,0,0],-ang)}
  }
  if(piece.chainMotion){
    const C=piece.chainMotion,s=Math.sin(t*2*Math.PI)*C.travel;
    C.body.forEach(n=>slide(n,[1,0,0],s));
    turn(C.pull,[0,0,1],[C.pivot[0]+s,C.pivot[2]?C.pivot[2]:3.9,0],-Math.min(1,Math.abs(Math.sin(t*2*Math.PI))*3)*C.lift*(t>0?1:0));
    for(const n in parts){const p=parts[n];if(!p.rec.chain||!p.geo)continue;if(p.lastS===s)continue;p.lastS=s;
      [p.geo,p.geo.userData.edges].forEach(g=>{const a=g.attributes.position;if(!g.userData.base)g.userData.base=a.array.slice();const b=g.userData.base,o=a.array;
        for(let i=0;i<b.length;i+=3)o[i+2]=b[i+2]-p.rec.chain*wOpen(b[i]/k+p.rec.c[0]-s)*k;a.needsUpdate=true})}
  }
  for(const n in parts){const p=parts[n],o=st[n];if(!o){p.node.quaternion.identity();p.node.scale.set(1,1,1);continue}
    p.node.position.addScaledVector(o.d,k);p.node.quaternion.copy(o.q);p.node.scale.copy(o.s)}
}
/* the space a mechanism sweeps through, so the camera can keep all of it on screen */
export function sweep(piece){
  if(piece.swept)return piece.swept;const lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9],P={},v=new THREE.Vector3();
  piece.parts.forEach(r=>P[r.name]={rec:r,node:new THREE.Object3D()});
  for(let i=0;i<=24;i++){for(const n in P)P[n].node.position.fromArray(P[n].rec.c);runMotion(piece,P,i/24,1);
    for(const n in P){const {rec,node}=P[n];for(let c=0;c<8;c++){v.set((c&1?.5:-.5)*rec.size[0],(c&2?.5:-.5)*rec.size[1],(c&4?.5:-.5)*rec.size[2]).multiply(node.scale).applyQuaternion(node.quaternion).add(node.position);v.toArray().forEach((x,j)=>{lo[j]=Math.min(lo[j],x);hi[j]=Math.max(hi[j],x)})}}}
  return piece.swept={lo,hi};
}
export const canRun=p=>!!(p&&((p.motions&&p.motions.length)||p.lockMotion||p.chainMotion));
/* binary STL of a list of {geo,offset}, in millimeters, Z up for slicers */
export function toSTL(list,k){
  let n=0;list.forEach(o=>n+=o.geo.index.count/3);const buf=new ArrayBuffer(84+n*50),dv=new DataView(buf);dv.setUint32(80,n,true);let w=84;
  const a=new THREE.Vector3(),b=new THREE.Vector3(),c=new THREE.Vector3(),e=new THREE.Vector3(),f=new THREE.Vector3();
  list.forEach(o=>{const p=o.geo.attributes.position,ix=o.geo.index.array;
    const get=(i,v)=>v.set(p.getX(i)/k+o.offset[0],-(p.getZ(i)/k+o.offset[2]),p.getY(i)/k+o.offset[1]);
    for(let i=0;i<ix.length;i+=3){get(ix[i],a);get(ix[i+1],b);get(ix[i+2],c);e.subVectors(b,a);f.subVectors(c,a);e.cross(f).normalize();
      [e,a,b,c].forEach(v=>{dv.setFloat32(w,v.x,true);dv.setFloat32(w+4,v.y,true);dv.setFloat32(w+8,v.z,true);w+=12});w+=2}});
  return new Blob([buf],{type:'model/stl'});
}
