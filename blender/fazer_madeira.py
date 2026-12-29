
import bpy, bmesh, random, json, os, math, numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
D=os.path.dirname(os.path.abspath(__file__))
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=32; sc.cycles.use_denoising=False
random.seed(13)

# ---------- madeira ----------
def wood(name,dark,mid,light,worn):
    m=bpy.data.materials.new(name); m.use_nodes=True; T=m.node_tree; N=T.nodes; L=T.links
    N.clear(); out=N.new('ShaderNodeOutputMaterial'); B=N.new('ShaderNodeBsdfPrincipled'); L.new(B.outputs[0],out.inputs[0])
    def math_(op,a,b=None,clamp=False):
        n=N.new('ShaderNodeMath'); n.operation=op; n.use_clamp=clamp
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: L.new(v,n.inputs[i])
        return n.outputs[0]
    def mix(f,a,b,mode='MIX'):
        n=N.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type=mode
        for i,v in ((0,f),(6,a),(7,b)):
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            elif isinstance(v,tuple): n.inputs[i].default_value=(*v,1)
            else: L.new(v,n.inputs[i])
        return n.outputs[2]
    def ramp(f,stops):
        n=N.new('ShaderNodeValToRGB'); e=n.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for i,(p,c) in enumerate(stops): e[i].position=p; e[i].color=(*c,1) if isinstance(c,tuple) else (c,c,c,1)
        L.new(f,n.inputs[0]); return n.outputs[0]
    P=N.new('ShaderNodeAttribute'); P.attribute_name='wp'
    Sd=N.new('ShaderNodeAttribute'); Sd.attribute_name='seed'; seed=Sd.outputs['Fac']
    off=N.new('ShaderNodeCombineXYZ')
    for i,k in enumerate((91.7,47.3,23.1)): L.new(math_('MULTIPLY',seed,k),off.inputs[i])
    def noise(sx,sy,det=4,dist=0,rough=.6):
        v=N.new('ShaderNodeVectorMath'); v.operation='MULTIPLY'; L.new(P.outputs['Vector'],v.inputs[0]); v.inputs[1].default_value=(sx,sy,sy)
        a=N.new('ShaderNodeVectorMath'); a.operation='ADD'; L.new(v.outputs[0],a.inputs[0]); L.new(off.outputs[0],a.inputs[1])
        n=N.new('ShaderNodeTexNoise'); L.new(a.outputs[0],n.inputs['Vector']); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=rough; n.inputs['Distortion'].default_value=dist
        return n.outputs[0]
    grain=noise(3.2,95,5,.3); veins=noise(1.1,16,3,1.6); fig=math_('ADD',math_('MULTIPLY',grain,.45),math_('MULTIPLY',veins,.55))
    c=ramp(fig,[(.33,dark),(.52,mid),(.72,light)])
    tone=math_('ADD',math_('MULTIPLY',seed,.75),.6); tc=N.new('ShaderNodeCombineColor')
    for i in range(3): L.new(tone,tc.inputs[i])
    c=mix(1.0,c,tc.outputs[0],'MULTIPLY')
    c=mix(.75,c,ramp(noise(3.0,7,4,.6),[(.38,.30),(.60,1.0)]),'MULTIPLY')
    scr=ramp(noise(7,260,2,0,.4),[(.70,0.0),(.76,1.0)]); c=mix(math_('MULTIPLY',scr,.35),c,worn)
    geo=N.new('ShaderNodeNewGeometry'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['True Normal'],sp.inputs[0])
    edge=math_('SUBTRACT',1.0,ramp(sp.outputs[2],[(.90,0.0),(.985,1.0)]))
    wear=math_('MULTIPLY',edge,ramp(noise(5,30,4),[(.42,.05),(.62,.9)])); c=mix(wear,c,worn)
    L.new(c,B.inputs['Base Color'])
    L.new(math_('ADD',math_('ADD',math_('MULTIPLY',grain,.35),math_('MULTIPLY',wear,.15)),.42,True),B.inputs['Roughness'])
    bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.55; bu.inputs['Distance'].default_value=.004
    L.new(math_('SUBTRACT',fig,math_('MULTIPLY',scr,.4)),bu.inputs['Height']); L.new(bu.outputs[0],B.inputs['Normal'])
    return m
