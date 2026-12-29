from playwright.sync_api import sync_playwright
from PIL import Image
import io,os
OUT='/home/claude/artifactium/pieces/'
full=['zipper','snap','turnlock','buckle','sidebuckle','swivel','toggle','screwset','rivet','grommet','cotter','pen','key','gear','hinge','spring','charm','flatbar']
kinds={'zipper-slider':('zipper',['Slider body','Pull tab'],[.5,1.1,.8]),'zipper-pull':('zipper',['Pull tab'],[.25,1.3,.6]),'snap':('snap',['Cap','Socket','Stud','Post','Ring spring'],[.6,.35,1]),'buckle':('buckle',['Frame','Roller','Prong'],[.5,1.3,.7]),
'turnlock':('turnlock',['Frame','Turn piece','Corner screws'],[.5,1.2,.8]),'swivel-hook':('swivel',None,[.5,.3,1]),'toggle':('toggle',['Toggle'],[.4,.8,1]),'machine-screw':('screwset',['Machine screw'],[.7,.5,1]),'hex-nut':('screwset',['Hex nut'],[.7,.9,1]),'cotter':('cotter',['Cotter pin'],[.5,1.4,.8]),
'rivet':('rivet',['Cap','Burr nail'],[.7,.5,1]),'grommet':('grommet',['Toothed washer','Eyelet barrel'],[.6,1,1]),'compression':('spring',['Spring'],[.7,.35,1]),'charm':('charm',['Charm','Jump ring'],[.2,1.3,.6]),'gear':('gear',['Great wheel'],[.3,1.2,.7]),'key-blank':('key',['Key'],[.35,.35,1]),
'hinge':('hinge',['Left leaf','Right leaf','Pin'],[.5,1.1,.9]),'pen-tip':('pen',['Writing tip','Ball'],[.55,.5,1]),'flat-two-hole':('flatbar',['Bar'],[.5,1.2,.8])}
PREP="""([names,dir,neutral])=>{const A=ART,T=A.THREE;A.stopLoop=true;document.querySelectorAll('body>*:not(#c)').forEach(e=>e.style.display='none');document.body.style.background='transparent';document.documentElement.style.background='transparent';
 A.scene.background=null;A.floor.visible=false;if(A.grid())A.grid().visible=false;const b=new T.Box3();
 A.asm.forEach(a=>a.parts.forEach(p=>{const on=!names||names.includes(p.name);p.node.visible=on;if(neutral){p.mat.color.setHex(0xd8dbdf);p.mat.metalness=.85;p.mat.roughness=.34;p.mat.onBeforeCompile=()=>{};p.mat.customProgramCacheKey=()=>'n';p.mat.needsUpdate=true}if(on)b.expandByObject(p.mesh,true)}));
 const c=b.getCenter(new T.Vector3()),d=new T.Vector3(...dir).normalize(),cam=A.camera;cam.clearViewOffset();cam.aspect=1;cam.updateProjectionMatrix();A.renderer.setPixelRatio(1);A.renderer.setSize(420,420,true);
 const r=new T.Vector3().crossVectors(new T.Vector3(0,1,0),d).normalize(),u=new T.Vector3().crossVectors(d,r),t=Math.tan(cam.fov*Math.PI/360)*.9;let D=.05,v=new T.Vector3();
 A.asm.forEach(a=>a.parts.forEach(p=>{if(!p.node.visible)return;const g=p.geo.attributes.position;for(let i=0;i<g.count;i+=3){v.fromBufferAttribute(g,i).applyMatrix4(p.mesh.matrixWorld).sub(c);const z=v.dot(d);D=Math.max(D,z+Math.abs(v.dot(r))/t,z+Math.abs(v.dot(u))/t)}}));
 cam.near=.01;cam.position.copy(c).addScaledVector(d,D);cam.up.set(0,1,0);cam.lookAt(c);cam.updateProjectionMatrix();cam.updateMatrixWorld();A.scene.children.forEach(o=>{if(o.isLine||o.isLineSegments||o.isSprite)o.visible=false});A.renderer.render(A.scene,cam);return A.renderer.domElement.toDataURL('image/png')}"""
import base64
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    jobs=[('thumb-'+f,f,None,None,False) for f in full]+[('kind-'+k,v[0],v[1],v[2],True) for k,v in kinds.items()]
    for name,pid,names,d,neu in jobs:
        pg=b.new_page(viewport={'width':420,'height':420});pg.on('pageerror',lambda e:print(name,'ERR',str(e)[:200]))
        pg.goto(f'http://127.0.0.1:8855/artifactium-v7.html#art_{pid}');pg.wait_for_function('window.ART&&ART.car&&ART.asm.length>0',timeout=20000);pg.wait_for_timeout(700)
        if d is None: d=pg.evaluate('ART.car.piece.camera||[.7,.75,1]')
        u=pg.evaluate(PREP,[names,d,neu]);im=Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGBA')
        if neu:
            a=im.getchannel('A');g=im.convert('L');px=sorted(x for x,y in zip(g.getdata(),a.getdata()) if y>200);hi=px[int(len(px)*.93)] or 255;g=g.point(lambda x:min(255,int(x*250/hi)));im=Image.merge('RGBA',(g,g,g,a))
        im.resize((200,200),Image.LANCZOS).save(OUT+f'artifactium-{name}-v7.webp',quality=86);pg.close()
    b.close()
fs=[f for f in sorted(os.listdir(OUT)) if f.endswith('.webp')];S=Image.new('RGB',(200*10,200*((len(fs)+9)//10)),(42,100,192))
for i,f in enumerate(fs):
    m=Image.open(OUT+f).convert('RGBA');S.paste(m,(i%10*200,i//10*200),m)
S.save('/tmp/t.png');print(len(fs),sum(os.path.getsize(OUT+f) for f in fs)//1024,'KB')
