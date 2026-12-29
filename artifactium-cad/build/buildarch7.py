import sys
S='/home/claude/artifactium/artifactium-archive-v6.html';O='/home/claude/artifactium/artifactium-archive-v7.html'
t=open(S).read()
def rep(a,b,n=1):
    global t
    c=t.count(a)
    if c!=n: sys.exit('FOUND %d want %d: %r'%(c,n,a[:110]))
    t=t.replace(a,b)
rep('<span class="ver">v6</span>','<span class="ver">v7</span>')
rep(".chip{border-radius:0!important}\n",""".chip{border-radius:0!important}
.mat img.ren{object-fit:contain;padding:9%;box-sizing:border-box;filter:drop-shadow(2px 5px 4px rgba(0,0,30,.38))}
.mat .ex{position:absolute;left:0;bottom:0;background:#fff;color:#6a6a6a;font-size:9px;letter-spacing:.8px;padding:2px 6px}
.exnote{border:1px solid #3d3d3d;border-left:6px solid #1e6fd9;background:#fff;padding:8px 10px;font-size:13px;margin:10px 0}
""")
# new kind
rep("    'toggle':{name:'Toggle',","    'swivel-hook':{name:'Swivel snap hook',aliases:['lobster clasp','trigger snap','purse clip','strap hook']},\n    'toggle':{name:'Toggle',")
rep("const KSHAPE = {","const KSHAPE = {'swivel-hook':'turnlock',")
rep("  'turnlock':['Mechanism','Plate shape'],","  'turnlock':['Mechanism','Plate shape'],\n  'swivel-hook':['Strap width','Gate type'],")
rep("const KDEF = {","const KDEF = {\n  'swivel-hook':{m:['zinc','brass','steel'],d:[25,70],mv:['spring','rotating'],src:['purse','luggage']},")
# rendered pictures of the CAD models, tinted to each specimen
rep("const visual = (s,big) => s.photo?`<img src=\"${big&&s.photoFull?s.photoFull:s.photo}\" alt=\"\" loading=\"lazy\">`:shapeSVG(s);","""/* pictures of the CAD models: one neutral render per kind, tinted, rusted, bent or crushed to match the specimen */
const REN={},RENC=new Map();
const renReady=Promise.all(Object.keys(KIND).map(k=>new Promise(ok=>{const i=new Image();i.onload=()=>{REN[k]=i;ok()};i.onerror=ok;i.src='pieces/artifactium-kind-'+k+'-v7.webp'})));
function renderURL(s){
  const base=REN[s.kind];if(!base)return '';const p=paintOf(s),cd=s.condition,rust=cd.includes('rusted'),pat=cd.includes('patina'),cr=cd.includes('crushed'),be=cd.includes('bent');
  const key=[s.kind,p.fill,rust,pat,cr,be].join('|');if(RENC.has(key))return RENC.get(key);
  const n=200,c=document.createElement('canvas');c.width=c.height=n;const g=c.getContext('2d');
  g.save();g.translate(n/2,n/2);if(cr){g.rotate(-.24);g.scale(1.02,.6);g.transform(1,0,-.22,1,0,0)}else if(be){g.rotate(.14);g.transform(1,.1,.12,1,0,0);g.scale(.92,.92)}g.drawImage(base,-n/2,-n/2,n,n);g.restore();
  const m=document.createElement('canvas');m.width=m.height=n;m.getContext('2d').drawImage(c,0,0);
  const h=parseInt(p.fill.slice(1),16),li=Math.max(h>>16,(h>>8)&255,h&255)>150?.3:.12,mix=v=>Math.round(v+(255-v)*li);
  g.globalCompositeOperation='multiply';g.fillStyle=`rgb(${mix(h>>16)},${mix((h>>8)&255)},${mix(h&255)})`;g.fillRect(0,0,n,n);
  if(rust||pat){let a=7;const r=()=>(a=(a*16807)%2147483647)/2147483647;for(let i=0;i<(rust?90:40);i++){g.fillStyle=rust?`rgba(${150+r()*30|0},${78+r()*22|0},38,${.16+r()*.34})`:`rgba(92,112,98,${.1+r()*.2})`;g.beginPath();g.ellipse(r()*n,r()*n,3+r()*18,2+r()*11,r()*3,0,7);g.fill()}}
  g.globalCompositeOperation='destination-in';g.drawImage(m,0,0);
  const u=c.toDataURL('image/png');RENC.set(key,u);return u;
}
const visual = (s,big) => {if(s.photo)return `<img src="${big&&s.photoFull?s.photoFull:s.photo}" alt="" loading="lazy">`;const u=renderURL(s);return u?`<img class="ren" src="${u}" alt="">`:shapeSVG(s)};
/* starter records are made up to show how a record works; anything people log is real */
const EXCODES=new Set(BASE.map(s=>s.code));
const isExample = s => s.sim||(EXCODES.has(s.code)&&!s.touched);""")
rep("""  return `<button class="card" data-code="${s.code}"><div class="mat">${visual(s)}""","""  return `<button class="card" data-code="${s.code}"><div class="mat">${visual(s)}${isExample(s)?'<span class="ex">EXAMPLE</span>':''}""")
rep("""  <div class="rtop"><div class="mat">${visual(s,true)}</div>""","""  ${isExample(s)?'<div class="exnote">Example record. It shows what a filled in piece looks like. The maker, notes and place are made up.</div>':''}
  <div class="rtop"><div class="mat">${visual(s,true)}</div>""")
