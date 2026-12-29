
# Rua: asfalto, calcadas, terra; portoes de cerca e de garagem. Uso: blender -b --python fazer_rua.py -- nome nome...
import os, sys, textwrap
D=os.path.dirname(os.path.abspath(__file__))
con2=open(os.path.join(D,'fazer_conjunto2.py'),encoding='utf-8').read()
exec(con2.split('\nfor n in sys.argv')[0].replace("40 if kind=='AO'","28 if kind=='AO'"))
from mathutils import Matrix

class Tex: # nos de textura que emendam sem costura a cada 3 m
    def __init__(k,name,build,st,di,ro):
        m=k.mat=bpy.data.materials.new(name); m.use_nodes=True; k.N=m.node_tree.nodes; k.L=m.node_tree.links; B=next(n for n in k.N if n.type=='BSDF_PRINCIPLED')
        P=k.N.new('ShaderNodeAttribute'); P.attribute_name='wp'; s=k.N.new('ShaderNodeSeparateXYZ'); k.L.new(P.outputs['Vector'],s.inputs[0]); w=2*math.pi/3
        ax,ay=k.M('MULTIPLY',s.outputs[0],w),k.M('MULTIPLY',s.outputs[1],w); k.c=[k.M('COSINE',ax),k.M('SINE',ax),k.M('COSINE',ay),k.M('SINE',ay)]
        c,h=build(k); k.L.new(c,B.inputs['Base Color']); k.L.new(k.M('ADD',k.M('MULTIPLY',k.noise(9,3,of=8),.2),ro),B.inputs['Roughness'])
        b=k.N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=st; b.inputs['Distance'].default_value=di; k.L.new(h,b.inputs['Height']); k.L.new(b.outputs[0],B.inputs['Normal'])
    def M(k,op,a,b=None,clamp=False):
        n=k.N.new('ShaderNodeMath'); n.operation=op; n.use_clamp=clamp
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: k.L.new(v,n.inputs[i])
        return n.outputs[0]
    def co(k,f,of,warp=0):
        R=3*f/(2*math.pi); v=k.N.new('ShaderNodeCombineXYZ'); a=[k.M('MULTIPLY',x,R) for x in k.c]
        if warp: q=k.noise(f*2.2,4,of=of+20); a=[k.M('ADD',x,k.M('MULTIPLY',q,warp)) for x in a]
        for i in range(3): k.L.new(a[i],v.inputs[i])
        return v.outputs[0],k.M('ADD',a[3],of)
    def noise(k,f,det=4,r=.55,of=0):
        v,w=k.co(f,of); n=k.N.new('ShaderNodeTexNoise'); n.noise_dimensions='4D'; n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=r; k.L.new(v,n.inputs['Vector']); k.L.new(w,n.inputs['W']); return n.outputs[0]
    def vor(k,f,edge=False,of=0,warp=0):
        v,w=k.co(f,of,warp); n=k.N.new('ShaderNodeTexVoronoi'); n.voronoi_dimensions='4D'; n.feature='DISTANCE_TO_EDGE' if edge else 'F1'; n.inputs['Scale'].default_value=1; k.L.new(v,n.inputs['Vector']); k.L.new(w,n.inputs['W'])
        if edge: return n.outputs['Distance']
        s=k.N.new('ShaderNodeSeparateColor'); k.L.new(n.outputs['Color'],s.inputs[0]); return n.outputs['Distance'],s.outputs[0]
    def ramp(k,f,a,b,ca,cb):
        c3=lambda c:(*c,1) if isinstance(c,tuple) else (c,c,c,1)
        r=k.N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=a; e[1].position=b; e[0].color=c3(ca); e[1].color=c3(cb); k.L.new(f,r.inputs[0]); return r.outputs[0]
    def mix(k,a,b,f=1,mode='MULTIPLY'):
        n=k.N.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type=mode
        for i,v in ((0,f),(6,a),(7,b)):
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            elif isinstance(v,tuple): n.inputs[i].default_value=(*v,1)
            else: k.L.new(v,n.inputs[i])
        return n.outputs[2]
