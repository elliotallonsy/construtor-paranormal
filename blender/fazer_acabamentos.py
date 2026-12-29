
# Acabamentos: concreto (piso e parede), tijolo e padroes de madeira. Uso: blender -b --python fazer_acabamentos.py -- nome nome...
import os, sys
D=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(D,'fazer_madeira.py'),encoding='utf-8').read()
exec(src.split('# ---------- piso')[0].replace('c=mix(.75,c,ramp(noise(3.0','c=mix(STAIN,c,ramp(noise(3.0').replace("wear=math_('MULTIPLY',edge,","wear=math_('MULTIPLY',math_('MULTIPLY',edge,WEAR),").replace('FLOOR=wood','STAIN,WEAR=.75,1.0\nFLOOR=wood'))
exec(('def plane('+src.split('def plane(')[1].split('bake(floor')[0]).replace("96 if kind=='AO'","56 if kind=='AO'"))
RUSTICA=wood('Rustica',(.011,.006,.004),(.050,.027,.0165),(.115,.066,.042),(.22,.15,.10))

def surface(name,build,rough,bump,dist):
    m=bpy.data.materials.new(name); m.use_nodes=True; T=m.node_tree; N=T.nodes; L=T.links; B=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    P=N.new('ShaderNodeAttribute'); P.attribute_name='wp'; S_=N.new('ShaderNodeAttribute'); S_.attribute_name='seed'
    of=N.new('ShaderNodeVectorMath'); of.operation='SCALE'; of.inputs[0].default_value=(91.7,47.3,23.1); L.new(S_.outputs['Fac'],of.inputs['Scale'])
    class K: pass
    k=K()
    def co(sx,sy,sz=None):
        v=N.new('ShaderNodeVectorMath'); v.operation='MULTIPLY'; L.new(P.outputs['Vector'],v.inputs[0]); v.inputs[1].default_value=(sx,sy,sx if sz is None else sz)
        a=N.new('ShaderNodeVectorMath'); a.operation='ADD'; L.new(v.outputs[0],a.inputs[0]); L.new(of.outputs[0],a.inputs[1]); return a.outputs[0]
    def noise(sx,sy=None,det=5,r=.6,d=0):
        n=N.new('ShaderNodeTexNoise'); L.new(co(sx,sy or sx),n.inputs['Vector']); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=r; n.inputs['Distortion'].default_value=d; return n.outputs[0]
    def ramp(f,a,b,ca,cb):
        c3=lambda c:(*c,1) if isinstance(c,tuple) else (c,c,c,1)
        r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=a; e[1].position=b; e[0].color=c3(ca); e[1].color=c3(cb); L.new(f,r.inputs[0]); return r.outputs[0]
    def mix(a,b,f=1,mode='MULTIPLY'):
        n=N.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type=mode
        for i,v in ((0,f),(6,a),(7,b)):
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            elif isinstance(v,tuple): n.inputs[i].default_value=(*v,1)
            else: L.new(v,n.inputs[i])
        return n.outputs[2]
    def m_(op,a,b):
        n=N.new('ShaderNodeMath'); n.operation=op
        for i,v in enumerate((a,b)):
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: L.new(v,n.inputs[i])
        return n.outputs[0]
    def crack(sc_):
        w=N.new('ShaderNodeVectorMath'); w.operation='ADD'; L.new(co(sc_,sc_),w.inputs[0]); nz=N.new('ShaderNodeTexNoise'); L.new(co(4,4),nz.inputs['Vector']); nz.inputs['Scale'].default_value=1; nz.inputs['Detail'].default_value=5
        s=N.new('ShaderNodeVectorMath'); s.operation='SCALE'; L.new(nz.outputs[1],s.inputs[0]); s.inputs['Scale'].default_value=.55; L.new(s.outputs[0],w.inputs[1])
        v=N.new('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=1; L.new(w.outputs[0],v.inputs['Vector']); return v.outputs['Distance']
    k.noise,k.ramp,k.mix,k.m,k.crack,k.seed=noise,ramp,mix,m_,crack,S_.outputs['Fac']
    c,h=build(k); L.new(c,B.inputs['Base Color']); L.new(m_('ADD',m_('MULTIPLY',noise(30),.25),rough),B.inputs['Roughness'])
    bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=bump; bu.inputs['Distance'].default_value=dist; L.new(h,bu.inputs['Height']); L.new(bu.outputs[0],B.inputs['Normal']); return m
def concreto(wall):
    def f(k):
        c=k.ramp(k.noise(1.6,det=7),.30,.70,(.150,.146,.138),(.300,.294,.282))
        c=k.mix(c,k.ramp(k.noise(9,det=6),.35,.65,.72,1.0)); c=k.mix(c,k.ramp(k.noise(90,det=2),.30,.70,.82,1.08))
        pits=k.ramp(k.noise(48,det=1,r=.4),.70,.75,1.0,0.0); c=k.mix(c,k.ramp(k.noise(48,det=1,r=.4),.70,.75,1.0,.42))
        if wall: c=k.mix(c,k.ramp(k.noise(11,.9,det=4),.42,.62,.62,1.0),.8)
        line=k.ramp(k.crack(1.15),.004,.012,0.0,1.0); gate=k.ramp(k.noise(1.4,det=3),.50,.56,0.0,1.0)
        cr=k.mix(1.0*1,line,gate,'MIX') if False else k.m('MAXIMUM',line,k.m('SUBTRACT',1.0,gate))
        dark=k.m('ADD',k.m('MULTIPLY',cr,.72),.28); c=k.mix(c,dark)
        return c,k.m('ADD',k.m('ADD',k.m('MULTIPLY',pits,.6),k.m('MULTIPLY',k.noise(26,det=6),.35)),k.m('MULTIPLY',cr,.7))
    return f
def tijolo(k):
    c=k.ramp(k.noise(16,det=6),.32,.68,(.105,.033,.021),(.245,.085,.050))
    t=k.m('ADD',k.m('MULTIPLY',k.seed,.95),.50); c=k.mix(c,k.ramp(t,0.0,1.0,0.0,1.0))
    c=k.mix(c,(.30,.26,.23),k.m('MULTIPLY',k.ramp(k.noise(7,det=5),.58,.74,0.0,1.0),.45),'MIX')
    return k.mix(c,k.ramp(k.noise(75,det=2),.30,.42,.55,1.0)),k.noise(42,det=7,r=.7)
def massa(k): return k.mix(k.ramp(k.noise(40,det=5),.3,.7,(.130,.120,.106),(.235,.222,.200)),k.ramp(k.noise(140,det=2),.3,.6,.7,1.0)),k.noise(80,det=6,r=.7)
random.seed(77)
W3=3.0
def wrap(fn):
    for ox in (-3,0,3):
        for oy in (-3,0,3): fn(ox,oy)
def visible(x0,y0,x1,y1): return x1>-.12 and x0<3.12 and y1>-.12 and y0<3.12
def mk_piso_concreto():
    b=Build('a',[surface('Concreto piso',concreto(False),.52,.5,.004),GAP]); b.board(-1,-1,4,4,-.03,-.014,0,mat=1)
    for i in range(2):
        for j in range(2): b.board(i*1.5+.004,j*1.5+.004,i*1.5+1.496,j*1.5+1.496,-.03,0,.004)
    return b,3
def mk_parede_concreto():
    b=Build('a',[surface('Concreto parede',concreto(True),.55,.5,.004),GAP]); b.board(-1,-1,4,4,-.03,-.012,0,mat=1)
    for i in range(2):
        for j in range(2):
            x,y=i*1.5,j*1.2; b.board(x+.003,y+.003,x+1.497,y+1.197,-.03,random.uniform(-.002,.001),.003)
            for px in (.3,1.2):
                for py in (.27,.93): b.board(x+px-.015,y+py-.015,x+px+.015,y+py+.015,-.01,.0012,.0135,mat=1)
    return b,2.4
rects=[]
def mk_tijolo():
    b=Build('a',[surface('Tijolo',tijolo,.62,.75,.006),surface('Massa',massa,.7,.8,.005)]); b.board(-1,-1,4,4,-.03,-.0085,0,mat=1,seed=.3)
    for r in range(30):
        for i in range(12):
            x=i*.25+(.125 if r%2 else 0); y=r*.08; sd=random.random(); z=random.uniform(-.0025,.0015); t=random.uniform(-.008,.008); e=[random.uniform(-.0015,.0015) for _ in range(4)]
            for k in (0,-3):
                if x+k+.25<-.02: continue
                q=(x+k+.0055+e[0],y+.0055+e[1],x+k+.2445+e[2],y+.0745+e[3]); b.board(*q,-.03,z,.004,seed=sd,tilt=t); rects.append(q)
    return b,2.4
def mk_piso_espinha():
    b=Build('a',[FLOOR,GAP]); b.board(-1,-1,4,4,-.03,-.010,0,mat=1); L_,w=.5,.1; seeds={}
    for k in range(-60,90):
        for n in range(-9,10):
            x,y=k*w+n*L_,k*w-n*L_
            for o,(x0,y0,x1,y1) in (('x',(x,y,x+L_,y+w)),('y',(x-w,y,x,y+L_))):
                if not visible(x0,y0,x1,y1): continue
                key=(o,round((x0+.001)%3,2),round((y0+.001)%3,2)); s=seeds.setdefault(key,(random.random(),random.uniform(-.0012,.0008)))
                b.board(x0+.0015,y0+.0015,x1-.0015,y1-.0015,-.02,s[1],.0025,o,seed=s[0])
    return b,3
def mk_piso_taco():
    b=Build('a',[FLOOR,GAP]); b.board(-1,-1,4,4,-.03,-.010,0,mat=1); q=.375; w=q/5
    for i in range(8):
        for j in range(8):
            for s in range(5):
                z=random.uniform(-.0012,.0008)
                if (i+j)%2: b.board(i*q+.0015,j*q+s*w+.0012,(i+1)*q-.0015,j*q+(s+1)*w-.0012,-.02,z,.002)
                else: b.board(i*q+s*w+.0012,j*q+.0015,i*q+(s+1)*w-.0012,(j+1)*q-.0015,-.02,z,.002,'y')
    return b,3
def nails(b,x0,x1,ys):
    for nx in (x0,x1):
        for ny in ys:
            if -.02<nx<3.02: b.board(nx-.006,ny-.006,nx+.006,ny+.006,-.01,.0035,.002,mat=2)
def mk_piso_larga():
    b=Build('a',[RUSTICA,GAP,NAIL]); b.board(-1,-1,4,4,-.035,-.018,0,mat=1); last=0
    for i in range(12):
        while True:
            x=random.uniform(0,3)
            if .4<abs(x-last)<2.6: break
        last=x; sd=random.random(); z=random.uniform(-.003,.001); t=random.uniform(-.0008,.0008)
        for k in (-3,0): 
            b.board(x+k+.003,i*.25+.005,x+k+2.997,(i+1)*.25-.005,-.03,z,.006,seed=sd,tilt=t); nails(b,x+k+.04,x+k+2.96,(i*.25+.06,i*.25+.19))
    return b,3
def mk_parede_ripas():
    b=Build('a',[RUSTICA,GAP,NAIL]); b.board(-1,-1,4,4,-.035,-.02,0,mat=1); x=0
    ws=[.18,.22,.2,.16,.24,.2,.21,.19,.17,.23,.2,.18,.22,.2,.2]
    for w in ws:
        b.board(x+.004,-.03,x+w-.004,2.43,-.03,random.uniform(-.004,.002),.006,'y')
        for y in (.22,1.2,2.2):
            for nx in (x+.045,x+w-.045): b.board(nx-.006,y-.006,nx+.006,y+.006,-.01,.0042,.002,mat=2)
        x+=w
    return b,2.4
def mk_parede_tabuas():
    b=Build('a',[RUSTICA,GAP,NAIL]); b.board(-1,-1,4,4,-.035,-.02,0,mat=1); last=0
    for i in range(12):
        while True:
            x=random.uniform(0,3)
            if .5<abs(x-last)<2.5: break
        last=x; cut=random.uniform(1.2,1.8)
        for a,l in ((x,cut),(x+cut,3-cut)):
            sd=random.random(); z=random.uniform(-.003,.001)
            for k in (-6,-3,0):
                if a+k>3.1 or a+k+l<-.1: continue
                b.board(a+k+.002,i*.2+.004,a+k+l-.002,(i+1)*.2-.004,-.03,z,.006,seed=sd); nails(b,a+k+.035,a+k+l-.035,(i*.2+.05,i*.2+.15))
    return b,2.4
for n in sys.argv[sys.argv.index('--')+1:]:
    random.seed(sum(map(ord,n)))
    b,h=globals()['mk_'+n.replace('-','_')](); o=b.done(); bake(o,3,h,1024,1024,n,.9)
    if n=='tijolo': # canal azul da aspereza = onde e tijolo (a cor nao pinta a massa)
        im=bpy.data.images.load(os.path.join(D,'tijolo-aspereza.png')); im.colorspace_settings.name='Non-Color'; a=np.empty(1024*1024*4,dtype=np.float32); im.pixels.foreach_get(a); a=a.reshape(1024,1024,4); a[...,2]=0
        for x0,y0,x1,y1 in rects: a[max(0,round(y0/2.4*1024)):max(0,round(y1/2.4*1024)),max(0,round(x0/3*1024)):max(0,round(x1/3*1024)),2]=1
        im.pixels.foreach_set(a.ravel()); im.save()
    o.location.z=-9; print('PRONTO',n,flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D,'acabamentos-'+sys.argv[sys.argv.index('--')+1]+'.blend'))
print('FIM',flush=True)
