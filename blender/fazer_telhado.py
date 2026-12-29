# Telhas (ceramica, fibrocimento) e blocos de parede. Uso: blender -b --python fazer_telhado.py -- nome nome...
import os, sys
D=os.path.dirname(os.path.abspath(__file__))
rua=open(os.path.join(D,'fazer_rua.py'),encoding='utf-8').read()
exec(rua.split('\nfor n in sys.argv')[0])
TEL=surface('Telha',lambda k:(k.mix(k.mix(k.ramp(k.noise(9,det=6,r=.65),.28,.72,(.235,.088,.048),(.390,.175,.098)),k.ramp(k.m('ADD',k.m('MULTIPLY',k.seed,.62),.62),0.0,1.0,0.0,1.0)),k.ramp(k.noise(34,det=5),.36,.60,.52,1.05)),k.noise(120,det=3)),.72,.5,.003)
FIB=surface('Fibrocimento',lambda k:(k.mix(k.mix(k.ramp(k.noise(6,1.1,det=6,r=.65),.28,.72,(.190,.186,.178),(.330,.325,.312)),k.ramp(k.noise(26,2.2,det=5),.36,.60,.62,1.04)),k.ramp(k.m('ADD',k.m('MULTIPLY',k.seed,.3),.80),0.0,1.0,0.0,1.0)),k.noise(150,det=2)),.85,.4,.002)
CER=surface('Bloco ceramico',lambda k:(k.mix(k.mix(k.ramp(k.noise(12,5,det=5),.3,.7,(.330,.128,.062),(.470,.215,.115)),k.ramp(k.m('ADD',k.m('MULTIPLY',k.seed,.5),.70),0.0,1.0,0.0,1.0)),k.ramp(k.noise(40,det=4),.34,.6,.74,1.05)),k.noise(110,30,det=2)),.8,.5,.003)
CON=surface('Bloco concreto',lambda k:(k.mix(k.mix(k.ramp(k.noise(7,det=6),.3,.7,(.205,.200,.190),(.300,.294,.280)),k.ramp(k.m('ADD',k.m('MULTIPLY',k.seed,.42),.76),0.0,1.0,0.0,1.0)),k.ramp(k.noise(140,det=2),.32,.62,.62,1.12)),k.noise(170,det=2)),.9,.9,.005)
MAS=surface('Junta',lambda k:(k.ramp(k.noise(22,det=5),.3,.7,(.200,.190,.172),(.300,.288,.265)),k.noise(120,det=3)),.9,.8,.004)
def malha(folhas,mats,liso=True): # folhas: grades de pontos (linhas x colunas), com semente e material
    V=[];F=[];S_=[];MI=[]
    for P,sd,mi in folhas:
        k=len(V); n=len(P[0])
        for l in P: V+=l; S_+=[sd]*n
        for j in range(len(P)-1):
            for i in range(n-1): F.append((k+j*n+i,k+j*n+i+1,k+(j+1)*n+i+1,k+(j+1)*n+i)); MI.append(mi)
    me=bpy.data.meshes.new('t'); me.from_pydata(V,[],F); a=me.attributes.new('wp','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.array(V,dtype=np.float32).ravel()); a=me.attributes.new('seed','FLOAT','POINT'); a.data.foreach_set('value',np.array(S_,dtype=np.float32))
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index',MI)
    if liso: me.polygons.foreach_set('use_smooth',[True]*len(F))
    o=bpy.data.objects.new('t',me); sc.collection.objects.link(o)
    class R_:
        def done(s): return o
    return R_()
def mk_telha_ceramica(): # capa e canal: 15 fiadas de 20 cm, 8 linhas de 37,5 cm; o alto da textura e o alto do telhado
    rg=random.Random(5); T=[[(rg.random(),rg.uniform(-.004,.004),rg.uniform(-.003,.003),rg.uniform(-.018,.018)) for _ in range(30)] for _ in range(8)]; out=[]
    for r in range(-1,9):
        for c in range(-1,16):
            for capa in (0,1):
                sd,dz,dx,rot=T[r%8][(c%15)*2+capa]; P=[]
                for t in (0,.03,.5,1.05): # da ponta de baixo, larga e levantada, ate debaixo da telha de cima
                    y=(r+t)*.375-.02; R_=(.070-.010*t) if capa else (.062+.008*t); lift=.013*(1-t)-(.010 if t==0 else 0); L=[]
                    for i in range(13):
                        a=math.pi*i/12; x=c*.2+(.1 if capa else 0)+.05+dx+rot*(t-.5)*.4-math.cos(a)*R_
                        z=(-.034+math.sin(a)*.045 if capa else -.018-math.sin(a)*.026)+lift+dz*.5; L.append((x,y,min(.027,z)))
                    P.append(L)
                out.append((P,sd,0))
    return malha(out,[TEL]),3
def mk_telha_fibrocimento(): # ondas de 17,6 cm, chapas de 1 m x 1,5 m
    out=[]; rg=random.Random(9); W=3/17
    for r in range(-1,3):
        for c in range(-1,4):
            sd=random.Random((r%2)*7+c%3).random(); P=[]
            for t in (0,.004,1.06):
                y=r*1.5+t*1.5-.06; lift=.012*(1-t)-(.008 if t==0 else 0); L=[]
                for i in range(73): x=c+i/72*1.03; L.append((x,y,-.012+.020*math.cos(2*math.pi*x/W)+lift+(.003 if i<3 else 0)))
                P.append(L)
            out.append((P,sd,0))
    return malha(out,[FIB]),3
def blocos(cols,rows,mat,junta,ran):
    w,hh=3/cols,2.4/rows; rg=random.Random(3); b=Build('a',[mat,MAS]); b.board(-1,-1,4,4,-.03,-.007,0,mat=1,seed=.3); j=junta/2
    for r in range(rows):
        for c in range(cols):
            x=c*w+(w/2 if r%2 else 0); y=r*hh; sd=rg.random(); z=rg.uniform(-.0035,.001); t=rg.uniform(-.006,.006); e=[rg.uniform(-.002,.002) for _ in range(4)]
            for k in (0,-3):
                if x+k+w<-.02: continue
                X0,Y0,X1,Y1=x+k+j+e[0],y+j+e[1],x+k+w-j+e[2],y+hh-j+e[3]
                if not ran: b.board(X0,Y0,X1,Y1,-.03,z,.004,seed=sd,tilt=t); continue
                b.board(X0,Y0,X1,Y1,-.03,z-.004,.002,seed=sd,tilt=t); n=7; s=(Y1-Y0)/n # ranhuras do bloco furado
                for q in range(n): b.board(X0+.001,Y0+q*s+.004,X1-.001,Y0+(q+1)*s-.004,-.03,z,.0025,seed=sd,tilt=t)
    return b,2.4
def mk_bloco_ceramico(): return blocos(10,12,CER,.013,True)
def mk_bloco_concreto(): return blocos(8,12,CON,.011,False)
for n in sys.argv[sys.argv.index('--')+1:]:
    random.seed(sum(map(ord,n))); b,h=globals()['mk_'+n.replace('-','_')](); o=b.done(); bake(o,3,h,1024,1024,n,.8); o.location.z=-9; print('PRONTO',n,flush=True)
print('FIM',flush=True)
