
# Portas e janelas: 3 estilos (1 simples, 2 velha, 3 nova). Reaproveita madeira, tabuas e bake de fazer_madeira.py
import os
D=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(D,'fazer_madeira.py'),encoding='utf-8').read()
head=src.split('# ---------- piso')[0].replace('c=mix(.75,c,ramp(noise(3.0','c=mix(STAIN,c,ramp(noise(3.0').replace("scr,.35),c,worn)","scr,SCR),c,worn)").replace("wear=math_('MULTIPLY',edge,","wear=math_('MULTIPLY',math_('MULTIPLY',edge,WEAR),")
STAIN,SCR,WEAR=.75,.35,1.0
exec(head); exec('def plane('+src.split('def plane(')[1].split('bake(floor')[0])
random.seed(31)
VELHA=wood('Porta velha',(.011,.0058,.0040),(.044,.0225,.0140),(.090,.048,.030),(.17,.112,.076))
WEAR=.12
ALMOFADA=wood('Almofada velha',(.011,.0058,.0040),(.044,.0225,.0140),(.090,.048,.030),(.10,.06,.04))
STAIN,SCR,WEAR=.18,.06,.25
NOVA=wood('Porta nova',(.115,.062,.030),(.190,.108,.055),(.255,.155,.085),(.33,.21,.125))
def paint(name,base,dirt,rough,metal=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; T=m.node_tree; N=T.nodes; L=T.links; B=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    P=N.new('ShaderNodeAttribute'); P.attribute_name='wp'
    def noise(sc_,det,vec=None):
        n=N.new('ShaderNodeTexNoise'); L.new(P.outputs['Vector'],n.inputs['Vector']); n.inputs['Scale'].default_value=sc_; n.inputs['Detail'].default_value=det; return n.outputs[0]
    def ramp(f,a,b,ca,cb):
        r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=a; e[1].position=b; e[0].color=(*ca,1); e[1].color=(*cb,1); L.new(f,r.inputs[0]); return r.outputs[0]
    def mul(a,b,f=1):
        n=N.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type='MULTIPLY'; n.inputs[0].default_value=f; L.new(a,n.inputs[6]); L.new(b,n.inputs[7]); return n.outputs[2]
    c=ramp(noise(1.1,4),.25,.75,dirt,base)
    c=mul(c,ramp(noise(38,3),.30,.36,(.45,.42,.38),(1,1,1)),.55)   # respingos e lascas
    c=mul(c,ramp(noise(9,5),.35,.60,(.90,.89,.87),(1,1,1)))
    L.new(c,B.inputs['Base Color']); B.inputs['Roughness'].default_value=rough; B.inputs['Metallic'].default_value=0
    bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.25; bu.inputs['Distance'].default_value=.002; L.new(noise(60,2),bu.inputs['Height']); L.new(bu.outputs[0],B.inputs['Normal']); return m
CINZA=paint('Chapa pintada',(.205,.21,.215),(.160,.163,.165),.55); CHAPA=paint('Chapa de protecao',(.30,.30,.30),(.16,.155,.15),.4); ALU=paint('Aluminio',(.24,.247,.255),(.19,.194,.198),.45)

b=Build('Folhas alta',[CINZA,CHAPA,ALU,VELHA,NOVA,GAP,NAIL,ALMOFADA]); W,H_=1.4,2.05
# 1: porta de chapa, dois quadros prensados e chapa no pe
x=.02
b.board(x,0,x+W,H_,-.035,-.010,0,mat=0,seed=.4)
def ring(x0,y0,x1,y1,w,z,mat,bev,along2='y'):
    s1,s2,s3,s4=[random.random() for _ in range(4)]
    b.board(x0,y0,x0+w,y1,-.035,z,bev,'y',seed=s1,mat=mat); b.board(x1-w,y0,x1,y1,-.035,z,bev,'y',seed=s2,mat=mat)
    b.board(x0+w,y0,x1-w,y0+w,-.035,z,bev,'x',seed=s3,mat=mat); b.board(x0+w,y1-w,x1-w,y1,-.035,z,bev,'x',seed=s4,mat=mat)
b.board(x+.16,0,x+W-.16,.40,-.035,0,.003,mat=0,seed=.4); b.board(x+.16,1.90,x+W-.16,H_,-.035,0,.003,mat=0,seed=.4); b.board(x+.16,.95,x+W-.16,1.10,-.035,0,.003,mat=0,seed=.4)
b.board(x,0,x+.161,H_,-.035,0,.003,'y',mat=0,seed=.4); b.board(x+W-.161,0,x+W,H_,-.035,0,.003,'y',mat=0,seed=.4)
for y0,y1 in ((.42,.93),(1.12,1.88)): b.board(x+.185,y0,x+W-.185,y1,-.02,-.001,.007,mat=0,seed=.4)
b.board(x+.05,.04,x+W-.05,.27,-.01,.004,.002,mat=1)
for px in [x+.075+k*(W-.15)/5 for k in range(6)]:
    for py in (.06,.25): b.board(px-.007,py-.007,px+.007,py+.007,0,.007,.003,mat=6)
# 2: porta velha de quatro almofadas
x=1.47
b.board(x,0,x+W,H_,-.035,-.025,0,mat=5)
b.board(x,0,x+.17,H_,-.035,0,.005,'y',mat=3); b.board(x+W-.17,0,x+W,H_,-.035,0,.005,'y',mat=3)
for y0,y1 in ((0,.25),(.86,1.05),(H_-.18,H_)): b.board(x+.173,y0,x+W-.173,y1,-.035,-.0008,.005,mat=3)
for y0,y1 in ((.253,.857),(1.053,H_-.183)):
    b.board(x+W/2-.065,y0,x+W/2+.065,y1,-.035,-.0014,.005,'y',mat=3)
    for x0,x1 in ((x+.173,x+W/2-.068),(x+W/2+.068,x+W-.173)):
        ring(x0,y0,x1,y1,.022,-.006,3,.007)
        b.board(x0,y0,x1,y1,-.035,-.020,0,'y',mat=3)
        if x0<x+.3 and y0>1: # almofada rachada
            m=x0+(x1-x0)*.44; b.board(x0+.05,y0+.05,m-.003,y1-.05,-.022,-.006,.003,'y',mat=3,tilt=.02); b.board(m+.004,y0+.05,x1-.05,y1-.05,-.022,-.008,.003,'y',mat=3)
        else: b.board(x0+.045,y0+.045,x1-.045,y1-.045,-.021,-.004,.002,'y',mat=7,top=.035)
# 3: porta nova, folha lisa com tres frisos
x=2.92
b.board(x,0,x+W,H_,-.035,-.012,0,mat=5)
ys=[0,.5125,1.025,1.5375,H_]
for i in range(4): b.board(x,ys[i]+(.003 if i else 0),x+W,ys[i+1]-(.003 if i<3 else 0),-.035,0,.002,mat=4,seed=.25+.12*i)
# janelas: barras (fracoes da folha) usadas na malha alta e na malha do jogo
BW,BH=.58,1.14
def bars(st):
    if st==1: w=.050; m=[]
    elif st==2: w=.066; m=[('v',.5,.026),('h',1/3,.026),('h',2/3,.026)]
    else: w=.072; m=[]
    q=[(0,0,w,BH,'y'),(BW-w,0,BW,BH,'y'),(w,0,BW-w,w,'x'),(w,BH-w,BW-w,BH,'x')]
    iw,ih=BW-2*w,BH-2*w
    for k,f,t in m:
        q.append((w+iw*f-t/2,w,w+iw*f+t/2,BH-w,'y') if k=='v' else (w,w+ih*f-t/2,BW-w,w+ih*f+t/2,'x'))
    return q,w
POS={1:(4.36,.02),2:(4.98,.02),3:(4.36,1.20)}
for st,(x,y) in POS.items():
    for x0,y0,x1,y1,al in bars(st)[0]: b.board(x+x0-(0.004 if st==2 else 0)*0,y+y0,x+x1,y+y1,-.03,0 if (x1-x0)>.03 and (y1-y0)>.03 else -.004,.005 if st==2 else .003,al,mat={1:2,2:3,3:4}[st])
high=b.done(); AW,AH=5.6,2.4
bake(high,AW,AH,2240,960,'folhas',.7)

# ---------- malhas do jogo ----------
G={}
def mesh(name):
    G[name]={'p':[],'n':[],'t':[]}; return G[name]
def quad(g,q,n,t):
    a,b_,c=[Vector(q[i]) for i in (0,1,2)]
    o=(0,1,2,0,2,3) if (b_-a).cross(c-a).dot(Vector(n))>0 else (0,2,1,0,3,2)
    for i in o: g['p']+=q[i]; g['n']+=n; g['t']+=t[i]
def slab(g,x0,y0,x1,y1,z,uv): # caixa com projecao de frente
    for s in (1,-1): quad(g,[(x0,y0,s*z),(x1,y0,s*z),(x1,y1,s*z),(x0,y1,s*z)],(0,0,s),[uv(x0,y0),uv(x1,y0),uv(x1,y1),uv(x0,y1)])
    for x,s in ((x0,-1),(x1,1)): u=x-s*min(.012,(x1-x0)*.3); quad(g,[(x,y0,-z),(x,y0,z),(x,y1,z),(x,y1,-z)],(s,0,0),[uv(u,y0),uv(u-s*.004,y0),uv(u-s*.004,y1),uv(u,y1)])
    for y,s in ((y0,-1),(y1,1)): v=y-s*min(.012,(y1-y0)*.3); quad(g,[(x0,y,-z),(x1,y,-z),(x1,y,z),(x0,y,z)],(0,s,0),[uv(x0,v),uv(x1,v),uv(x1,v-s*.004),uv(x0,v-s*.004)])
for st,x in ((1,.02),(2,1.47),(3,2.92)):
    slab(mesh(f'porta{st}'),0,0,1,1,.5,lambda u,v,x=x:((x+u*W)/AW,(v*H_)/AH))
for st,(x,y) in POS.items():
    g=mesh(f'janela{st}'); q,w=bars(st)
    for i,(x0,y0,x1,y1,al) in enumerate(q): slab(g,x0/BW,y0/BH,x1/BW,y1/BH,.5 if i<4 else .32,lambda u,v,x=x,y=y:((x+u*BW)/AW,(y+v*BH)/AH))
    g=mesh(f'vidro{st}'); a,b1=w/BW,w/BH; quad(g,[(a,b1,0),(1-a,b1,0),(1-a,1-b1,0),(a,1-b1,0)],(0,0,1),[(0,0),(1,0),(1,1),(0,1)])
# ferragens em tamanho real (metros/1,5), origem na borda da fechadura; a alavanca aponta para a dobradica (-x)
def solid_(g,make,smooth):
    bm=bmesh.new(); make(bm); bmesh.ops.triangulate(bm,faces=bm.faces); bm.normal_update()
    for f in bm.faces:
        for v in f.verts:
            n=v.normal if smooth else f.normal; g['p']+=[c/1.5 for c in v.co]; g['n']+=tuple(n); g['t']+=(0,0)
    bm.free()
from mathutils import Matrix
def cyl(r,h,at,axis='z',r2=None,seg=14):
    def f(bm):
        R=Matrix() if axis=='z' else Matrix.Rotation(math.pi/2,4,'Y')
        bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h,matrix=Matrix.Translation(at)@R)
    return f