def flat(name,c,r):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; return m
FLOOR=wood('Piso nogueira gasta',(.012,.0065,.0042),(.050,.026,.0155),(.105,.058,.035),(.19,.125,.082))
WALL=wood('Parede nogueira escura',(.0105,.0050,.0036),(.040,.0175,.0112),(.078,.036,.0225),(.15,.088,.057))
PANEL=wood('Almofada',(.0105,.0050,.0036),(.040,.0175,.0112),(.078,.036,.0225),(.052,.025,.016)) # rampa larga: quase sem desgaste
TRIM=wood('Moldura entalhada',(.0075,.0034,.0026),(.026,.0105,.0072),(.052,.0225,.0145),(.14,.076,.047))
GAP=flat('Fresta',(.0022,.0016,.0014),1); NAIL=flat('Prego',(.02,.018,.017),.5)

class Build:
    def __init__(s,name,mats):
        s.bm=bmesh.new(); s.wp=s.bm.verts.layers.float_vector.new('wp'); s.sd=s.bm.verts.layers.float.new('seed'); s.name=name; s.mats=mats
    def board(s,x0,y0,x1,y1,z0,z1,bev=.004,along='x',seed=None,mat=0,tilt=0,top=None):
        seed=random.random() if seed is None else seed
        w,h=x1-x0,y1-y0; c=Vector(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))
        vs=bmesh.ops.create_cube(s.bm,size=1)['verts']
        for v in vs: v.co=Vector((v.co.x*w,v.co.y*h,v.co.z*(z1-z0)))
        if top:
            for v in vs:
                if v.co.z>0: v.co.x-=math.copysign(top,v.co.x); v.co.y-=math.copysign(top,v.co.y)
        if bev:
            es=list({e for v in vs for e in v.link_edges}); q=bmesh.ops.bevel(s.bm,geom=es,offset=bev,segments=2,profile=.6,affect='EDGES')
            vs=list({v for f in q['faces'] for v in f.verts})
        for f in {f for v in vs for f in v.link_faces}: f.material_index=mat
        for v in vs:
            l=v.co.copy(); v[s.wp]=l if along=='x' else Vector((l.y,l.x,l.z)); v[s.sd]=seed
            v.co=Vector((l.x,l.y,l.z+l.x*tilt))+c
    def done(s):
        me=bpy.data.meshes.new(s.name); s.bm.to_mesh(me); s.bm.free(); o=bpy.data.objects.new(s.name,me); sc.collection.objects.link(o)
        for m in s.mats: me.materials.append(m)
        return o

# ---------- piso 3 x 3 m ----------
b=Build('Piso alta',[FLOOR,GAP,NAIL]); b.board(-1,-1,4,4,-.03,-.012,0,mat=1)
R=20; W=3/R; last=0
for i in range(R):
    while True:
        x=random.uniform(0,3)
        if .35<abs(x-last)<2.65: break
    last=x; cut=random.uniform(1.0,1.9)
    for a,l in ((x,cut),(x+cut,3-cut)):
        sd=random.random(); z=random.uniform(-.0012,.0012); t=random.uniform(-.0006,.0006)
        for k in (-6,-3,0,3):
            if a+k>3.1 or a+l+k<-.1: continue
            b.board(a+k+.002,i*W+.003,a+l+k-.002,(i+1)*W-.003,-.02,z,.004,seed=sd,tilt=t)
            for nx in (a+k+.03,a+l+k-.03):
                for ny in (.032,W-.032):
                    if -.05<nx<3.05: b.board(nx-.0045,i*W+ny-.0045,nx+.0045,i*W+ny+.0045,-.01,z+.0012,.0015,mat=2)
floor=b.done()

# ---------- parede 3 x 2,4 m ----------
b=Build('Parede alta',[WALL,GAP,PANEL]); b.board(-1,-1,4,4,-.04,-.022,0,mat=1)
for i in range(20): b.board(i*W+.0025,.9,(i+1)*W-.0025,2.45,-.03,random.uniform(-.0095,-.0065),.007,'y')
for y0,y1 in ((-.02,.24),(.80,.94)):
    sd=random.random()
    for k in (-3,0,3): b.board(k,y0,k+3,y1,-.03,.002,.004,seed=sd)
