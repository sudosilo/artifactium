import re,sys
S='/home/claude/artifactium/artifactium-v6.html';O='/home/claude/artifactium/artifactium-v7.html'
t=open(S).read()
def rep(a,b,n=1):
    global t
    c=t.count(a)
    if c!=n: sys.exit('FOUND %d want %d: %r'%(c,n,a[:110]))
    t=t.replace(a,b)
rep('<!-- artifactium v6 build 2026-11-27: Hub View engine with the Artifactium archive -->','<!-- artifactium v7 build 2026-12-28: CAD modeled pieces, slice view, running mechanisms -->')
# ---- styles
rep("#hb{position:fixed;","""#bar{display:block;padding:8px 10px 10px;z-index:20}
#bar .r{display:grid;gap:6px;margin-bottom:6px}
#bar .r1{grid-template-columns:44px 1fr 44px}
#bar .r2{grid-template-columns:repeat(5,1fr)}
#bar .r3{grid-template-columns:1fr 1fr;margin-bottom:0;gap:12px}
#bar button{height:42px;padding:0 2px;font-size:11.5px;letter-spacing:.2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#bar .r1 button{font-size:14px}
#bar .r1 #bPrev,#bar .r1 #bNext{font-size:20px}
#bar #bRun{border-left:6px solid #1e6fd9}
#bar #bRun.on{background:#1e6fd9;color:#fff;border-color:#1e6fd9}
#bar button:disabled{opacity:.3}
.sl{min-width:0}.sl input{min-width:0;height:26px}
input[type=range]{accent-color:#1e6fd9}
#panel{position:fixed;left:0;right:0;height:158px;z-index:18;background:rgba(255,255,255,.95);border-top:1px solid #3d3d3d;border-left:8px solid #1e6fd9;box-sizing:border-box;display:none;flex-direction:column}
#panel.open{display:flex}
#panel .hd{display:grid;grid-template-columns:1fr auto auto auto;gap:6px;padding:7px 8px 5px 10px;align-items:center}
#panel .hd b{font-size:15px;text-transform:uppercase;letter-spacing:.3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#panel .hd small{display:block;font-size:11px;color:#6a6a6a;font-weight:normal;letter-spacing:.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#panel .hd button{height:36px;padding:0 9px;font-size:11px}
#panel .bd{flex:1;overflow:auto;padding:0 10px 8px;font-size:13px;line-height:1.4}
#panel .bd p{margin:0 0 5px}
#panel dl{display:grid;grid-template-columns:92px 1fr;gap:2px 8px;margin:0}
#panel dt{color:#6a6a6a;font-size:11px;text-transform:uppercase;letter-spacing:.4px;padding-top:2px}
#panel dd{margin:0}
#panel .q{color:#1e6fd9}
#call{position:fixed;inset:0;width:100%;height:100%;z-index:10;pointer-events:none}
#call text{font:11px 'Helvetica Neue',Helvetica,Arial,sans-serif;fill:#3d3d3d;pointer-events:auto;cursor:pointer;paint-order:stroke;stroke:#f3f1ec;stroke-width:4px;stroke-linejoin:round}
#call path{fill:none;stroke:#3d3d3d;stroke-width:.8;opacity:.65}
#call circle{fill:#1e6fd9}
#fin{position:fixed;left:0;right:0;z-index:21;background:#fff;border-top:1px solid #3d3d3d;display:none;gap:6px;overflow-x:auto;padding:8px 10px;scrollbar-width:none}
#fin.open{display:flex}
#fin button{flex:none;width:74px;height:58px;padding:0;font-size:10px;line-height:1.15;text-transform:none;letter-spacing:0;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;padding-bottom:4px;white-space:normal}
#fin button i{width:26px;height:26px;border-radius:50%;border:1px solid #3d3d3d;margin-bottom:3px}
#fin button.on{outline:3px solid #1e6fd9;outline-offset:-3px;background:#fff;color:#3d3d3d}
#cars .g{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;padding:8px}
#cars .g button{padding:0 2px 6px;font-size:10.5px;line-height:1.2;text-transform:none;letter-spacing:0;background:#fff;height:auto}
#cars .g button.sel{outline:3px solid #1e6fd9;outline-offset:-2px;background:#fff;color:#3d3d3d}
#cars .g img{display:block;width:100%;aspect-ratio:1/1;object-fit:contain}
#menu .two{display:grid;grid-template-columns:1fr 1fr;gap:6px}
#menu .sl{margin:4px 0 10px}
#menu button.on{background:#3d3d3d;color:#fff}
#toast{position:fixed;left:50%;top:66px;transform:translateX(-50%);z-index:19;background:#fff;border:1px solid #3d3d3d;border-left:6px solid #1e6fd9;padding:8px 12px;font-size:12px;display:none;max-width:86vw;box-sizing:border-box}
#hb{position:fixed;""")
rep("#cars{position:fixed;left:12px;bottom:64px;","#cars{position:fixed;left:10px;right:10px;max-width:460px;bottom:64px;")
rep("#cars{position:fixed;left:10px;right:10px;max-width:460px;bottom:64px;z-index:22;background:#fff;border:1px solid #3d3d3d;min-width:220px;max-height:60vh;","#cars{position:fixed;left:10px;right:10px;max-width:460px;bottom:64px;z-index:22;background:#fff;border:1px solid #3d3d3d;min-width:220px;max-height:64vh;")
# ---- menu view section
rep("<h4>SCAN A PHOTO</h4>","""<h4>VIEW</h4>
<div class="two"><button id="bLbl" class="on">Labels</button><button id="bParts">Parts list</button><button id="bCoin">Quarter for scale</button><button id="bFin">Finishes</button><button id="bBP" class="on">Blueprint</button><button id="bPaint">Paint</button></div>
<label class="sl">OPACITY <input id="alpha" type="range" min="5" max="100" value="100"></label>
<button id="bReset">Reset view</button>
<button id="mSTL">Download 3D print file</button>
<div class="note" id="mSTLNote">Saves the selected part, or the whole piece, as an STL at real size.</div>
<h4>SCAN A PHOTO</h4>""")
a=t.index('<div id="bar">');b=t.index('<script type="importmap">')
t=t[:a]+'''<svg id="call"></svg>
<div id="toast"></div>
<div id="panel"><div class="hd"><b id="pnName"></b><button id="pnLog">Log</button><button id="pnBuy">Find</button><button id="pnMore">Print</button></div><div class="bd" id="pnBody"></div></div>
<div id="fin"></div>
<div id="paint"></div>
<div id="cars"></div>
<div id="bar">
<div class="r r1"><button id="bPrev" aria-label="Previous piece">&#8249;</button><button id="bCar" aria-label="Choose piece">&#8801; <span id="bCarName">PIECE</span></button><button id="bNext" aria-label="Next piece">&#8250;</button></div>
<div class="r r2"><button id="bBack">Back</button><button id="bExplode">Explode</button><button id="bRun">Run</button><button id="bWire">X-Ray</button><button id="bInfo" class="on">Info</button></div>
<div class="r r3"><label class="sl">EXPLODE <input id="slide" type="range" min="0" max="100" value="0"></label><label class="sl">SLICE <input id="cut" type="range" min="0" max="100" value="0"></label></div>
</div>
'''+t[b:]
rep("#paint{flex-basis:100%;display:none;","#paint{position:fixed;left:0;right:0;z-index:21;background:#fff;border-top:1px solid #3d3d3d;padding:8px 10px;display:none;")
rep("import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';","import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';\nimport {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';\nimport {loadPiece,partGeometry,MATERIALS,FINISHES,material,sliceMaterial,runMotion,canRun,sweep,toSTL} from './artifactium-models-v7.js';")
rep("const renderer=new THREE.WebGLRenderer({canvas,antialias:true});","const renderer=new THREE.WebGLRenderer({canvas,antialias:true,alpha:true});\nrenderer.localClippingEnabled=true;renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;")
rep("scene.add(new THREE.HemisphereLight(0xffffff,0xd6d0c4,1.7));","const hemi=new THREE.HemisphereLight(0xffffff,0xd6d0c4,1.7);scene.add(hemi);")
rep("grid.position.y=-0.002;scene.add(grid);","""grid.position.y=-0.002;scene.add(grid);
/* studio for the pieces: soft room reflections, one shadow light, and a floor ruled in centimeters */
const pm=new THREE.PMREMGenerator(renderer);const ROOM=pm.fromScene(new RoomEnvironment(renderer),.03).texture;
const key=new THREE.DirectionalLight(0xffffff,1.25);key.position.set(2.2,6,3.2);key.castShadow=true;key.shadow.mapSize.set(2048,2048);key.shadow.radius=7;key.shadow.bias=-.0004;key.shadow.normalBias=.012;
Object.assign(key.shadow.camera,{left:-3.2,right:3.2,top:3.2,bottom:-3.2,near:.5,far:16});key.visible=false;scene.add(key);
const floor=new THREE.Mesh(new THREE.PlaneGeometry(40,40),new THREE.ShadowMaterial({opacity:.2}));floor.rotation.x=-PI/2;floor.position.y=-.004;floor.receiveShadow=true;floor.visible=false;scene.add(floor);
let cmGrid=null;
const CUT=new THREE.Plane(new THREE.Vector3(0,0,-1),99);""")
# ---- build: keep CAD edges
rep("p.edges=new THREE.LineSegments(new THREE.EdgesGeometry(p.geo,20),","p.edges=new THREE.LineSegments(p.geo.userData.edges||new THREE.EdgesGeometry(p.geo,20),")
rep("p.wf=new THREE.LineSegments(new THREE.WireframeGeometry(p.geo),","p.wf=new THREE.LineSegments(p.rec?new THREE.BufferGeometry():new THREE.WireframeGeometry(p.geo),")
rep("    p.geo.computeBoundingSphere();\n    rad=","    if(p.rec)dressPart(p);\n    p.geo.computeBoundingSphere();\n    rad=")
# ---- real sizes
rep("const mm=v=>Math.round(v*1000);","const mm=v=>{const x=v*1000/((CAR&&CAR.k)||1);return CAR&&CAR.k?Math.round(x*10)/10:Math.round(x)};\nconst hw=()=>!!(CAR&&CAR.hardware);")
# ---- refresh
rep("""    p.edges.material.opacity=off?0.06:dim?0.15:(wire?0.9:0.75)*Math.max(alpha,0.35);""","""    if(p.rec){const ghost=(off||dim)?0.13:(wire?0.1:1)*alpha*p.mat.userData.base;p.mat.opacity=ghost;p.mat.depthWrite=ghost>0.9;{const tr=ghost<0.999;if(p.mat.transparent!==tr){p.mat.transparent=tr;p.mat.needsUpdate=true}}p.mesh.castShadow=ghost>0.5;p.back.visible=cutAmt>0&&ghost>0.9;p.edges.material.opacity=(off||dim)?0.12:(wire?0.95:0.5)*Math.max(alpha,0.35);p.wf.visible=false;return}
    p.edges.material.opacity=off?0.06:dim?0.15:(wire?0.9:0.75)*Math.max(alpha,0.35);""")