def asf(base,expo,cracks):
    def f(k):
        d,r=k.vor(95); d2,r2=k.vor(48,of=3)
        c=k.ramp(k.noise(1.1,5),.3,.7,tuple(x*.82 for x in base),tuple(x*1.18 for x in base)); c=k.mix(c,k.ramp(r,.0,1.0,1-expo*.45,1+expo*.75)); c=k.mix(c,k.ramp(r2,.86,.90,1.0,1+expo*1.6))
        c=k.mix(c,k.ramp(k.noise(3.2,5,.6,6),.34,.62,.80,1.0)); h=k.M('ADD',k.M('MULTIPLY',k.M('SUBTRACT',1.0,d),.55),k.M('MULTIPLY',k.noise(140,2),.2))
        if cracks==1: # trincas isoladas
            e=k.M('MAXIMUM',k.ramp(k.vor(.75,True,2,.30),.004,.011,0.0,1.0),k.ramp(k.noise(.9,3,of=14),.50,.55,1.0,0.0)); c=k.mix(c,k.ramp(e,0.0,1.0,.22,1.0)); h=k.M('ADD',h,k.M('MULTIPLY',e,2.2))
        if cracks==2: # couro de jacare
            g=k.ramp(k.noise(.8,4,.6,11),.40,.52,1.0,0.0); e=k.M('MAXIMUM',k.ramp(k.vor(6.5,True,5,.16),.020,.060,0.0,1.0),k.M('SUBTRACT',1.0,g)); e2=k.M('MAXIMUM',k.ramp(k.vor(1.6,True,7,.3),.006,.016,0.0,1.0),0.0)
            e=k.M('MINIMUM',e,e2); c=k.mix(c,k.ramp(e,0.0,1.0,.25,1.0)); c=k.mix(c,k.ramp(k.M('MULTIPLY',g,1.0),0.0,1.0,1.0,1.18)); h=k.M('ADD',h,k.M('MULTIPLY',e,2.6))
        return c,h
    return f
def placa(mats,h=3,z=-.03):
    b=Build('a',mats); b.board(0,0,3,h,z,0,0); return b
def mk_asfalto_novo(): return placa([Tex('a',asf((.040,.041,.043),.55,0),.55,.004,.72).mat]),3
def mk_asfalto_gasto(): return placa([Tex('a',asf((.115,.113,.110),1.0,1),.6,.004,.78).mat]),3
def mk_asfalto_trincado(): return placa([Tex('a',asf((.098,.096,.093),.9,2),.65,.005,.8).mat]),3
def mk_asfalto_remendado():
    b=placa([Tex('a',asf((.120,.118,.114),1.0,1),.6,.004,.78).mat,surface('Remendo',lambda k:(k.mix(k.ramp(k.noise(2,det=5),.3,.7,(.030,.031,.032),(.052,.053,.054)),k.ramp(k.noise(120,det=1),.3,.7,.6,1.5)),k.noise(130,det=2)),.62,.5,.004),surface('Piche',lambda k:(k.ramp(k.noise(9,det=3),.3,.7,(.009,.009,.010),(.017,.017,.018)),k.noise(20)),.35,.3,.002)])
    for x0,y0,x1,y1 in ((.35,.4,1.35,1.05),(1.75,.25,2.45,1.5),(.5,1.75,1.05,2.6),(1.6,2.05,2.75,2.55)):
        b.board(x0-.035,y0-.035,x1+.035,y1+.035,-.01,.0012,.001,mat=2); b.board(x0,y0,x1,y1,-.01,.0035,.003,mat=1)
    return b,3
