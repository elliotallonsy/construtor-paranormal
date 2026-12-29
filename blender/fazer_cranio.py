"""Esculpe o crânio por campos de distância (como argila digital), simplifica a malha e grava num texto curto para o index.html.
   Uso: python3 fazer_cranio.py saida.json    Medidas em centímetros; x = lado, y = altura, z = frente."""
import numpy as np, json, base64, sys
from skimage import measure
import fast_simplification as fs
H=.13
X,Y,Z=np.meshgrid(np.arange(-8.6,8.6,H),np.arange(-4.4,20.4,H),np.arange(-11.5,10.6,H),indexing='ij')
X=X.astype('f4');Y=Y.astype('f4');Z=Z.astype('f4');A=np.abs(X)
def ell(c,r,p=(A,Y,Z),rz=0,ry=0,rx=0):
    x,y,z=p[0]-c[0],p[1]-c[1],p[2]-c[2]
    if rz: x,y=x*np.cos(rz)+y*np.sin(rz),-x*np.sin(rz)+y*np.cos(rz)
    if ry: x,z=x*np.cos(ry)-z*np.sin(ry),x*np.sin(ry)+z*np.cos(ry)
    if rx: y,z=y*np.cos(rx)+z*np.sin(rx),-y*np.sin(rx)+z*np.cos(rx)
    k=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2);k2=np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2)+1e-6
    return k*(k-1)/k2
def cap(a,b,r0,r1=None,sq=(1,1,1)):
    r1=r0 if r1 is None else r1;a=np.array(a,'f4');b=np.array(b,'f4');d=b-a
    px,py,pz=A-a[0],Y-a[1],Z-a[2];t=np.clip((px*d[0]+py*d[1]+pz*d[2])/(d@d),0,1)
    return np.sqrt(((px-d[0]*t)/sq[0])**2+((py-d[1]*t)/sq[1])**2+((pz-d[2]*t)/sq[2])**2)-(r0+(r1-r0)*t)