rep("    typeOut('p'+focus.name+'/'+selected.name,","    if(!hw())typeOut('p'+focus.name+'/'+selected.name,")
rep("    typeOut('a'+focus.name,","    if(!hw())typeOut('a'+focus.name,")
rep("  paintBuild();updateShop();if(typeof explodeLabel==='function')explodeLabel();","  paintBuild();updateShop();if(typeof explodeLabel==='function')explodeLabel();if(typeof drawPanel==='function')drawPanel();")
rep("  else{carTarget=0}\n  refresh();\n}","  else{carTarget=0}\n  refresh();if(hw())fitView();\n}")
# ---- explode button
rep("""  if(focus){b.textContent=focus.target>0.5?'Collapse':'Explode';b.classList.toggle('on',extra);return}""","""  if(CAR&&CAR.model){b.textContent=carTarget>0.5?'Collapse':'Explode';b.classList.toggle('on',carTarget>0.5);return}
  if(focus){b.textContent=focus.target>0.5?'Collapse':'Explode';b.classList.toggle('on',extra);return}""")
rep("b.textContent=extra?'Collapse':carTarget>0.5?'Extra explode':'Explode'","b.textContent=extra?'Collapse':carTarget>0.5?'Explode more':'Explode'")
rep("document.getElementById('bExplode').onclick=()=>{\n  if(focus&&!extra)","document.getElementById('bExplode').onclick=()=>{\n  if(CAR.model){carTarget=carTarget>0.5?0:1;if(carTarget)running=false;explodeLabel();fitView();return}\n  if(focus&&!extra)")
rep("  else{carTarget=1}\n  explodeLabel();\n};","  else{carTarget=1}\n  explodeLabel();if(hw())fitView();\n};")
rep("carTarget=0;focus=null;selected=null;refresh();explodeLabel()};","carTarget=0;focus=null;selected=null;running=false;cutAmt=0;$('cut').value=0;setCut();refresh();explodeLabel();if(hw())fitView(true)};")
rep("if(focus){focus.target=v;focus.amt=v}else{","if(CAR.model){carTarget=carAmt=v;explodeLabel();fitView(false,true)}else if(focus){focus.target=v;focus.amt=v}else{")
# ---- taps
rep("  if(!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>6)return;","""  if(!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>6)return;
  if($('cars').classList.contains('open')||$('fin').classList.contains('open')){closePops();return}""")
