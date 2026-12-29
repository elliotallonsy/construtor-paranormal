
# Conjunto 2: pintura lisa (parede e piso), madeira moderna, grama e cercas. Uso: blender -b --python fazer_conjunto2.py -- nome nome...
import os, sys
D=os.path.dirname(os.path.abspath(__file__))
aca=open(os.path.join(D,'fazer_acabamentos.py'),encoding='utf-8').read()
exec(aca.split('for n in sys.argv')[0].replace("56 if kind=='AO'","40 if kind=='AO'"))
w2='def wood2('+src.split('def wood(')[1].split('def flat(')[0]
for a,b in (("math_('MULTIPLY',seed,.75),.6)","math_('MULTIPLY',seed,.26),.87)"),("c=mix(.75,c,ramp(noise(3.0","c=mix(.10,c,ramp(noise(3.0"),("math_('MULTIPLY',scr,.35)","math_('MULTIPLY',scr,.0)"),("wear=math_('MULTIPLY',edge,","wear=math_('MULTIPLY',math_('MULTIPLY',edge,.08),"),("default_value=.55; bu","default_value=.13; bu")):
    assert w2.count(a)==1,a; w2=w2.replace(a,b)
exec(w2)
MOD=wood2('Madeira moderna',(.185,.122,.071),(.245,.166,.100),(.300,.210,.131),(.32,.23,.15))
FENDA=flat('Fenda fina',(.030,.020,.013),1)

def pintura(name,floor):
    m=bpy.data.materials.new(name); m.use_nodes=True; T=m.node_tree; N=T.nodes; L=T.links; B=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    P=N.new('ShaderNodeAttribute'); P.attribute_name='wp'; sp=N.new('ShaderNodeSeparateXYZ'); L.new(P.outputs['Vector'],sp.inputs[0])
    def M(op,a,b=None):
        n=N.new('ShaderNodeMath'); n.operation=op
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: L.new(v,n.inputs[i])
        return n.outputs[0]
    H=3.0 if floor else None
    ax=M('MULTIPLY',sp.outputs[0],2*math.pi/3); ay=M('MULTIPLY',sp.outputs[1],2*math.pi/3)
    cx,sx,cy,sy=M('COSINE',ax),M('SINE',ax),M('COSINE',ay),M('SINE',ay)
    def noise(f,det=4,r=.55,of=0,stretch=1): # ruido que emenda sem costura: em x na parede, em x e y no piso
        R=3*f/(2*math.pi); c=N.new('ShaderNodeCombineXYZ'); L.new(M('MULTIPLY',cx,R),c.inputs[0]); L.new(M('MULTIPLY',sx,R),c.inputs[1])
        n=N.new('ShaderNodeTexNoise'); n.noise_dimensions='4D'; n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=r
        if floor: L.new(M('MULTIPLY',cy,R),c.inputs[2]); L.new(M('ADD',M('MULTIPLY',sy,R),of),n.inputs['W'])
        else: L.new(M('MULTIPLY',sp.outputs[1],f*stretch),c.inputs[2]); n.inputs['W'].default_value=of
        L.new(c.outputs[0],n.inputs['Vector']); return n.outputs[0]
    def ramp(f,a,b,ca,cb):
        c3=lambda c:(*c,1) if isinstance(c,tuple) else (c,c,c,1)
        r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=a; e[1].position=b; e[0].color=c3(ca); e[1].color=c3(cb); L.new(f,r.inputs[0]); return r.outputs[0]
    def mul(a,b,f=1):
        n=N.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type='MULTIPLY'; n.inputs[0].default_value=f; L.new(a,n.inputs[6]); L.new(b,n.inputs[7]); return n.outputs[2]
    if floor: # cimento liso pintado: nuvens largas, marcas de desempenadeira e uso
        c=ramp(noise(.9,6,.6),.30,.70,(.40,.395,.385),(.56,.555,.545)); c=mul(c,ramp(noise(3.5,5,.6,7),.34,.66,.86,1.0)); c=mul(c,ramp(noise(26,3,.5,3),.32,.42,.82,1.0),.7)
        h=M('ADD',M('MULTIPLY',noise(2.2,4,.5,11),.7),M('MULTIPLY',noise(30,3,.5,5),.12)); st,di,ro=.22,.006,.36
    else: # tinta de rolo sobre reboco: casca de laranja fina, ondulacao, encardido de leve
        c=ramp(noise(1.1,5,.55),.30,.70,(.545,.54,.525),(.62,.615,.60)); c=mul(c,ramp(noise(5,5,.6,4),.30,.62,.93,1.0)); c=mul(c,ramp(noise(6,4,.55,9,.10),.36,.56,.92,1.0),.8)
        g=ramp(M('ADD',sp.outputs[1],M('ADD',M('MULTIPLY',noise(2.2,6,.65,2),.50),.95)),0.0,.62,.84,1.0) # pe da parede mais sujo
        c=mul(c,g); h=M('ADD',M('MULTIPLY',noise(150,2,.5,1),.30),M('MULTIPLY',noise(1.8,4,.5,6),1.1)); st,di,ro=.30,.004,.62
    L.new(c,B.inputs['Base Color']); L.new(M('ADD',M('MULTIPLY',noise(9,4,.6,8),.22),ro),B.inputs['Roughness'])
    bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=st; bu.inputs['Distance'].default_value=di; L.new(h,bu.inputs['Height']); L.new(bu.outputs[0],B.inputs['Normal']); return m