def su(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def ss(a,b,k): # tira b de a, com borda macia
    h=np.clip(.5-.5*(a+b)/k,0,1);return a+(-b-a)*h+k*h*(1-h)
# calota
d=ell((0,12.3,-2.0),(6.7,6.1,8.3));d=su(d,ell((0,11.9,3.0),(5.6,5.0,5.2)),2.2);d=su(d,ell((3.6,13.6,-4.2),(3.5,3.8,4.2)),1.6)
d=su(d,ell((0,8.6,-7.6),(3.8,3.4,2.8)),1.8)                       # nuca
d=ss(d,ell((8.3,9.6,3.6),(2.5,4.4,4.6)),1.5)                      # têmpora funda
d=np.maximum(d,-(Y-5.6+.12*(Z+6)))                                # base do crânio
d=su(d,ell((0,6.2,1.2),(3.6,3.2,5.0)),1.4)
# rosto
f=su(ell((0,4.9,4.7),(3.35,3.7,3.7)),ell((0,8.4,5.4),(4.4,2.6,2.9)),1.4)
d=su(d,f,1.2)
d=su(d,cap((.9,9.95,8.05),(4.4,9.75,6.7),.66,.55),1.5)              # arcada das sobrancelhas
d=su(d,cap((4.75,9.4,6.1),(4.95,6.9,5.9),.52,.85),.8)               # lado da órbita
d=su(d,ell((4.35,6.05,6.0),(1.75,1.35,1.55),ry=.5),.8)            # maçã do rosto
d=su(d,cap((5.3,6.3,5.1),(6.75,6.7,1.2),.62,.50,(1,1.25,1)),.45);d=su(d,cap((6.75,6.7,1.2),(6.2,6.9,-1.6),.50,.62,(1,1.25,1)),.45) # arco zigomático
d=su(d,cap((0,8.9,7.9),(0,6.75,9.35),.78,.52),.55)                # osso do nariz
d=su(d,cap((1.5,4.9,7.6),(1.9,7.0,7.2),.75,.6),.6)
# órbitas, nariz e fossas
d=ss(d,ell((2.72,7.95,8.1),(1.92,1.70,4.3),rz=-.24,ry=.16),.30)
d=ss(d,np.minimum(ell((.62,4.95,8.4),(.80,1.0,3.2)),ell((.20,6.0,8.8),(.60,1.2,2.8))),.18)
d=ss(d,ell((5.0,3.9,2.6),(1.5,2.6,3.2)),.5)                       # vão atrás da maçã
arc=lambda t,a,b,z0:(a*np.sin(t),z0+b*np.cos(t))
def arch(y,a,b,z0,r,sq): # gengiva em ferradura
    o=None
    T=np.linspace(0,1.75,9)
    for t0,t1 in zip(T,T[1:]):
        p,q=arc(t0,a,b,z0),arc(t1,a,b,z0);c=cap((p[0],y,p[1]),(q[0],y,q[1]),r,r,sq);o=c if o is None else np.minimum(o,c)
    return o
d=su(d,arch(2.95,2.75,4.5,3.35,.78,(1,1.35,1)),.7)
# mandíbula
m=None
P=[(0,-1.55,7.35,1.22),(2.05,-1.65,6.45,1.12),(3.2,-1.35,4.6,1.02),(4.35,-.9,1.8,1.02),(5.05,-.1,-.5,1.05),(5.45,2.6,-1.1,.92),(5.65,5.1,-1.2,.72)]
for a,b in zip(P,P[1:]):
    c=cap(a[:3],b[:3],a[3],b[3],(.78,1.18,1) if a[1]<0 else (.62,1,1.35));m=c if m is None else su(m,c,.35)
m=su(m,cap((5.1,.8,.2),(4.9,4.3,2.3),.75,.42,(.6,1,1.2)),.5)      # processo na frente do ramo
m=su(m,ell((.75,-2.35,7.75),(.95,.72,.75)),.5)                    # queixo
m=su(m,arch(-.10,2.45,4.1,3.3,.62,(1,1.4,1)),.55)
d=np.minimum(d,m)
def mesh(v,n,off=0):
    p,t,_,_=measure.marching_cubes(v,0,spacing=(H,H,H));p=p+np.array([-8.6,-4.4,-11.5])
    r=max(0,1-n/len(t));p,t=fs.simplify(p.astype('f4'),t.astype('i4'),r);return p,t
# desgaste de osso: ondas bem leves
rng=np.random.default_rng(4);n=np.zeros_like(d)
for k in range(14):
    w=rng.normal(size=3);w*=rng.uniform(.5,1.7)/np.linalg.norm(w);n+=np.sin(w[0]*X*1.0+w[1]*Y+w[2]*Z+rng.uniform(0,6))
d=d+n*.012
bone=mesh(d,2500)
# dentes: blocos arredondados, um a um
G=[];T=[]
def tooth(x,z,y0,y1,w,dp,a,up):
    global G,T
    c,s=np.cos(a),np.sin(a);base=len(G);sec=[(1,.80,.86),(.62,1.0,1.0),(.16,.96,.90),(0,.72,.60)]
    for i,(h,kw,kd) in enumerate(sec):
        y=y0+(y1-y0)*(1-h) if up else y0+(y1-y0)*(1-h)
        for u,v in [(-.5,.32),(-.30,.5),(.30,.5),(.5,.32),(.5,-.5),(-.5,-.5)]:
            a1,b1=u*w*kw,v*dp*kd;G.append((x+a1*c+b1*s,y,z-a1*s+b1*c))
    q=6
    for i in range(3):
        for j in range(q):
            a0,b0=base+i*q+j,base+i*q+(j+1)%q;e=[(a0,b0+q,b0),(a0,a0+q,b0+q)];T+= e if not up else [(p[0],p[2],p[1]) for p in e]
    top=[base+3*q+j for j in range(q)]
    for j in range(1,q-1):T.append((top[0],top[j],top[j+1]) if up else (top[0],top[j+1],top[j]))
U=[(.17,1.02,1.5,.8),(.47,.86,1.36,.75),(.75,.92,1.62,.95),(1.02,.86,1.30,1.0),(1.27,.86,1.24,1.05),(1.52,1.08,1.18,1.2)]
r=np.random.default_rng(2)
for s in (1,-1):
    for i,(t,w,h,dp) in enumerate(U):
        x,z=arc(t,2.80,4.62,3.35);a=np.arctan2(2.80*np.sin(t)/2.80**2*2.8,4.62*np.cos(t)/4.62);a=np.arctan2(x/2.8**2,(z-3.35)/4.62**2)
        if not(s==1 and i==3):tooth(s*x,z+.28,2.35,2.35-h*.98,w,dp,s*a+r.uniform(-.06,.06),True)
        x,z=arc(t,2.52,4.24,3.3);a=np.arctan2(x/2.52**2,(z-3.3)/4.24**2)
        if not(s==-1 and i==4):tooth(s*x,z+.2,.25,.25+h*.80,w*.90,dp,s*a+r.uniform(-.06,.06),False)
teeth=(np.array(G,'f4'),np.array(T,'i4'))
# sombra de cavidade: anda para fora da superfície e mede quanto osso há em volta
from scipy.ndimage import map_coordinates
rg=np.random.default_rng(1);D=rg.normal(size=(72,3));D/=np.linalg.norm(D,axis=1,keepdims=True)
def shade(p,t): # raios em volta de cada ponto: quantos escapam do osso
    fn=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]);vn=np.zeros_like(p)
    for k in range(3):np.add.at(vn,t[:,k],fn)
    vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-9
    hit=np.zeros(len(p));tot=np.zeros(len(p))
    for w in D:
        c=vn@w;w1=np.where(c[:,None]<0,-w,w);c=np.abs(c);free=np.ones(len(p))
        for s in np.linspace(.35,7.5,18):
            q=(p+vn*.12+w1*s-np.array([-8.6,-4.4,-11.5]))/H;free*=map_coordinates(d,q.T,order=1,mode='nearest')>-.02
        hit+=c*free;tot+=c
    a=np.clip((hit/tot-.08)/.80,.0,1);x=np.abs(p[:,0]);y=p[:,1];z=p[:,2] # fundo das órbitas e do nariz: escuro de vez
    o=((x-2.75)/2.15)**2+((y-7.95)/1.9)**2;a*=1-np.clip((8.3-.33*x-z)/1.5,0,1)*np.clip((1.25-o)/.45,0,1)*.97
    o=(x/1.35)**2+((y-5.4)/1.75)**2;return a*(1-np.clip((8.05-z)/.8,0,1)*np.clip((1.25-o)/.4,0,1)*(z>3)*.97)
V=[];I=[];K=[];S=[];b=0
for (p,t),k in ((bone,0),(teeth,1)):
    a=shade(p,t) if not k else np.clip(shade(p,t)*.9+.22,.2,1);V.append(p);I.append(t+b);K.append(a);S+=[k]*len(p);b+=len(p)
V=np.concatenate(V);I=np.concatenate(I);K=np.concatenate(K);V[:,1]-=V[:,1].min()
lo=V.min(0);sz=(V.max(0)-lo).max();q=np.round((V-lo)/sz*4095).astype('<u2')
e=lambda a:base64.b64encode(a.tobytes()).decode()
o=dict(n=len(V),t=len(I),lo=[round(float(v),3) for v in lo],s=round(float(sz),4),b=len(bone[0]),v=e(q),i=e(I.astype('<u2')),k=e((K*255).astype('u1')))
json.dump(o,open(sys.argv[1],'w'));print(len(V),len(I),len(json.dumps(o)),V.max(0),V.min(0))