# sprites in the flowchart use the same pictures
rep("  const p=paintOf(s),key=[s.shape||KSHAPE[s.kind],","  const ru=renderURL(s);if(ru){let o=SPR.get(ru);if(!o){o={img:new Image(),ok:false};o.img.onload=()=>{o.ok=true;drawSoon()};o.img.src=ru;SPR.set(ru,o)}return o}\n  const p=paintOf(s),key=[s.shape||KSHAPE[s.kind],")
# real archive first
rep("crowd:'4000'};","crowd:'0',ex:'1'};")
rep("if(p.crowd!=null)S.crowd=p.crowd}","if(p.crowd!=null&&p.v7)S.crowd=p.crowd;if(p.ex!=null)S.ex=p.ex}")
rep("crowd:S.crowd}))","crowd:S.crowd,ex:S.ex,v7:1}))")
rep("const ALL = () => BASE.concat(REMOTE,added,SIM);","const ALL = () => (S.ex==='0'?[]:BASE).concat(REMOTE,added,SIM);")
rep("const byCode = c => ALL().find(s=>s.code===c);","const byCode = c => ALL().find(s=>s.code===c)||BASE.find(s=>s.code===c);")
rep('    <label>Sample crowd<select id="sCrowd">','    <label>Example records<select id="sEx"><option value="1">Show them</option><option value="0">Hide them, real finds only</option></select></label>\n    <label>Sample crowd<select id="sCrowd">')
rep("$('sCrowd').value=S.crowd;","$('sCrowd').value=S.crowd;$('sEx').value=S.ex;")
rep("$('sCrowd').onchange=","$('sEx').onchange=e=>{S.ex=e.target.value;savePrefs();refresh()};\n$('sCrowd').onchange=")
rep("if(b)Object.assign(b,norm(r));","if(b){Object.assign(b,norm(r));b.touched=true}")
rep("$('countline').textContent=`${ONLINE?'Shared archive':'This phone only'} ","const real=REMOTE.length+added.length;$('countline').textContent=`${ONLINE?'Shared archive':'This phone only'} \\u00b7 ${real} real find${real===1?'':'s'} ")
rep("'<div class=\"empty\">Nothing in the archive matches those filters.</div>'","'<div class=\"empty\">'+(ALL().length?'Nothing in the archive matches those filters.':'No finds logged yet. Tap the plus to log the first one.')+'</div>'")
# the 3D view gets the specimen finish
rep("hunch:s.hunch,origin:s.origin}}","hunch:s.hunch,origin:s.origin,finish:fin3d(s)}}")
rep("function explode3d(code){","const fin3d=s=>{const h=parseInt(paintOf(s).fill.slice(1),16),met=MATS[s.material].cls==='Metal'&&!COATS.includes(finishOf(s));return [h,met?1:0,s.condition.includes('rusted')?.75:met?(finishOf(s)==='polished'?.18:.34):.5]};\nfunction explode3d(code){")
rep("buildFilterRow();renderMenu();refresh();sync();","buildFilterRow();renderMenu();refresh();sync();renReady.then(()=>{SPR.clear();render();if(stack.length&&FV.L)drawSoon()});")
rep("const d=P.size_mm||[];","const d=(P.size_mm||[]).map(v=>Math.round(v*10)/10||.1);")
open(O,'w').write(t);print('built',len(t))
