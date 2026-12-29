/* ARTIFACTIUM PIECES v7: CAD modeled reference pieces. Each one explodes along its real assembly line,
   slices open, and runs if it has a mechanism. Origin fields nobody has filled in show as open questions. */
let wasCut=false,loadSeq=0,running=false,runT=0,cutAmt=0,finish=null,userFinish=null,fit=null,lift=0,coin=null,ghostT=0;
const UNIT=2.6; /* world size of the longest side of a piece */
const PIECES=[
 ['Closures',[['art_zipper','Zipper','zipper-slider'],['art_snap','Snap fastener','snap'],['art_turnlock','Turn lock clasp','turnlock'],['art_buckle','Roller buckle','buckle'],['art_sidebuckle','Side release buckle','buckle'],['art_swivel','Swivel snap hook','swivel-hook'],['art_toggle','Coat toggle','toggle']]],
 ['Fasteners',[['art_screwset','Machine screw','machine-screw'],['art_rivet','Jeans rivet','rivet'],['art_grommet','Grommet','grommet'],['art_cotter','Cotter pin','cotter']]],
 ['Mechanisms',[['art_pen','Click pen','pen-tip'],['art_key','Key and lock','key-blank'],['art_gear','Clock gears','gear'],['art_hinge','Butt hinge','hinge'],['art_spring','Compression spring','compression']]],
 ['Trinkets and mysteries',[['art_charm','Star charm','charm'],['art_flatbar','Mystery bar','flat-two-hole']]]
];
const ART_KIND={'zipper-pull':'art_zipper','hex-nut':'art_screwset'};
PIECES.forEach(([cat,l])=>l.forEach(([id,label,kind])=>{CARS[id]=modelCar(id,label,kind);if(!ART_KIND[kind])ART_KIND[kind]=id}));
LINEUP.length=0;PIECES.forEach(([cat,l])=>LINEUP.push([cat,l.map(x=>[x[0],x[1]])]));
const ORDER=PIECES.flatMap(x=>x[1].map(y=>y[0]));
function modelCar(model,label,kind){
  const car={id:model,model,label,kind,make:'Artifactium',search:label,name:label.toUpperCase(),hardware:true,front:0,pn:{},piece:null,urls:[]};
  car.build=()=>{
    finish=userFinish;const pc=car.piece,k=UNIT/Math.max(...pc.size);car.k=k*1000;const groups=[...new Set(pc.parts.map(p=>p.group))];car.pn={};
    groups.forEach(g=>{const L=pc.parts.filter(p=>p.group===g);
      asm(g,L.map(p=>p.name).join(', ')+'.',[0,0,0],P=>L.forEach(r=>{P(r.name,'',partGeometry(r,k),r.c.map(v=>v*k),r.ex.map(v=>v*k))}));
      const a=ASM[ASM.length-1];a.parts.forEach((p,i)=>{p.rec=L[i]})});
  };
  return car;
}
/* turns the plain part from the builder into a real surface with CAD edges, a shadow and a sliced inside */
function dressPart(p){
  const k=CAR.k/1000;p.partCol=p.mat.color.getHex();p.def=MATERIALS[p.rec.mat]||MATERIALS.steel;
  p.mat.dispose();p.mat=material(p.def,k,[CUT]);p.mesh.material=p.mat;p.mesh.castShadow=p.mesh.receiveShadow=true;
  p.back=new THREE.Mesh(p.geo,sliceMaterial(p.def[0],[CUT]));p.back.visible=false;p.node.add(p.back);
  p.edges.material.dispose();p.edges.material=new THREE.LineBasicMaterial({color:0x3d3d3d,transparent:true,opacity:.5,clippingPlanes:[CUT]});
}
/* studio on for pieces and scans, garage look for cars */
function stage(on){
  ROOT.scale.z=on&&CAR.model?1:-1;ROOT.position.set(0,0,0);lift=0;
  scene.environment=on?ROOM:null;key.visible=floor.visible=on;sun.visible=!on;hemi.intensity=on?.55:1.7;grid.visible=!on;
  $('bBP').style.display=$('bPaint').style.display=on?'none':'';$('bFin').style.display=$('bCoin').style.display=$('mSTL').style.display=$('mSTLNote').style.display=on&&CAR.model?'':'none';
  $('bRun').disabled=!(CAR.model&&canRun(CAR.piece));$('cut').disabled=!CAR.model;$('bRun').classList.remove('on');$('bRun').textContent='Run';
  cutAmt=0;wasCut=false;$('cut').value=0;setCut();$('call').innerHTML='';callPool.length=0;
  if(cmGrid){scene.remove(cmGrid);cmGrid.geometry.dispose();cmGrid=null}
  if(on&&CAR.model){const k=UNIT/Math.max(...CAR.piece.size),cell=10*k,n=2*Math.ceil(9/cell);cmGrid=new THREE.GridHelper(n*cell,n,0xcfc8b8,0xe0dbd0);cmGrid.position.y=-.006;scene.add(cmGrid)}
  setCoin(false);
}
/* a blank disc the size of a quarter: 24.26 mm across, 1.75 mm thick, reeded edge */
function setCoin(on){
  if(coin){scene.remove(coin);coin=null}$('bCoin').classList.toggle('on',on);if(!on)return;
  const k=CAR.k/1000,R=12.13*k,H=1.75*k,sh=new THREE.Shape(),n=119;for(let i=0;i<n*2;i++){const a=i/(n*2)*2*PI,r=i%2?R:R*.984;i?sh.lineTo(Math.cos(a)*r,Math.sin(a)*r):sh.moveTo(r,0)}
  coin=new THREE.Group();const mat=new THREE.MeshStandardMaterial({color:0xc9cdd1,metalness:1,roughness:.33});
  const b=new THREE.Mesh(new THREE.ExtrudeGeometry(sh,{depth:H*.86,bevelEnabled:false}),mat);b.rotation.x=-PI/2;b.castShadow=b.receiveShadow=true;coin.add(b);
  const rim=new THREE.Mesh(new THREE.LatheGeometry([[R*.88,H*.86],[R*.91,H],[R*.965,H],[R*.985,H*.86]].map(p=>new THREE.Vector2(...p)),96),mat);coin.add(rim);
  const pc=CAR.piece;coin.position.set((pc.hi[0]+15)*k+0,0,(pc.hi[2]-6)*k);scene.add(coin);
}
$('bCoin').onclick=()=>{setCoin(!coin);closeMenu();fitView()};
function setCut(){const pc=CAR&&CAR.piece;if(!pc||cutAmt<=0){CUT.constant=99;return}
  const k=CAR.k/1000,zs=pc.parts.map(p=>[p.c[2]-p.size[2]/2+p.ex[2]*0,p.c[2]+p.size[2]/2]);const hi=Math.max(...zs.map(z=>z[1])),lo=Math.min(...zs.map(z=>z[0]));
  CUT.constant=(hi-(hi-lo)*cutAmt)*k}