def lisa(h,mt):
    b=Build('a',[mt]); b.board(0,0,3,h,-.03,0,0); return b,h
def mk_parede_lisa(): return lisa(2.4,pintura('Tinta parede',False))
def mk_piso_liso(): return lisa(3,pintura('Tinta piso',True))
def fundo(): b=Build('a',[MOD,FENDA]); b.board(-1,-1,4,4,-.03,-.006,0,mat=1); return b
def tabuas(b,rows,w,gap,al,cmin,cmax):
    last=0
    for i in range(rows):
        while True:
            x=random.uniform(0,3)
            if .4<abs(x-last)<2.6: break
        last=x; cut=random.uniform(cmin,cmax)
        for a,l in ((x,cut),(x+cut,3-cut)):
            sd=random.random()
            for k in (-6,-3,0):
                if a+k>3.1 or a+k+l<-.1: continue
                b.board(a+k+gap,i*w+gap,a+k+l-gap,(i+1)*w-gap,-.02,0,.0015,seed=sd)
def mk_moderna_corrida(): b=fundo(); tabuas(b,20,.15,.001,'x',1.1,1.9); return b,3
def mk_moderna_larga(): b=fundo(); tabuas(b,12,.25,.0014,'x',1.2,1.8); return b,3
def mk_moderna_tabuas(): b=fundo(); tabuas(b,8,.3,.002,'x',1.2,1.8); return b,2.4
def troca(fn):
    global FLOOR,GAP
    FLOOR,GAP=MOD,FENDA; return fn()
def mk_moderna_espinha(): return troca(mk_piso_espinha)
def mk_moderna_taco(): return troca(mk_piso_taco)
def mk_moderna_painel():
    b=fundo()
    for i in range(4):
        for y0,y1 in ((0,1.6),(1.6,2.4)): b.board(i*.75+.0025,y0+.0025,(i+1)*.75-.0025,y1-.0025,-.02,0,.0015,'y')
    return b,2.4
def mk_moderna_ripado():
    b=Build('a',[MOD,flat('Fundo ripado',(.022,.017,.014),.9)]); b.board(-1,-1,4,4,-.05,-.022,0,mat=1)
    for i in range(40): b.board(i*.075+.012,-.02,(i+1)*.075-.012,2.42,-.04,0,.003,'y')
    return b,2.4