def terra(ped):
    def f(k):
        c=k.ramp(k.noise(1.0,6,.6),.30,.70,(.098,.056,.031),(.188,.115,.067)); c=k.mix(c,k.ramp(k.noise(5,5,.6,4),.32,.64,.74,1.0)); c=k.mix(c,k.ramp(k.noise(90,2,.5,2),.3,.7,.78,1.15))
        d,r=k.vor(16 if ped else 13,of=3); d2,r2=k.vor(34 if ped else 40,of=9); m1=k.M('MULTIPLY',k.ramp(r,.42 if ped else .90,.46 if ped else .92,0.0,1.0),k.ramp(d,.34,.46,1.0,0.0)); m2=k.M('MULTIPLY',k.ramp(r2,.35 if ped else .86,.4 if ped else .88,0.0,1.0),k.ramp(d2,.32,.44,1.0,0.0)); m=k.M('MAXIMUM',m1,m2)
        st=k.ramp(k.M('ADD',k.M('MULTIPLY',r,.5),k.M('MULTIPLY',r2,.5)),.2,.9,(.17,.150,.128),(.34,.315,.285)); c=k.mix(c,st,m,'MIX')
        h=k.M('ADD',k.M('ADD',k.M('MULTIPLY',k.noise(2.2,5,.6,5),2.2),k.M('MULTIPLY',k.noise(30,4,.6,1),.5)),k.M('MULTIPLY',m,.9 if ped else .7)); return c,h
    return f
def mk_terra_batida(): return placa([Tex('a',terra(False),.6,.009,.86).mat]),3
def mk_terra_cascalho(): return placa([Tex('a',terra(True),.7,.009,.86).mat]),3