$('cut').oninput=()=>{cutAmt=$('cut').value/100;const half=Math.abs(cutAmt-.5)<.035;if(half)cutAmt=.5;const flip=(cutAmt>0)!==wasCut;wasCut=cutAmt>0;setCut();refresh();if(flip)fitView()};
$('bRun').onclick=()=>{if($('bRun').disabled)return;running=!running;if(running&&carTarget>.05){carTarget=0;explodeLabel()}fitView();$('bRun').classList.toggle('on',running);$('bRun').textContent=running?'Stop':'Run'};
const closeMenu=()=>{menu.classList.remove('open');hb.classList.remove('on')};
function closePops(){$('cars').classList.remove('open');$('bCar').classList.remove('on');$('fin').classList.remove('open');$('bFin').classList.remove('on')}
let toastT=0;function toast(m,ms){const e=$('toast');clearTimeout(toastT);e.textContent=m;e.style.display=m?'block':'none';if(ms)toastT=setTimeout(()=>e.style.display='none',ms)}
function pick(p){selected=p||null;focus=p?p.asm:null;refresh()}
function step(d){let i=ORDER.indexOf(CAR.id);if(i<0)i=d>0?-1:0;closePops();loadCar(ORDER[(i+d+ORDER.length)%ORDER.length])}
$('bPrev').onclick=()=>step(-1);$('bNext').onclick=()=>step(1);
/* finishes */
function applyFinish(){
  ASM.forEach(a=>a.parts.forEach(p=>{if(!p.rec)return;let d=p.def;
    if(finish==='parts')d=[p.partCol,0,.7];else if(finish&&p.rec.finish)d=finish;
    p.mat.color.setHex(d[0]);p.mat.metalness=d[1];p.mat.roughness=d[2];p.back.material.color.set(d[0]).lerp(new THREE.Color(0xffffff),.35)}));
  document.querySelectorAll('#fin button').forEach((b,i)=>b.classList.toggle('on',FINISHES[i][1]===finish));
}
$('fin').innerHTML=FINISHES.map(([n,d])=>'<button><i style="background:'+(d==='parts'?'conic-gradient(#8db3d6,#e9a074,#9cc7a4,#f0cd6e,#8db3d6)':d?(h=>d[1]>.5?'radial-gradient(circle at 34% 28%,#fff,'+h+' 46%,#0003 130%),'+h:h)('#'+d[0].toString(16).padStart(6,'0')):'linear-gradient(135deg,#e6bf66 50%,#cfd3d8 50%)')+'"></i>'+n+'</button>').join('');
[...$('fin').children].forEach((b,i)=>b.onclick=()=>{finish=userFinish=FINISHES[i][1];applyFinish()});
$('bFin').onclick=()=>{closeMenu();$('cars').classList.remove('open');$('fin').style.bottom=$('bar').offsetHeight+'px';$('fin').classList.add('open');$('bFin').classList.add('on')};
/* gallery picker */
function drawGallery(box){
  PIECES.forEach(([cat,l])=>{const h=document.createElement('div');h.className='mk';h.textContent=cat;box.appendChild(h);
    const g=document.createElement('div');g.className='g';l.forEach(([id,label])=>{const b=document.createElement('button');b.className=CAR&&CAR.id===id?'sel':'';
      b.innerHTML='<img loading="lazy" alt="" src="pieces/artifactium-thumb-'+id.replace('art_','')+'-v7.webp">'+esc(label);b.onclick=e=>{e.stopPropagation();closePops();if(CAR.id!==id)loadCar(id)};g.appendChild(b)});box.appendChild(g)});
}
/* info panel */
const fmtMM=v=>v.map(x=>(+x).toFixed(1).replace(/\.0$/,'')).join(' x ')+' mm',fmtIN=v=>v.map(x=>(x/25.4).toFixed(2)).join(' x ')+' in';
const LAY=()=>({bar:$('bar').offsetHeight,panel:infoOn&&hw()?158:0});
function drawPanel(){
  const on=infoOn&&hw(),P=$('panel');P.classList.toggle('open',on);P.style.bottom=$('bar').offsetHeight+'px';if(!hw())return;
  const pc=CAR.piece,q='<span class="q">Open question</span>',rows=[];let title=CAR.label||CAR.name,sub='',body='';
  const add=(k,v)=>{if(v)rows.push([k,esc(v)])};
  if(selected){const r=selected.rec;title=selected.name;sub=focus.name+' of '+(CAR.label||CAR.name);
    if(r){add('Size',fmtMM(r.size)+', '+fmtIN(r.size));if(r.qty>1)add('Quantity',String(r.qty));add('Purpose',r.purpose);add('Material',r.material);add('Spec',r.spec);add('Thread',r.thread);rows.push(['Made how',r.process?esc(r.process):q],['Made in',q],['Traveled',q])}
    else{const b=homeBox(selected),d=new THREE.Vector3();b.getSize(d);add('Size',fmtMM([mm(d.x),mm(d.y),mm(d.z)]));body='<p>'+esc(selected.desc)+'</p>'}
  }else if(focus){title=focus.name;sub=focus.parts.length+' parts';body='<p>'+esc(focus.desc)+'</p>'}
  else if(pc){sub=pc.parts.length+' different parts. Tap one.';body='<p>'+esc(pc.about)+'</p>';add('Size',fmtMM(pc.size));if(CAR.spec){const s=CAR.spec;sub='Archive piece '+s.code;add('Measured',fmtMM(s.dims));add('Material',s.materialLabel);add('Hunch',s.hunch);body='<p>Shown with the reference model for this kind, in this piece\'s own finish.</p>'+body}add('Floor grid','One square is ten millimeters')}
  else body='<p>'+esc(CAR.scan?CAR.scan.data.description||'':'')+'</p><p>'+ASM.length+' groups. Tap Explode, then tap a part.</p>';
  $('pnName').innerHTML=esc(title)+'<small>'+esc(sub)+'</small>';
  $('pnBody').innerHTML=body+'<dl>'+rows.map(r=>'<dt>'+r[0]+'</dt><dd>'+r[1]+'</dd>').join('')+'</dl>';$('pnBody').scrollTop=0;
  $('pnBuy').disabled=!selected&&!focus;
}
$('pnLog').onclick=()=>$('mLog').click();$('pnBuy').onclick=()=>{if(selected||focus)buySheet()};
$('pnMore').onclick=()=>{head=[CAR.label||CAR.name,$('pnName').firstChild.textContent];cardImg=null;const L=[];$('pnBody').querySelectorAll('p').forEach(p=>L.push(p.textContent));$('pnBody').querySelectorAll('dt').forEach(d=>L.push(row(d.textContent.toUpperCase(),d.nextElementSibling.textContent)));typeText=L.join('\n');printCard()};
/* camera: frames whatever is on screen inside the space the controls leave free */
const HOMEDIR={};
function bounds(amt){
  const b=new THREE.Box3(),k=CAR.k/1000;
  if(CAR.model){let low=1e9;CAR.piece.parts.forEach(p=>{low=Math.min(low,(p.c[1]-p.size[1]/2+p.ex[1]*amt)*k)});
    CAR.piece.parts.forEach(p=>{for(const s of [-1,1])b.expandByPoint(V((p.c[0]+s*p.size[0]/2+p.ex[0]*amt)*k,(p.c[1]+s*p.size[1]/2+p.ex[1]*amt)*k-low,(p.c[2]+s*p.size[2]/2+p.ex[2]*amt)*k))});
    if(running&&canRun(CAR.piece)){const s=sweep(CAR.piece),g=-low;b.expandByPoint(V(s.lo[0]*k,Math.max(0,s.lo[1]*k+g),s.lo[2]*k));b.expandByPoint(V(s.hi[0]*k,s.hi[1]*k+g,s.hi[2]*k))}
    /* zipper tape fans open past its flat size, so measure the real thing */
    ROOT.updateMatrixWorld(true);
    ASM.forEach(a=>a.parts.forEach(p=>{if(p.rec&&p.rec.chain){p.geo.computeBoundingBox();const g=new THREE.Box3().setFromObject(p.mesh,true),dx=p.rec.ex[0]*(amt-carAmt)*k,dz=p.rec.ex[2]*(amt-carAmt)*k,y=b.min.y;b.expandByPoint(V(g.min.x+dx,y,g.min.z+dz));b.expandByPoint(V(g.max.x+dx,y,g.max.z+dz))}}));
    if(coin)b.union(new THREE.Box3().setFromObject(coin));return b}
  ASM.forEach(a=>a.parts.forEach(p=>{const h=homeBox(p);h.translate(V(a.dir.x,a.dir.y,a.dir.z).multiplyScalar(amt));b.union(h)}));
  const z=[b.min.z,b.max.z];b.min.z=-z[1];b.max.z=-z[0];return b;
}
function fitView(home,keep){
  if(!hw())return;const b=bounds(carTarget),c=b.getCenter(new THREE.Vector3());
  const L=LAY(),free=Math.max(160,innerHeight-L.bar-L.panel-64),side=labelsOn&&carTarget>.3?.72:.92;
  const tv=Math.tan(camera.fov*PI/360),ty=tv*free/innerHeight*.9,tx=tv*camera.aspect*side,r=new THREE.Vector3(),u=new THREE.Vector3();
  const need=dir=>{let d=.5;r.crossVectors(V(0,1,0),dir).normalize();u.crossVectors(dir,r);for(let i=0;i<8;i++){const p=V(i&1?b.max.x:b.min.x,i&2?b.max.y:b.min.y,i&4?b.max.z:b.min.z).sub(c);const z=p.dot(dir);d=Math.max(d,z+Math.abs(p.dot(r))/tx,z+Math.abs(p.dot(u))/ty)}return d};
  /* the angle that fills the screen best, staying near the piece's own good side; a sliced piece is seen face on */
  const h=V(...((CAR.piece&&CAR.piece.camera)||[.7,.75,1])),az0=Math.atan2(h.x,h.z),el0=Math.atan2(h.y,Math.hypot(h.x,h.z));let dir=null,best=1e9;
  if(keep)dir=camera.position.clone().sub(controls.target).normalize();
  else for(let a=0;a<=11;a++)for(const e of [0,.12,.24]){const az=(cutAmt>0?.12:.3)+a*.09,el=(cutAmt>0?.3:el0)+e;const v=V(Math.sin(az)*Math.cos(el),Math.sin(el),Math.cos(az)*Math.cos(el));const s=need(v)*(1+Math.abs(az-az0)*.09+e*.25);if(s<best){best=s;dir=v}}
  fit={tgt:c,pos:c.clone().addScaledVector(dir,need(dir))};
  if(!drawn){camera.position.copy(fit.pos);controls.target.copy(c);drawn=true}
}
let drawn=false;
controls.addEventListener('start',()=>{fit=null});
/* callouts: names down both sides with leader lines, like an exploded drawing */
const callPool=[];
function callouts(){
  const svg=$('call'),show=hw()&&labelsOn&&!selected&&carAmt>.35&&!$('cars').classList.contains('open');svg.style.display=show?'':'none';if(!show)return;
  const items=[];const nodes=CAR.model?ASM.flatMap(a=>a.parts.map(p=>[p.name,p.node,p])):focus?focus.parts.map(p=>[p.name,p.node,p]):ASM.map(a=>[a.name,a.group,null,a]);
  const w=new THREE.Vector3(),L=LAY(),lo=74,hi=innerHeight-L.bar-L.panel-12;
  nodes.forEach(([n,o,p,a])=>{o.getWorldPosition(w);w.project(camera);items.push({n,p,a,x:(w.x+1)/2*innerWidth,y:(1-w.y)/2*innerHeight})});
  items.sort((a,b)=>a.x-b.x);const half=Math.ceil(items.length/2),sides=[items.slice(0,half),items.slice(half)];
  while(callPool.length<items.length){const g=document.createElementNS('http://www.w3.org/2000/svg','g');['path','circle','text'].forEach(q=>g.appendChild(document.createElementNS('http://www.w3.org/2000/svg',q)));svg.appendChild(g);callPool.push(g);g.lastChild.addEventListener('click',()=>{const it=g._it;if(!it)return;if(it.p){if(CAR.model)pick(it.p);else{selected=it.p;refresh()}}else if(it.a)open(it.a)})}
  let i=0;sides.forEach((S,sd)=>{S.sort((a,b)=>a.y-b.y);const gap=Math.min(19,(hi-lo)/Math.max(1,S.length));let y=lo;S.forEach((it,j)=>{it.ly=Math.max(y,Math.min(it.y,hi-(S.length-1-j)*gap));y=it.ly+gap});
    S.forEach(it=>{const g=callPool[i++];g._it=it;g.style.display='';const [pa,ci,tx]=g.children,x=sd?innerWidth-8:8;tx.setAttribute('x',x);tx.setAttribute('y',it.ly+4);tx.setAttribute('text-anchor',sd?'end':'start');if(tx.textContent!==it.n)tx.textContent=it.n;
      const wd=it.n.length*5.7+6,ex=sd?x-wd:x+wd;pa.setAttribute('d','M'+ex.toFixed(1)+' '+it.ly.toFixed(1)+'L'+it.x.toFixed(1)+' '+it.y.toFixed(1));ci.setAttribute('cx',it.x);ci.setAttribute('cy',it.y);ci.setAttribute('r',2.2)})});
  for(;i<callPool.length;i++)callPool[i].style.display='none';
}
/* runs every frame */
let last=performance.now();
function tick(){
  const now=performance.now(),dt=Math.min(.05,(now-last)/1000);last=now;if(!hw()){camera.clearViewOffset();$('call').style.display='none';return}
  if(CAR.model){
    const pc=CAR.piece,k=CAR.k/1000,cyc=pc.lockMotion?7:pc.id==='art_gear'?9:4.6;
    if(running||runT>0){runT+=dt/cyc;if(runT>=1)runT=running?runT-1:0}
    const fresh=!CAR.map||CAR.gen!==carGen;
    if(fresh){CAR.gen=carGen;CAR.map={};ASM.forEach(a=>a.parts.forEach(p=>CAR.map[p.name]=p));applyFinish()}
    runMotion(pc,CAR.map,runT,k);
    if(fresh&&pc.parts.some(r=>r.chain)){drawn=false;fitView()}
    let low=1e9;pc.parts.forEach(p=>{low=Math.min(low,(p.c[1]-p.size[1]/2+p.ex[1]*carAmt)*k)});ROOT.position.y=-low;
  }
  const L=LAY(),free=innerHeight-L.bar-L.panel-64,off=Math.round((64+free/2)-innerHeight/2);camera.setViewOffset(innerWidth,innerHeight,0,-off,innerWidth,innerHeight);
  if(fit){const s=.12;camera.position.lerp(fit.pos,s);controls.target.lerp(fit.tgt,s);if(camera.position.distanceTo(fit.pos)<.004)fit=null}
  callouts();
}
/* a specimen from the archive opens as the reference model for its kind, in its own finish */
function specimenCar(s){
  const pid=ART_KIND[s.kind]||'art_flatbar',id='spec_'+scanSlug(s.code),c=modelCar(pid,s.kindName||s.code,s.kind);
  c.id=id;c.spec=s;c.dims=s.dims;c.search=s.kindName||'';c.fin=s.finish||null;c.name=(s.kindName||s.code).toUpperCase();
  const b=c.build;c.build=()=>{b();finish=c.fin};CARS[id]=c;return id;
}
/* STL download */
$('mSTL').onclick=()=>{const k=CAR.k/1000,L=[];ASM.forEach(a=>a.parts.forEach(p=>{if(!selected||p===selected)L.push({geo:p.geo,offset:selected?[0,0,0]:p.rec.c})}));
  const a=document.createElement('a');a.download='artifactium-'+slug(CAR.label||CAR.name)+(selected?'-'+slug(selected.name):'')+'-v7.stl';a.href=URL.createObjectURL(toSTL(L,k));document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),9000);closeMenu()};