def box(w,h,d,at,bev=.002):
    def f(bm):
        bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation(at)@Matrix.Diagonal((w,h,d,1))); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=1,affect='EDGES')
    return f
def ball(r,at,flat_=1):
    return lambda bm: bmesh.ops.create_uvsphere(bm,u_segments=14,v_segments=9,radius=r,matrix=Matrix.Translation(at)@Matrix.Diagonal((1,1,flat_,1)))
F=.0225
g1,g2,g3,gw=mesh('macaneta1'),mesh('macaneta2'),mesh('macaneta3'),mesh('trinco')
for s in (1,-1):
    solid_(g1,box(.055,.20,.008,(-.075,0,s*(F+.004))),False); solid_(g1,cyl(.010,.05,(-.075,.03,s*(F+.028))),False); solid_(g1,box(.135,.022,.016,(-.13,.03,s*(F+.052)),.006),False); solid_(g1,cyl(.009,.006,(-.075,-.05,s*(F+.010))),False)
    solid_(g2,box(.062,.21,.006,(-.085,-.01,s*(F+.003)),.0025),False); solid_(g2,cyl(.012,.04,(-.085,.03,s*(F+.022))),False); solid_(g2,ball(.033,(-.085,.03,s*(F+.056)),.8),True); solid_(g2,cyl(.007,.004,(-.085,-.06,s*(F+.007))),False)
    solid_(g3,box(.052,.052,.007,(-.075,0,s*(F+.0035))),False); solid_(g3,cyl(.009,.04,(-.075,0,s*(F+.022))),False); solid_(g3,box(.14,.016,.012,(-.137,0,s*(F+.045)),.003),False)
solid_(gw,box(.022,.07,.010,(-.026,0,.019)),False); solid_(gw,box(.016,.085,.012,(-.026,-.035,.031),.004),False)
json.dump({k:{a:[round(x,4) for x in v] for a,v in g.items()} for k,g in G.items()},open(os.path.join(D,'folhas.json'),'w'),separators=(',',':'))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D,'portas-e-janelas.blend'))
print('FIM',flush=True)