CIM=surface('Cimento calcada',lambda k:(k.mix(k.mix(k.ramp(k.noise(1.8,det=6),.3,.7,(.235,.228,.215),(.335,.328,.312)),k.ramp(k.noise(8,det=5),.34,.62,.78,1.0)),k.ramp(k.noise(100,det=2),.3,.7,.84,1.1)),k.M('ADD',k.noise(160,14,det=2),k.M('MULTIPLY',k.noise(20,det=4),.5)) if False else k.noise(60,det=5)),.68,.45,.003)
PAV=surface('Paver',lambda k:(k.mix(k.ramp(k.noise(22,det=5),.3,.7,(.20,.195,.185),(.30,.292,.278)),k.ramp(k.m('ADD',k.m('MULTIPLY',k.seed,.6),.70),0.0,1.0,0.0,1.0)),k.noise(90,det=4)),.75,.6,.003)
CAL=surface('Calcario',lambda k:(k.mix(k.ramp(k.noise(30,det=4),.3,.7,(.42,.395,.350),(.56,.535,.485)),k.ramp(k.m('ADD',k.m('MULTIPLY',k.seed,.42),.72),0.0,1.0,0.0,1.0)),k.noise(80,det=4)),.6,.6,.003)
BAS=surface('Basalto',lambda k:(k.mix(k.ramp(k.noise(30,det=4),.3,.7,(.024,.024,.027),(.045,.045,.050)),k.ramp(k.m('ADD',k.m('MULTIPLY',k.seed,.6),.65),0.0,1.0,0.0,1.0)),k.noise(80,det=4)),.55,.6,.003)
JUN=surface('Junta de areia',lambda k:(k.ramp(k.noise(60,det=4),.3,.7,(.060,.052,.042),(.115,.102,.084)),k.noise(120,det=3)),.9,.6,.003)
PED=surface('Pedra bruta',lambda k:(k.mix(k.mix(k.ramp(k.noise(3.5,14,det=6,r=.65),.3,.7,(.150,.148,.150),(.290,.285,.280)),k.ramp(k.m('ADD',k.m('MULTIPLY',k.seed,.7),.62),0.0,1.0,0.0,1.0)),k.ramp(k.noise(70,det=3),.3,.6,.75,1.05)),k.noise(14,det=7,r=.65)),.62,.8,.008)
def pedras(polys,mats,z0=-.016,inset=.0035): # pedrinhas: tronco de piramide por pedra, direto na malha
    V=[];F=[];A=[];S_=[];MI=[]
    for p,z,sd,mi in polys:
        cx=sum(q[0] for q in p)/len(p); cy=sum(q[1] for q in p)/len(p); n=len(p); k=len(V)
        for q in p: V.append((q[0],q[1],z0))
        for q in p: d=math.hypot(q[0]-cx,q[1]-cy); t=max(0,1-inset*1.4/max(d,1e-6)); V.append((cx+(q[0]-cx)*t,cy+(q[1]-cy)*t,z))
        F.append(tuple(k+n+i for i in range(n))); MI.append(mi)
        for i in range(n): j=(i+1)%n; F.append((k+i,k+j,k+n+j,k+n+i)); MI.append(mi)
        A+=[(q[0],q[1],0) for q in p]*2; S_+=[sd]*(2*n)
    me=bpy.data.meshes.new('p'); me.from_pydata(V,[],F); a=me.attributes.new('wp','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.array(A,dtype=np.float32).ravel()); a=me.attributes.new('seed','FLOAT','POINT'); a.data.foreach_set('value',np.array(S_,dtype=np.float32))
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index',MI); o=bpy.data.objects.new('p',me); sc.collection.objects.link(o)
    b=Build('f',[JUN]); b.board(-1,-1,4,4,-.03,-.0085,0,seed=.3); t=b.done()
    for x in sc.objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active=o; t.select_set(True)
    n0=len(o.data.polygons); t.data.materials.clear()
    for m in mats+[JUN]: t.data.materials.append(m)
    t.data.polygons.foreach_set('material_index',[len(mats)]*len(t.data.polygons)); bpy.context.view_layer.objects.active=t; o.data.materials.append(JUN); bpy.ops.object.join()
    class R_:
        def done(s): return t
    return R_(),3
def mosaico(onda):
    n=62; s=3/n; rg=random.Random(4); J=[[(rg.uniform(-.24,.24)*s,rg.uniform(-.24,.24)*s) for _ in range(n)] for _ in range(n)]; Z=[[(rg.uniform(-.0022,.0008),rg.random()) for _ in range(n)] for _ in range(n)]; P=[]
    pt=lambda i,j:(i*s+J[j%n][i%n][0],j*s+J[j%n][i%n][1])
    for j in range(-1,n+1):
        for i in range(-1,n+1):
            q=[pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1)]; cx=sum(a[0] for a in q)/4; cy=sum(a[1] for a in q)/4; q=[(cx+(a-cx)*.93,cy+(b-cy)*.93) for a,b in q]; z,sd=Z[j%n][i%n]
            blk=onda and math.cos(2*math.pi*cy/1.5+1.75*math.sin(2*math.pi*cx/1.5))>.12; P.append((q,z,sd,1 if blk else 0))
    return pedras(P,[CAL,BAS])
def mk_calcada_portuguesa(): return mosaico(False)
def mk_calcada_ondas(): return mosaico(True)
def mk_calcada_ladrilho():
    rg=random.Random(8); P=[]; q=.2; T=[[rg.random() for _ in range(15)] for _ in range(15)]; Z=[[rg.uniform(-.0012,.0) for _ in range(15)] for _ in range(15)]
    for j in range(-1,16):
        for i in range(-1,16):
            sd,z=T[j%15][i%15],Z[j%15][i%15]; x,y=i*q,j*q; r=lambda a,b,c,d:[(a,b),(c,b),(c,d),(a,d)]
            P.append((r(x+.0015,y+.0015,x+q-.0015,y+q-.0015),z-.0055,sd,0))
            for a in range(3):
                for b in range(3): u,v=x+.007+a*.0633,y+.007+b*.0633; P.append((r(u,v,u+.0595,v+.0595),z,sd,0))
    return pedras(P,[PAV,BAS])
def mk_calcada_placas():
    b=Build('a',[CIM,JUN]); b.board(-1,-1,4,4,-.03,-.012,0,mat=1,seed=.3)
    for i in range(4):
        for j in range(4): b.board(i*.75+.004,j*.75+.004,(i+1)*.75-.004,(j+1)*.75-.004,-.03,random.uniform(-.0025,.0005),.005,'x' if (i+j)%2 else 'y')
    return b,3