def mk_moderna_moldura():
    b=Build('a',[MOD])
    for i in range(4): b.board(-.001,i*.2,3.001,(i+1)*.2,-.03,0,0,seed=[.35,.55,.2,.8][i])
    return b,.8
def mk_grama():
    m=bpy.data.materials.new('Grama'); m.use_nodes=True; T=m.node_tree; N=T.nodes; L=T.links; B=next(n for n in N if n.type=='BSDF_PRINCIPLED'); B.inputs['Roughness'].default_value=.75
    P=N.new('ShaderNodeAttribute'); P.attribute_name='wp'; s=N.new('ShaderNodeSeparateXYZ'); L.new(P.outputs['Vector'],s.inputs[0])
    r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].color=(.020,.030,.008,1); e[1].color=(.105,.150,.040,1); L.new(s.outputs[0],r.inputs[0])
    q=N.new('ShaderNodeValToRGB'); e=q.color_ramp.elements; e[0].color=(.70,.80,.75,1); e[1].color=(1.35,1.12,.75,1); L.new(s.outputs[1],q.inputs[0])
    x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; L.new(r.outputs[0],x.inputs[6]); L.new(q.outputs[0],x.inputs[7]); L.new(x.outputs[2],B.inputs['Base Color'])
    rg=np.random.default_rng(5); n=52000; bx,by=rg.random(n)*3,rg.random(n)*3; an=rg.random(n)*6.283; le=rg.uniform(.045,.13,n); wi=rg.uniform(.003,.0062,n); top=rg.uniform(-.014,.0,n); sd=rg.random(n)
    V=[];F=[];A=[]
    for i in range(n):
        dx,dy=math.cos(an[i]),math.sin(an[i]); px,py=-dy*wi[i],dx*wi[i]
        for ox in (-3,0,3):
            for oy in (-3,0,3):
                x0,y0=bx[i]+ox,by[i]+oy
                if not(-.14<x0<3.14 and -.14<y0<3.14): continue
                k=len(V); l=le[i]; V+=[(x0-px,y0-py,-.034),(x0+px,y0+py,-.034),(x0+dx*l*.55+px*.8,y0+dy*l*.55+py*.8,top[i]-.006),(x0+dx*l*.55-px*.8,y0+dy*l*.55-py*.8,top[i]-.006),(x0+dx*l,y0+dy*l,top[i])]
                F+=[(k,k+1,k+2,k+3),(k+3,k+2,k+4)]; A+=[(0,sd[i],0)]*2+[(.6,sd[i],0)]*2+[(1,sd[i],0)]
    me=bpy.data.meshes.new('g'); me.from_pydata(V,[],F); at=me.attributes.new('wp','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',np.array(A,dtype=np.float32).ravel()); me.materials.append(m)
    g=bpy.data.objects.new('Grama',me); sc.collection.objects.link(g)
    b=Build('a',[flat('Terra',(.045,.032,.020),1)]); b.board(-1,-1,4,4,-.06,-.035,0); t=b.done()
    for o in sc.objects: o.select_set(False)
    g.select_set(True); t.select_set(True); bpy.context.view_layer.objects.active=t; bpy.ops.object.join()
    class R_: 
        def done(s): return t
    return R_(),3