rep("  const meshes=a=>a.parts.map(p=>p.mesh);\n","""  const meshes=a=>a.parts.map(p=>p.mesh);
  if(CAR.model){const L=[];ASM.forEach(a=>L.push(...meshes(a)));
    const hit=ray.intersectObjects(L,false).find(h=>cutAmt<=0||CUT.distanceToPoint(h.point)>=0);
    if(!hit){if(selected){selected=focus=null;refresh()}return}
    pick(hit.object.userData.part===selected?null:hit.object.userData.part);return}
""")
# ---- load
rep("function loadCar(id){\n  carGen++;","""async function loadCar(id,then){
  const next=CARS[id];
  if(next.model&&!next.piece){const g=++loadSeq;toast('Loading '+next.label);try{next.piece=await loadPiece(next.model)}catch(e){toast('That piece did not load. Check the connection and tap it again.',4000);return}if(g!==loadSeq)return;toast('')}
  else loadSeq++;
  carGen++;running=false;runT=0;""")
rep("  CAR=CARS[id];CAR.build();buildAll();","  CAR=CARS[id];stage(hw());CAR.build();buildAll();")
rep("  PN=CAR.pn||{};if(!CAR.pn)","  PN=CAR.pn||{};if(!CAR.pn&&!hw())")
rep("  SPECS=[];TREE=[];fetch('ref/archive/'+did+'/specs.json').then(r=>r.ok?r.json():[]).then(j=>{SPECS=j}).catch(()=>{});\n  fetch(","  SPECS=[];TREE=[];if(!hw())fetch('ref/archive/'+did+'/specs.json').then(r=>r.ok?r.json():[]).then(j=>{SPECS=j}).catch(()=>{});\n  if(!hw())fetch(")
rep("  MANUAL={};const gen=carGen;fetch(","  MANUAL={};const gen=carGen;if(!hw())fetch(")
rep("  try{history.replaceState(null,'','#'+id)}catch(e){}\n  refresh();\n}","  try{history.replaceState(null,'','#'+id)}catch(e){}\n  refresh();if(hw())fitView(true);if(then)then();\n}")
# ---- pickers
rep("  const box=document.getElementById('cars');box.innerHTML='';","  const box=document.getElementById('cars');box.innerHTML='';drawGallery(box);")
rep("  LINEUP.forEach(([mk,models])=>{\n    const h=","  LINEUP.filter(x=>x[0]==='Scanned').forEach(([mk,models])=>{\n    const h=")
rep("drawCars();box.style.bottom=(document.getElementById('bar').offsetHeight+6)+'px';","$('fin').classList.remove('open');drawCars();box.style.bottom=(document.getElementById('bar').offsetHeight+6)+'px';")
rep("document.getElementById('bPaint').onclick=()=>{box.classList.toggle('open');","document.getElementById('bPaint').onclick=()=>{menu.classList.remove('open');hb.classList.remove('on');box.style.bottom=document.getElementById('bar').offsetHeight+'px';box.classList.toggle('open');")
# other callers of loadCar that set carTarget afterwards
rep("function openSaved(id){const car=CARS[id];if(!car)return;$('scan').classList.remove('open');loadCar(id);carTarget=1;if(car.urls.length)loadScanModels(car)}","function openSaved(id){const car=CARS[id];if(!car)return;$('scan').classList.remove('open');loadCar(id,()=>{carTarget=1;explodeLabel();fitView();if(car.urls&&car.urls.length)loadScanModels(car)})}")
# ---- recipes become CAD pieces
a=t.index("/* ARTIFACTIUM REFERENCE PIECES:");b=t.index("syncScanned();\n/* ARCHIVE BRIDGE")
t=t[:a]+open('/home/claude/tools/pieces7.js').read()+"\n"+t[b:]
rep("const ARCH_URL='artifactium-archive-v6.html';","const ARCH_URL='artifactium-archive-v7.html';")
rep("  const r=ART_RECIPES.find(x=>x.id===CAR.id);return r?r.kind:'flat-two-hole'}","  return CAR.kind||'flat-two-hole'}")
rep("[/hinge|leaf/,'hinge']","[/hinge|left leaf|right leaf/,'hinge']")
rep("  let it=null;if(CAR.scan&&CAR.scan.data)","  let it=c.p.rec?{material:c.p.rec.material,process:c.p.rec.process}:null;if(CAR.scan&&CAR.scan.data)")
rep("const id=specimenCar(e.data.spec);$('arch').classList.remove('open');loadCar(id);carTarget=1}","const id=specimenCar(e.data.spec);$('arch').classList.remove('open');loadCar(id,()=>{carTarget=1;explodeLabel();fitView()})}")
rep("size_mm:[mmOf(d.x),mmOf(d.y),mmOf(d.z)].sort((a,b)=>b-a)","size_mm:(c.p.rec?c.p.rec.size.slice():[mmOf(d.x),mmOf(d.y),mmOf(d.z)]).sort((a,b)=>b-a)")
# ---- loop
rep("document.getElementById('bInfo').onclick=e=>{infoOn=!infoOn;e.target.classList.toggle('on',infoOn)};","document.getElementById('bInfo').onclick=e=>{infoOn=!infoOn;e.target.classList.toggle('on',infoOn);drawPanel();if(hw())fitView()};")
rep("document.getElementById('bParts').onclick=e=>{","document.getElementById('bParts').onclick=e=>{closeMenu();")
rep("open(it)}};\n    list.appendChild(d);","open(it)}};\n    if(CAR&&CAR.model)d.onclick=()=>focus&&!selected?pick(it):it.parts?(focus=it,refresh()):pick(it);\n    list.appendChild(d);")
rep("const goal=V(0,0,0);","window.ART={THREE,V,camera,controls,scene,renderer,loadCar,fitView,get car(){return CAR},get asm(){return ASM},set(o){if(o.t!==undefined)runT=o.t;if(o.explode!==undefined){carTarget=carAmt=o.explode}if(o.cut!==undefined){cutAmt=o.cut;setCut();refresh()}if(o.finish!==undefined){finish=o.finish;applyFinish()}},FINISHES,floor,grid:()=>cmGrid};\nconst goal=V(0,0,0);")
rep("    a.amt+=(a.target-a.amt)*0.08;","    if(CAR.model)a.amt=carAmt;else a.amt+=(a.target-a.amt)*0.08;")
rep("  if(!document.activeElement||document.activeElement!==slide)","  tick();\n  if(!document.activeElement||document.activeElement!==slide)")
rep("  if(labelsOn&&!selected){\n    const cr","  if(labelsOn&&!selected&&!hw()){\n    const cr")
rep("  const tgt=infoOn&&(selected","  const tgt=!hw()&&infoOn&&(selected")
rep("addEventListener('resize',resize);resize();","addEventListener('resize',()=>{resize();if(typeof fitView==='function'&&hw())fitView(true)});resize();")
rep('  requestAnimationFrame(loop);','  if(ART.stopLoop)return;requestAnimationFrame(loop);')
rep("$('mLog').onclick=()=>{const c=current();if(!c||!c.p)return;","""const WHOLEKIND={art_zipper:'zipper-slider',art_snap:'snap',art_turnlock:'turnlock',art_buckle:'buckle',art_sidebuckle:'buckle',art_toggle:'toggle',art_swivel:'swivel-hook',art_screwset:'machine-screw',art_rivet:'rivet',art_grommet:'grommet',art_cotter:'cotter',art_spring:'compression',art_charm:'charm',art_flatbar:'flat-two-hole',art_gear:'gear',art_key:'key-blank',art_hinge:'hinge',art_pen:'pen-tip'};
$('mLog').onclick=()=>{const c=selected?current():null;
  if(!c||!c.p){const pc=CAR.piece;return openArch({type:'artifactium-open',view:'log',part:{name:focus?focus.name:(CAR.label||CAR.name),assembly:'Whole piece',piece:CAR.name,kind:WHOLEKIND[Object.keys(CARS).find(k=>CARS[k]===CAR)]||CAR.kind||'flat-two-hole',size_mm:pc?pc.size.slice().sort((a,b)=>b-a):[],material:'',origin:{}}})}""")
rep('<button id="mLog" disabled>Log selected part in the archive</button>','<button id="mLog">Log this piece in the archive</button>')
rep("  if($('mLog'))$('mLog').disabled=!(c&&c.p);","")
rep("Tap a part first to log it.</div>","Tap a part first to log only that part.</div>")
rep("sub=focus.parts.length+' parts';","sub=focus.parts.length+(focus.parts.length===1?' part':' parts');")
rep("a.target=1;selected=p;refresh()};\n  q.oninput","a.target=1;selected=p;refresh();if(hw()){explodeLabel();fitView()}};\n  q.oninput")
open(O,'w').write(t);print('built',len(t))