def mk_calcada_intertravado():
    P=[]; L_,w=.1875,.09375; seeds={}
    for k in range(-60,90):
        for n in range(-22,23):
            x,y=k*w+n*L_,k*w-n*L_
            for o,(x0,y0,x1,y1) in (('x',(x,y,x+L_,y+w)),('y',(x-w,y,x,y+L_))):
                if not visible(x0,y0,x1,y1): continue
                s=seeds.setdefault((o,round((x0+.001)%3,2),round((y0+.001)%3,2)),(random.random(),random.uniform(-.0022,.0004))); g=.002; P.append(([(x0+g,y0+g),(x1-g,y0+g),(x1-g,y1-g),(x0+g,y1-g)],s[1],s[0],0))
    return pedras(P,[PAV,BAS],inset=.006)
def mk_calcada_pedra():
    b=Build('a',[PED,JUN]); b.board(-1,-1,4,4,-.03,-.013,0,mat=1,seed=.3); hs=[.22,.28,.24,.3,.2,.26,.25,.3,.23,.27,.22,.23]; y=0
    for h in hs:
        cuts=[]; x=random.uniform(0,.4); x0=x
        while x<x0+3-.3: cuts.append(x); x+=random.uniform(.28,.62)
        cuts.append(x0+3)
        for a,c in zip(cuts,cuts[1:]):
            sd=random.random(); z=random.uniform(-.004,.001); t=random.uniform(-.004,.004)
            for k in (-3,0): b.board(a+k+.006,y+.006,c+k-.006,y+h-.006,-.03,z,.008,seed=sd,tilt=t)
        y+=h
    return b,3