for i in range(4):
    x=i*.75; sd=random.random()
    for k in (0,3): b.board(x+k-.055,.236,x+k+.055,.804,-.03,.001,.004,'y',seed=sd)
    b.board(x+.055,.24,x+.695,.80,-.03,-.016,0,'y')
    for q in ((x+.055,.24,x+.695,.258),(x+.055,.782,x+.695,.80)): b.board(*q,-.03,-.003,.006)
    for q in ((x+.055,.24,x+.073,.80),(x+.677,.24,x+.695,.80)): b.board(*q,-.03,-.003,.006,'y')
    b.board(x+.12,.305,x+.63,.735,-.017,-.002,.002,'y',mat=2,top=.035)
wall=b.done(); wall.location.x=6

# ---------- folha de molduras: 4 faixas de 3 x 0,2 m ----------
b=Build('Moldura alta',[TRIM,GAP])
for i in range(4): b.board(-.001,i*.2,3.001,(i+1)*.2,-.03,0,.0015,seed=[.35,.55,.2,.8][i])
trim=b.done(); trim.location.x=12

def plane(name,w,h,x):
    me=bpy.data.meshes.new(name); me.from_pydata([(0,0,0),(w,0,0),(w,h,0),(0,h,0)],[],[(0,1,2,3)]); uv=me.uv_layers.new(name='UV')
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[i].uv=c
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); o.location=(x,0,0); return o
sc.world=bpy.data.worlds.new('W'); sc.world.light_settings.distance=.12
def bake(high,w,h,px,py,key,aoPow):
    low=plane(key,w,h,high.location.x); m=bpy.data.materials.new('alvo '+key); m.use_nodes=True; low.data.materials.append(m); nt=m.node_tree; node=nt.nodes.new('ShaderNodeTexImage'); nt.nodes.active=node
    for o in sc.objects: o.select_set(False)
    high.select_set(True); low.select_set(True); bpy.context.view_layer.objects.active=low
    res={}
    for kind,cs in (('DIFFUSE','sRGB'),('NORMAL','Non-Color'),('ROUGHNESS','Non-Color'),('AO','Non-Color')):
        im=bpy.data.images.new(key+kind,px,py); im.colorspace_settings.name=cs; node.image=im
        sc.cycles.samples=96 if kind=='AO' else 24
        kw=dict(type=kind,use_selected_to_active=True,cage_extrusion=.03,max_ray_distance=.08,margin=0)
        if kind=='DIFFUSE': kw['pass_filter']={'COLOR'}
        bpy.ops.object.bake(**kw); a=np.empty(px*py*4,dtype=np.float32); im.pixels.foreach_get(a); res[kind]=a.reshape(py,px,4)
    def save(name,a,cs):
        im=bpy.data.images.new(name,px,py); im.colorspace_settings.name=cs; a[...,3]=1; im.pixels.foreach_set(np.clip(a,0,1).astype(np.float32).ravel()); im.filepath_raw=os.path.join(D,name+'.png'); im.file_format='PNG'; im.save()
    col=res['DIFFUSE'].copy(); col[...,:3]*=np.clip(res['AO'][...,:3],0,1)**aoPow
    save(key+'-cor',col,'sRGB'); save(key+'-normal',res['NORMAL'],'Non-Color'); save(key+'-aspereza',res['ROUGHNESS'],'Non-Color')
    low.location.z=-1; print('OK',key,flush=True)
bake(floor,3,3,1024,1024,'piso',.9)
bake(wall,3,2.4,1024,1024,'parede',.9)
bake(trim,3,.8,1024,256,'moldura',.4)