def cercas():
    G={}; random.seed(9)
    def new(n): G[n]={'p':[],'n':[],'t':[]}; return G[n]
    def tri(g,a,b,c,uv,n=None):
        n=n or (b-a).cross(c-a).normalized()
        for p,t in zip((a,b,c),uv): g['p']+=[x/1.5 for x in p]; g['n']+=tuple(n); g['t']+=t
    def hull(g,pts2,t,mat,along='y'): # contorno (x,y) extrudado em z, t = espessura
        n=len(pts2); so=random.random(); st=random.randrange(4)*.25+.03; ys=[p[1] for p in pts2]; xs=[p[0] for p in pts2]
        def uv(p): 
            l,w=(p[1],p[0]) if along=='y' else (p[0],p[1]); return (l/3+so,st+min(.19,abs(w-(min(xs) if along=='y' else min(ys)))/.8))
        F=[mat@Vector((x,y,t/2)) for x,y in pts2]; K=[mat@Vector((x,y,-t/2)) for x,y in pts2]; u=[uv(p) for p in pts2]
        for i in range(1,n-1): tri(g,F[0],F[i],F[i+1],(u[0],u[i],u[i+1])); tri(g,K[0],K[i+1],K[i],(u[0],u[i+1],u[i]))
        for i in range(n):
            j=(i+1)%n; a,b=u[i],u[j]; o=(0,.02); tri(g,F[i],K[i],K[j],(a,(a[0],a[1]+.02),(b[0],b[1]+.02))); tri(g,F[i],K[j],F[j],(a,(b[0],b[1]+.02),b))
    I=Matrix()
    def box(g,x0,y0,x1,y1,z,t,along='y',rot=0): hull(g,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],t,Matrix.Translation((0,0,z)),along)
    def tube(g,path,rad,seg=7,smooth=True,cap=True): # tronco ou arame ao longo de pontos
        so=random.random(); st=random.randrange(4)*.25+.03; R=[]; run=0; U=[]
        for i,p in enumerate(path):
            d=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized(); a=d.cross(Vector((0,0,1)) if abs(d.z)<.9 else Vector((1,0,0))).normalized(); b=d.cross(a); r=rad[i] if isinstance(rad,list) else rad
            if i: run+=(p-path[i-1]).length
            R.append([(p+(a*math.cos(k/seg*6.2832)+b*math.sin(k/seg*6.2832))*r,a*math.cos(k/seg*6.2832)+b*math.sin(k/seg*6.2832)) for k in range(seg)]); U.append(run/3+so)
        for i in range(len(R)-1):
            for k in range(seg):
                j=(k+1)%seg; q=[R[i][k],R[i][j],R[i+1][j],R[i+1][k]]; v=[(U[i],st+k/seg*.18),(U[i],st+(k+1)/seg*.18),(U[i+1],st+(k+1)/seg*.18),(U[i+1],st+k/seg*.18)]
                for t in ((0,1,2),(0,2,3)):
                    a,b,c=[q[x][0] for x in t]; nn=sum((q[x][1] for x in t),Vector()); o=t if (b-a).cross(c-a).dot(nn)>0 else (t[0],t[2],t[1])
                    for x in o: g['p']+=[w/1.5 for w in q[x][0]]; g['n']+=tuple(q[x][1]); g['t']+=v[x]
        if cap:
            for ring,s in ((R[0],-1),(R[-1],1)):
                c=sum((x[0] for x in ring),Vector())/seg; d=(path[-1]-path[-2]) if s>0 else (path[0]-path[1])
                for k in range(seg):
                    a,b=ring[k][0],ring[(k+1)%seg][0]; tri(g,*((c,a,b) if (a-c).cross(b-c).dot(d)>0 else (c,b,a)),((so,st+.05),(so+.02,st+.02),(so+.02,st+.08)))
    V=Vector
    # 16 piquete
    g=new('cerca16'); 
    for y in (.24,.62): box(g,0,y,1.5,y+.075,-.022,.034,'x')
    for i in range(9):
        x=(i+.5)*1.5/9; h=.86+random.uniform(-.012,.012); w=.044; r=Matrix.Translation((x,0,.007))@Matrix.Rotation(random.uniform(-.014,.014),4,'Z')
        hull(g,[(-w,.05),(w,.05),(w,h-.07),(0,h),(-w,h-.07)],.022,r)
    g=new('mourao16'); box(g,-.05,0,.05,.96,-.022,.1); hull(g,[(-.066,.96),(.066,.96),(.066,.985),(0,1.04),(-.066,.985)],.132,Matrix.Translation((0,0,-.022)))
    # 17 rustica de toras
    g=new('cerca17')
    for y,r in ((.28,.036),(.62,.040),(.95,.034)):
        a,b=random.uniform(-.02,.02),random.uniform(-.02,.02); tube(g,[V((-.09,y+a,0)),V((.4,y+a*.3+random.uniform(-.02,.02),random.uniform(-.012,.012))),V((.95,y+b*.3+random.uniform(-.02,.02),random.uniform(-.012,.012))),V((1.59,y+b,0))],[r*.9,r*1.08,r,r*.86])
    g=new('mourao17'); tube(g,[V((0,0,0)),V((.006,.4,.004)),V((-.004,.85,0)),V((.004,1.18,.004)),V((.006,1.21,.004))],[.082,.074,.070,.068,.045],9)
    # 18 grade de ferro
    g=new('cerca18')
    for y in (.12,1.24,1.40): box(g,0,y,1.5,y+.022,0,.034,'x')
    for i in range(12):
        x=(i+.5)*.125; box(g,x-.0085,.05,x+.0085,1.50,0,.017); tube(g,[V((x,1.49,0)),V((x,1.53,0)),V((x,1.64,0))],[.010,.024,.0015],6,cap=False)
        if i<11: tube(g,[V((x+.0625+.048*math.cos(k/12*6.2832),1.331+.048*math.sin(k/12*6.2832),0)) for k in range(13)],.0055,4,cap=False)
    g=new('mourao18'); box(g,-.032,0,.032,1.62,0,.064); box(g,-.046,1.62,.046,1.645,0,.092); box(g,-.05,0,.05,.05,0,.1)
    for a in range(8):
        for e in range(5):
            P=lambda a,e:(lambda t,f:V((.042*math.sin(f)*math.cos(t),1.685+.042*math.cos(f),.042*math.sin(f)*math.sin(t))))(a/8*6.2832,e/5*3.1416)
            q=[P(a,e),P(a+1,e),P(a+1,e+1),P(a,e+1)]
            for t in ((0,1,2),(0,2,3)):
                x,y,z=[q[k] for k in t]; n=(y-x).cross(z-x)
                if n.length<1e-9: continue
                c=(x+y+z)/3-V((0,1.685,0)); tri(g,*((x,y,z) if n.dot(c)>0 else (x,z,y)),((0,0),)*3)
    # 19 arame farpado
    g=new('mourao19'); tube(g,[V((0,0,0)),V((.008,.5,0)),V((-.006,1.0,.006)),V((.004,1.26,0)),V((.004,1.28,0))],[.062,.056,.054,.050,.032],7)
    g=new('arame19')
    for y in (.30,.58,.86,1.12):
        s=random.uniform(.010,.028); f=lambda x:V((x,y-s*math.sin(x/1.5*math.pi),.052)); tube(g,[f(k*.15) for k in range(11)],.0032,4,cap=False)
        for k in range(9):
            x=.09+k*.165; p=f(x); a=random.uniform(0,3.1)
            for da in (0,1.57): d=V((.25,math.cos(a+da),math.sin(a+da))).normalized()*.022; tube(g,[p-d,p+d],.0024,3,cap=False)
    json.dump({k:{a:[round(x,4) for x in v] for a,v in g.items()} for k,g in G.items()},open(os.path.join(D,'cercas.json'),'w'),separators=(',',':'))
    print('PRONTO cercas',{k:len(g['p'])//9 for k,g in G.items()},flush=True)
from mathutils import Matrix
for n in sys.argv[sys.argv.index('--')+1:]:
    if n=='cercas': cercas(); continue
    random.seed(sum(map(ord,n))); b,h=globals()['mk_'+n.replace('-','_')](); o=b.done(); bake(o,3,h,1024,256 if h<1 else 1024,n,.16 if n=='grama' else .9); o.location.z=-9; print('PRONTO',n,flush=True)
print('FIM',flush=True)