def portoes():
    exec(textwrap.dedent(con2.split('def cercas():\n')[1].split('    # 16 piquete')[0]),globals()); random.seed(21); W=1.36
    def barra(g,x0,y0,x1,y1,w,t,z=0): # travessa inclinada
        a=math.atan2(y1-y0,x1-x0); l=math.hypot(x1-x0,y1-y0); hull(g,[(0,-w/2),(l,-w/2),(l,w/2),(0,w/2)],t,Matrix.Translation((x0,y0,z))@Matrix.Rotation(a,4,'Z'),'x')
    g=new('portao16')
    for y in (.20,.60): box(g,0,y,W,y+.075,-.022,.034,'x')
    barra(g,.06,.28,W-.06,.60,.07,.030,-.024)
    for i in range(8):
        x=(i+.5)*W/8; h=.80+.07*math.sin((i+.5)/8*math.pi); hull(g,[(-.046,.06),(.046,.06),(.046,h-.07),(0,h),(-.046,h-.07)],.022,Matrix.Translation((x,0,.007)))
    box(g,W-.10,.585,W-.02,.625,.028,.02)
    g=new('portao17')
    for x in (0,W-.085): box(g,x,.10,x+.085,1.16,0,.05)
    for y in (.20,.44,.68,.92,): box(g,.02,y,W-.02,y+.085,0,.034,'x')
    box(g,0,1.09,W,1.17,0,.05,'x'); barra(g,.07,.22,W-.07,1.08,.075,.024,.028); box(g,W-.16,.80,W+.03,.835,.034,.022)
    g=new('portao18'); arc=lambda x:1.34+.20*math.sin(x/W*math.pi)
    box(g,0,.06,.036,arc(.02),0,.036); box(g,W-.036,.06,W,arc(.02),0,.036)
    for y in (.08,.62,.80,1.20): box(g,0,y,W,y+.024,0,.030,'x')
    tube(g,[V((W*k/16,arc(W*k/16),0)) for k in range(17)],.014,6)
    for i in range(10):
        x=(i+.5)*W/10; t=arc(x); box(g,x-.008,.08,x+.008,t,0,.016); tube(g,[V((x,t,0)),V((x,t+.04,0)),V((x,t+.14,0))],[.010,.023,.0015],6,cap=False)
        if i<9: tube(g,[V((x+W/20+.050*math.cos(k/12*6.2832),.722+.050*math.sin(k/12*6.2832),0)) for k in range(13)],.0055,4,cap=False)
    box(g,W-.15,.94,W-.02,1.06,0,.045); tube(g,[V((W-.11,1.0,-.055)),V((W-.11,1.0,.055))],.012,8); box(g,W-.17,.992,W-.10,1.008,.055,.014); box(g,W-.17,.992,W-.10,1.008,-.055,.014)
    g=new('portao19')
    for x in (0,W*.5-.035,W-.07): box(g,x,.12,x+.07,1.14,0,.045)
    box(g,0,1.08,W,1.15,0,.05,'x'); box(g,0,.14,W,.21,0,.05,'x'); barra(g,.05,.22,W-.05,1.06,.06,.022,.03)
    g=new('portaoarame19')
    for y in (.38,.62,.86): tube(g,[V((0,y,.026)),V((W*.25,y-.012,.026)),V((W*.5,y,.026)),V((W*.75,y-.012,.026)),V((W,y,.026))],.0032,4,cap=False)
    # garagem: modulos em unidades do jogo (x e y de 0 a 1 esticam; z e real)
    def solto(n): G[n]={'p':[],'n':[],'t':[]}; return G[n]
    def quad4(g,q,uv=None):
        q=[Vector(v) for v in q]; n=(q[1]-q[0]).cross(q[2]-q[0]).normalized(); uv=uv or [(v.x*.25,v.y*.09) for v in q]
        for i in (0,1,2,0,2,3): g['p']+=tuple(q[i]); g['n']+=tuple(n); g['t']+=uv[i]
    def caixa(g,x0,y0,x1,y1,z0,z1):
        quad4(g,[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]); quad4(g,[(x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)])
        quad4(g,[(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)]); quad4(g,[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)]); quad4(g,[(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)]); quad4(g,[(x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1)])
    g=solto('garagem1'); caixa(g,0,.012,1,.988,-.012,.012)
    for s in (1,-1): # quadro prensado
        o,i=.012,.020; A=[(.07,.16),(.93,.16),(.93,.84),(.07,.84)]; I=[(.12,.27),(.88,.27),(.88,.73),(.12,.73)]
        if s<0: A=[(1-x,y) for x,y in A]; I=[(1-x,y) for x,y in I]
        quad4(g,[(*p,s*i) for p in I])
        for k in range(4): j=(k+1)%4; quad4(g,[(*A[k],s*o),(*A[j],s*o),(*I[j],s*i),(*I[k],s*i)])
    g=solto('garagem2'); n=8; f=lambda t:.009*math.sin(t*math.pi)**.6 if 0<t<1 else 0
    for k in range(n):
        a,b=k/n,(k+1)/n
        for s in (1,-1):
            q=[(0,a,s*(f(a)+.002)),(1,a,s*(f(a)+.002)),(1,b,s*(f(b)+.002)),(0,b,s*(f(b)+.002))]; quad4(g,q if s>0 else [q[1],q[0],q[3],q[2]])
    g=solto('garagem3'); caixa(g,0,0,1,1,-.006,.006)
    for y0,y1 in ((.03,.47),(.53,.97)): 
        v=random.random(); caixa(g,0,y0,1,y1,.006,.017); caixa(g,0,y0,1,y1,-.017,-.006)
    json.dump({k:{a:[round(x,4) for x in v] for a,v in g.items()} for k,g in G.items()},open(os.path.join(D,'portoes.json'),'w'),separators=(',',':')); print('PRONTO portoes',flush=True)
for n in sys.argv[sys.argv.index('--')+1:]:
    if n=='portoes': portoes(); continue
    random.seed(sum(map(ord,n))); b,h=globals()['mk_'+n.replace('-','_')](); o=b.done(); bake(o,3,h,1024,1024,n,.8); o.location.z=-9; print('PRONTO',n,flush=True)
print('FIM',flush=True)