# ---------- molduras: perfis extrudados ao longo de X; 1 unidade do jogo = 1,5 m ----------
H=.07
def mir(p): return p+[(y,-z) for y,z in reversed(p)]
P={
 'rodape':([[(0,H),(0,.090),(.078,.090),(.086,.084),(.092,.084),(.104,.074),(.104,H)],[(.104,-H),(.104,-.074),(.092,-.084),(.086,-.084),(.078,-.090),(0,-.090),(0,-H)]],0),
 'friso':([[(.590,H),(.590,.077),(.600,.079),(.606,.092),(.622,.094),(.630,.086),(.634,.076),(.634,H)],[(.634,-H),(.634,-.076),(.630,-.086),(.622,-.094),(.606,-.092),(.600,-.079),(.590,-.077),(.590,-H)]],1),
 'cimalha':([mir([(1.505,H),(1.505,.078),(1.520,.080),(1.535,.088),(1.548,.102),(1.560,.106),(1.586,.106),(1.592,.112),(1.612,.112)])],2),
 'guarnicao':([mir([(.100,H),(.100,.080),(.092,.090),(.084,.090),(.078,.083),(.040,.083),(.034,.090),(.022,.094),(.006,.094),(-.004,.088),(-.016,.088),(-.020,.084)])],3),
 'cornija':([mir([(.096,H),(.096,.096),(.106,.100),(.114,.112),(.122,.118),(.140,.118),(.146,.110)])],2),
 'peitoril':([mir([(.085,H),(.085,.080),(.076,.086),(.020,.086),(.014,.092),(.006,.092),(.004,.128),(-.006,.134),(-.018,.134),(-.026,.126)])],1),
 'soleira':([[(.055,.120),(.064,.116),(.073,.100),(.078,.070),(.079,-.070),(.073,-.100),(.064,-.116),(.055,-.120)]],0),
 'pilar':([[(-.074,.088),(-.088,.074),(-.088,-.074),(-.074,-.088),(.074,-.088),(.088,-.074),(.088,.074),(.074,.088),(-.074,.088)]],3),
 'sapata':([[(-.098,.104),(-.104,.098),(-.104,-.098),(-.098,-.104),(.098,-.104),(.104,-.098),(.104,.098),(.098,.104),(-.098,.104)]],1),
}
G={}
for k,(lines,strip) in P.items():
    pos=[];nor=[];uv=[]
    pts=[p for l in lines for p in l]; cy=sum(p[0] for p in pts)/len(pts)
    for l in lines:
        run=0; tot=sum(math.dist(a,b) for a,b in zip(l,l[1:]))
        area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(l,l[1:]+l[:1])); sg=1 if area>0 else -1
        for a,b_ in zip(l,l[1:]):
            d=math.dist(a,b_); ny,nz=(b_[1]-a[1])/d*sg,-(b_[0]-a[0])/d*sg
            v0=(strip+.03+.94*run/tot)/4; run+=d; v1=(strip+.03+.94*run/tot)/4
            q=[(-.5,*a),(.5,*a),(.5,*b_),(-.5,*b_)]; t=[(-.5,v0),(.5,v0),(.5,v1),(-.5,v1)]
            u,w=Vector(q[1])-Vector(q[0]),Vector(q[2])-Vector(q[0]); flip=u.cross(w).dot(Vector((0,ny,nz)))<0
            for i in ((0,2,1,0,3,2) if flip else (0,1,2,0,2,3)): pos+=q[i]; nor+=(0,ny,nz); uv+=t[i]
        ring=l[:-1] if l[0]==l[-1] else l
        for tri in tessellate_polygon([[Vector((p[0],p[1],0)) for p in ring]]):
            for sx in (-1,1):
                T=[ring[i] for i in tri]; A,B_,C=[Vector((sx*.5,*p)) for p in T]
                if (B_-A).cross(C-A).x*sx<0: T=[T[0],T[2],T[1]]
                for p in T: pos+=(sx*.5,*p); nor+=(sx,0,0); uv+=(p[1],(strip+.5+(p[0]-cy)*1.5)/4)
    G[k]={'p':[round(x,4) for x in pos],'n':[round(x,3) for x in nor],'t':[round(x,4) for x in uv]}
    me=bpy.data.meshes.new(k); n=len(pos)//3; me.from_pydata([tuple(pos[i*3:i*3+3]) for i in range(n)],[],[(i,i+1,i+2) for i in range(0,n,3)]); ob=bpy.data.objects.new('Moldura '+k,me); me.materials.append(TRIM); ob.rotation_euler.x=math.pi/2; ob.location=(-2,len(G)*.5,0); sc.collection.objects.link(ob)
json.dump(G,open(os.path.join(D,'molduras.json'),'w'),separators=(',',':'))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D,'madeira.blend'))
print('FIM',flush=True)
