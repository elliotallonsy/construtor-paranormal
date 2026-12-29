"""Estátuas esculpidas por campos de distância e simplificadas: o anjo (corpo, rosto e asa em peças separadas, para o rosto ganhar mais polígonos) e o corpo do crucifixo.
   Uso: python3 esculpir.py anjo|rosto|asa|corpo saida.json [pasta das texturas, só para a asa]    Medidas em cm; x = lado, y = altura, z = frente."""
import numpy as np, json, base64, sys
from skimage import measure
from scipy.ndimage import map_coordinates,gaussian_filter
import fast_simplification as fs
class Barro:
    def __init__(s,lo,hi,h):
        s.lo=np.array(lo,'f4');s.h=h;s.X,s.Y,s.Z=[a.astype('f4') for a in np.meshgrid(*[np.arange(a,b,h) for a,b in zip(lo,hi)],indexing='ij')]
    def rot(s,p,piv,rx=0,ry=0,rz=0):
        x,y,z=p[0]-piv[0],p[1]-piv[1],p[2]-piv[2]
        if rz:c,d=np.cos(rz),np.sin(rz);x,y=x*c+y*d,-x*d+y*c
        if ry:c,d=np.cos(ry),np.sin(ry);x,z=x*c-z*d,x*d+z*c
        if rx:c,d=np.cos(rx),np.sin(rx);y,z=y*c+z*d,-y*d+z*c
        return x+piv[0],y+piv[1],z+piv[2]
def ell(p,c,r,**k):
    x,y,z=[p[i]-c[i] for i in range(3)]
    if k.get('rz'):a=k['rz'];x,y=x*np.cos(a)+y*np.sin(a),-x*np.sin(a)+y*np.cos(a)
    if k.get('ry'):a=k['ry'];x,z=x*np.cos(a)-z*np.sin(a),x*np.sin(a)+z*np.cos(a)
    if k.get('rx'):a=k['rx'];y,z=y*np.cos(a)+z*np.sin(a),-y*np.sin(a)+z*np.cos(a)
    q=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2);w=np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2)+1e-6;return q*(q-1)/w
def cap(p,a,b,r0,r1=None,sq=(1,1,1)):
    r1=r0 if r1 is None else r1;a=np.array(a,'f4');b=np.array(b,'f4');d=b-a;q=[p[i]-a[i] for i in range(3)];t=np.clip((q[0]*d[0]+q[1]*d[1]+q[2]*d[2])/(d@d),0,1)
    return np.sqrt(sum(((q[i]-d[i]*t)/sq[i])**2 for i in range(3)))-(r0+(r1-r0)*t)
def su(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def ss(a,b,k):h=np.clip(.5-.5*(a+b)/k,0,1);return a+(-b-a)*h+k*h*(1-h)
def lin(P,p,k=1.2,**q):
    o=None
    for a,b in zip(P,P[1:]):c=cap(p,a[:3],b[:3],a[3],b[3],**q);o=c if o is None else su(o,c,k)
    return o
def rosto(p,s=1.): # rosto sereno, altura 18*s, centro da cabeça na origem
    A=(np.abs(p[0]),p[1],p[2]);S=lambda *v:tuple(q*s for q in v)
    d=ell(p,S(0,1.6,-.6),S(7.0,8.0,8.2));d=su(d,ell(p,S(0,-4.6,2.6),S(4.9,5.6,5.2)),2.4*s);d=su(d,ell(p,S(0,-8.6,5.0),S(2.2,1.8,2.0)),1.6*s);d=su(d,ell(A,S(3.9,-2.6,4.6),S(1.9,1.8,2.0)),1.6*s)
    d=ss(d,ell(A,S(2.75,.35,8.2),S(2.1,1.35,1.9),rz=-.10),.9*s);d=su(d,cap(A,S(.9,1.9,7.3),S(4.6,1.7,5.4),.75*s,.55*s),.9*s);d=su(d,ell(A,S(2.75,-.05,6.35),S(1.75,1.05,1.1)),.35*s)
    d=ss(d,cap(A,S(1.3,-.55,7.55),S(4.2,-.45,6.5),.16*s,.12*s),.25*s)
    d=su(d,cap(p,S(0,1.6,7.4),S(0,-2.5,9.4),.72*s,1.02*s),.75*s);d=su(d,ell(A,S(.95,-2.8,8.5),S(.75,.62,.8)),.45*s)
    d=su(d,ell(p,S(0,-5.05,7.35),S(2.0,.62,1.0)),.45*s);d=su(d,ell(p,S(0,-6.05,7.2),S(1.7,.70,1.0)),.45*s);return ss(d,cap(A,S(0,-5.52,8.5),S(2.0,-5.45,7.2),.20*s,.12*s),.22*s)
def cabelo(d,p,am,f1=1.,seed=0): # mechas: sulcos que seguem a queda
    a=np.arctan2(p[0],p[2]);return d+am*(np.sin(a*15*f1+p[1]*.22+seed)*.6+np.sin(a*27*f1-p[1]*.35+seed*2)*.4)
def anjo(parte=0):
    b=Barro((-13,118,-13),(13,153,15),.34) if parte else Barro((-27,-1.5,-20),(27,125,24),.62);p=(b.X,b.Y,b.Z);A=(np.abs(b.X),b.Y,b.Z);X,Y,Z=p
    # saia com pregas: poucas, fundas e tortas, como mármore
    t=np.clip(1-Y/86,0,1);cx=1.7*np.sin(Y/86*3.1);R0=9.6+11.4*t**.75+2.2*t**4;x_=X-cx;z_=(Z+.8*t)*1.20;th=np.arctan2(x_,z_);rho=np.sqrt(x_**2+z_**2)
    w=th*1.0+.10*np.sin(Y*.06);f=np.abs(np.sin(w*4.5+.6+.35*np.sin(Y*.045)))**.62*.62+np.abs(np.sin(w*7.5+1.9-.4*np.sin(Y*.05+1)))**.7*.38
    amp=(.6+4.6*np.clip(t,0,1)**.8)*np.clip((88-Y)/14,0,1);d=(rho-(R0-amp*(1-f)))*.62;d=np.maximum(d,-Y);d=np.maximum(d,Y-90)
    d=su(d,ell(p,(6.2,42,9.5),(6.0,17,6.0),rx=.10),7);d=su(d,ell(p,(-5.6,6,14.5),(3.6,2.6,5.5)),1.5) # joelho e ponta do pé
    # tronco
    c=ell(p,(0,103,-.2),(13.2,15.5,8.8));c=su(c,ell(p,(.6,88,0),(10.4,9,8)),5);c=su(c,cap(A,(0,115.5,-1.4),(14.5,113.2,-1.6),5.4,4.9),4.5);c=su(c,ell(A,(5.4,103.5,6.6),(5.2,5.0,3.6)),3.4)
    tc=np.arctan2(X,Z*1.3);v=Y-np.abs(X)*.9;c=c-.75*np.abs(np.sin(tc*6.5+.5*np.sin(Y*.25)+.4))**.7*np.clip((104-Y)/14,0,1)+.34*np.sin(v*.80)*np.clip((Y-101)/6,0,1)*np.clip((Z-1)/3,0,1);gola=np.sqrt((np.sqrt((X/1.15)**2+(Z+.6)**2)-6.6)**2+(Y-117.2+.30*Z)**2)-.85;c=su(c,gola,.5) # pregas que saem do cordão, pano no peito e gola
    d=su(d,c,3.0);y0=86.2+.5*np.sin(X*.3);tor=np.sqrt((np.sqrt((X-.4)**2+(Z*1.18)**2)-11.0)**2+(Y-y0)**2)-1.15;d=su(d,tor+.18*np.sin(th*46+Y),.45) # cordão
    d=su(d,lin([(2.4,86,9.8,1.0),(3.4,72,12.8,.95),(3.2,56,15.6,.9),(3.6,52,16.4,1.5)],p,.8),.5)
    # braços, mangas largas e mãos juntas
    m=lin([(15.4,112.6,-1.4,5.0),(19.4,95.5,3.6,5.2)],A,2);m=su(m,cap(A,(19.4,95.0,3.8),(6.6,103.2,12.6),5.0,3.9),2.4);fall=ell(A,(14.8,86.0,8.0),(2.6,14.5,7.0),ry=-.5,rz=.12);m=su(m,fall+.95*np.sin(Z*1.15+A[0]*.5+Y*.07),2.6)
    d=su(d,m,1.6);d=ss(d,ell(A,(6.0,102.0,13.4),(2.6,3.4,2.4)),.6);d=su(d,cap(A,(6.4,102.8,12.8),(2.4,106.2,15.0),2.0,1.7),.7)
    h=ell(A,(.95,111.4,16.4),(1.25,6.6,2.5),rx=-.16);h=su(h,ell(A,(1.5,108.0,14.2),(1.1,3.4,1.2),rx=.25),.5);h=h+np.where(Y>111,.13*np.cos(Z*3.4-Y*.55),0);d=np.minimum(d,h)
    d=su(d,cap(p,(0,116,-1),(0,127,1.4),4.3,3.8),2.6)
    # cabeça baixa
    q=b.rot(p,(0,126,1),rx=.30,rz=.07);H=(q[0],q[1]-136.4,q[2]-2.6);f_=rosto(H,.98)
    hair=ell(H,(0,2.6,-1.6),(8.9,9.2,9.6));hair=np.maximum(hair,-ell(H,(0,-3.2,8.6),(5.5,8.6,6.0)));at_=np.clip((-H[2]-np.abs(H[0])*.8+1)/3,0,1);fio=(H[2]+.40*(7-H[1])+.5*np.sin(H[1]*.55))*(1-at_)+(np.abs(H[0])*1.15+.4*np.sin(H[1]*.4))*at_;hair=hair+.34*np.sin(fio*2.15)+.17*np.sin(fio*4.6+1);hair=hair+.75*np.exp(-(H[0]/.75)**2)*(H[1]>2) # fios que descem da risca
    HA=(np.abs(H[0]),H[1],H[2]);lock=lin([(7.2,1.5,2.0,2.9),(8.6,-6,1.2,3.0),(8.4,-14,2.6,2.6)],HA,1.2);hair=su(hair,lock+.40*np.sin(HA[0]*2.6+H[1]*.45+H[2]*2.2),1.6);back=lin([(0,-2,-7,6.2),(0,-14,-8,5.6),(0,-25,-8.4,3.0)],H,3);hair=su(hair,back+.42*np.sin(H[0]*2.0+.6*np.sin(H[1]*.3)),2.4)
    d=np.minimum(su(d,f_,1.2),hair);d=su(d,hair,.4)
    d=su(d,cap(A,(5.2,112,-6.5),(8.5,117,-9.5),4.2,3.6),3) # onde a asa nasce
    return (b,np.maximum(d,121-Y),2600) if parte else (b,np.maximum(d,Y-123.5),4000)
def corpo():
    b=Barro((-17,-1.5,-6),(17,38,7),.19);p=(b.X,b.Y,b.Z);A=(np.abs(b.X),b.Y,b.Z);X,Y,Z=p
    d=ell(p,(0,23.6,.3),(3.5,4.3,2.1));d=su(d,ell(p,(.15,18.3,.2),(2.5,3.4,1.7)),1.6);d=su(d,ell(A,(1.7,25.0,1.3),(1.6,1.1,1.0)),.7)
    d=ss(d,ell(p,(0,20.8,2.1),(1.7,2.2,.7)),.6);d=d+np.where(Z>0,.10*np.cos((Y+np.abs(X)*.55)*3.6)*np.exp(-((Y-22.2)/1.7)**2)*(np.abs(X)>.35),0) # costelas
    arm=lin([(3.1,26.3,0,1.25),(8.6,28.5,-.2,.98),(14.0,31.4,-.3,.66),(15.6,32.1,-.2,.72)],A,.7);d=su(d,arm,1.0);d=su(d,ell(A,(6.0,27.7,0),(2.2,.95,1.05),rz=.40),.5);d=np.minimum(d,ell(A,(15.9,32.4,.2),(1.2,.75,.42),rz=.3))
    # pernas juntas, joelhos dobrados para o lado
    d=su(d,lin([(1.15,16.0,.3,1.75),(1.55,9.6,2.0,1.25),(1.0,3.2,.5,.80),(.8,.6,1.4,.62)],(X,Y,Z),.7),.9);d=su(d,lin([(-1.15,16.0,.3,1.75),(-.6,9.4,2.3,1.25),(-.1,3.2,.9,.80),(.2,.5,1.9,.62)],p,.7),.6)
    # pano da cintura
    c=ell(p,(0,15.8,.35),(3.0,2.5,2.25));c=c+.17*np.sin(Y*3.2+X*1.6+Z)+.06*np.sin(Y*7+X*3);k=lin([(2.4,16.9,.8,1.1),(3.0,14.6,1.2,1.15),(3.1,12.4,1.3,1.0)],p,.4,sq=(1,1,.8));c=su(c,k+.17*np.sin(X*5.5+Y*.4),.5);d=np.minimum(d,c)
    d=su(d,cap(p,(0,26.6,.2),(.5,29.0,1.0),1.05,.95),.6)
    q=b.rot(p,(.4,28.6,.8),rx=.55,rz=-.42);H=(q[0]-.4,q[1]-31.3,q[2]-1.0);f=rosto(H,.235);hr=ell(H,(0,.5,-.45),(2.05,2.15,2.15));hr=np.maximum(hr,-ell(H,(0,-.7,2.1),(1.2,1.9,1.4)));hr=su(hr,lin([(1.6,.2,.2,.75),(1.7,-1.8,.3,.7),(1.3,-3.4,.9,.45)],(np.abs(H[0]),H[1],H[2]),.3),.4);hr=cabelo(hr,H,.10);beard=ell(H,(0,-1.75,1.15),(.95,1.0,.75));f=su(f,beard+.05*np.sin(H[0]*9),.2)
    cr=np.sqrt((np.sqrt(H[0]**2+(H[2]+.2)**2)-2.05)**2+(H[1]-1.15)**2)-.30;cr=cr+.10*np.sin(np.arctan2(H[0],H[2])*16+H[1]*4);return b,np.minimum(d,np.minimum(f,np.minimum(hr,cr))),2300
def asa(h=.42):
    """Asa fechada em relevo: a mais alta das penas vence em cada ponto, então não sobra fresta nem divisória. Quatro fileiras, da ponta para o osso."""
    b=Barro((-9,-92,-4.2),(50,46,4.2),h) if h>.2 else Barro((-9,-92,0),(50,46,.02),h);U,V=b.X[:,:,0],b.Y[:,:,0];H=np.full_like(U,-9.)
    osso=np.array([(-3,-6),(2,10),(9,24),(18,34),(27,36),(35,30),(41,18),(44,4)],'f4');k=np.linspace(0,len(osso)-1,60);from scipy.interpolate import make_interp_spline as sp;C=sp(np.arange(len(osso)),osso)(k)
    at=lambda t:np.array([np.interp(t*59,np.arange(60),C[:,i]) for i in (0,1)])
    def pena(o,a,L,W,z,q=1.,curva=0.):
        nonlocal H
        dx,dy=np.sin(a),-np.cos(a);x,y=U-o[0],V-o[1];s=(x*dx+y*dy)/L;e=x*-dy+y*dx-curva*L*np.clip(s,0,1)**2
        w=W*np.clip(.62+.55*np.clip(s,0,1),0,1)*np.sqrt(np.clip(1-np.clip((s-.80)/.20,0,1)**2.2,0,1));n=e/np.maximum(w,.01);m=(s>-.05)&(s<1)&(np.abs(n)<1)
        h=z+q*(.46*(1-np.abs(n)**2.2)+.30*n)+.26*q*np.exp(-(e/.36)**2)*(s<.93)-.045*q*np.abs(np.sin((s*L+np.abs(e)*1.6)*1.25))**6
        h=h-.35*np.clip(s,0,1);H=np.where(m,np.maximum(H,h),H)
    lerp=lambda a,b,t:a+(b-a)*t
    N=13
    for i in range(N):
        t=i/(N-1);o=at(.10+.88*t)+np.array([0,-5]);pena(o,lerp(-.10,.02,t)-.10*np.sin(t*3.1),lerp(46,92,t**.75)*(1-.10*max(0,t-.8)/.2),3.5,1.15,1.,lerp(.02,-.05,t))
    N=12
    for i in range(N):t=i/(N-1);pena(at(.08+.86*t)+np.array([0,-2]),lerp(-.08,.06,t),lerp(26,44,t),3.3,1.75,.95,-.02)
    N=13
    for i in range(N):t=i/(N-1);pena(at(.05+.88*t)+np.array([0,1]),lerp(-.06,.16,t),lerp(17,25,t),2.9,2.3,.85)
    for r,(L,W,z) in enumerate([(13,2.4,2.75),(8,2.1,3.05)]):
        N=16
        for i in range(N):t=(i+.5*r)/N;pena(at(.02+.95*t)+np.array([0,1.5]),lerp(-.05,.30,t),L,W,z,.7)
    P=np.stack([U,V],-1);d=np.min(np.stack([np.hypot(U-c[0],V-c[1])-(3.3-1.3*i/59) for i,c in enumerate(C)]),0);H=np.maximum(H,np.where(d<0,1.4+2.1*np.sqrt(np.clip(-d/3.3,0,1)),-9))
    if h<.2:return H
    H=gaussian_filter(np.maximum(H,.9),1.1)*(H>-5)-9.*(H<=-5);H=H[:,:,None];return b,np.where(H>-5,(np.abs(b.Z)-H)*.8,1.5),1500
def pele_da_asa(pasta,pedra):
    """As penas entram como relevo pintado: normal e claro-escuro tirados da mesma escultura, em alta. R = claro e escuro, G = matiz, B = quina gasta."""
    from PIL import Image
    H=asa(.115);fora=H<-5;from scipy.ndimage import distance_transform_edt as dt
    ix=dt(fora,return_distances=False,return_indices=True);H=H[tuple(ix)];g=lambda s:gaussian_filter(H,s)
    oc=np.clip((g(4)-H)/.55,0,1)*.55+np.clip((g(12)-H)/.9,0,1)*.45;quina=np.clip((H-g(3))/.16,0,1);F=gaussian_filter(H,.8);dx,dy=np.gradient(F,.115)
    W,A=512,1024;img=lambda a:np.asarray(Image.fromarray(np.flipud(a.T).astype('f4')).resize((W,A),Image.LANCZOS))
    P=np.asarray(Image.open(pedra).convert('RGB').resize((512,512),Image.LANCZOS),'f4')/255;P=np.concatenate([P,P],0);R=np.clip(.60+(P[:,:,0]-P[:,:,0].mean())*.42-img(np.clip(oc*1.5,0,1))*.70+img(quina)*.12,0,1)
    c=np.stack([R,.5+(P[:,:,1]-.5)*.5,np.clip(img(quina)*.7+P[:,:,2]*.3,0,1)],2);k=1.9;n=np.stack([-img(dx)*k,-img(dy)*k,np.ones((A,W))],2);n/=np.linalg.norm(n,axis=2,keepdims=True)
    Image.fromarray((c*255).astype('u1')).save(pasta+'/asa-cor.jpg',quality=88);Image.fromarray(((n*.5+.5)*255).astype('u1')).save(pasta+'/asa-normal.jpg',quality=88)
def grava(nome,b,d,n,out,dobra=None,extra=None,meio=False,ao=.16,agg=7):
    """Marching cubes, simplificação, sombra de cavidade e texto. meio=True: só a metade z>0, sem a tampa do corte (o jogo espelha)."""
    k0=int(np.argmin(np.abs(b.Z[0,0,:]))) if meio else 0;z0=float(b.Z[0,0,k0]);assert not meio or abs(z0)<1e-3,'a grade precisa ter um plano em z=0'
    v,t,_,_=measure.marching_cubes(d[:,:,k0:],0,spacing=(b.h,)*3);v=(v+b.lo+np.array([0,0,k0*b.h])).astype('f4') # a metade abre bem no plano do meio, sem degrau
    if meio:v[np.abs(v[:,2])<1e-3,2]=0
    V,T=v,t.astype('i4')
    for i in range(12): # o simplificador às vezes para no meio do caminho
        if len(T)>n*1.04:V,T=fs.simplify(V.astype('f4'),T.astype('i4'),1-n/len(T),agg=agg+i/4)
    if meio:V=V.copy();V[V[:,2]<b.h*.12,2]=0;T=T[~(V[T][:,:,2]==0).all(1)]
    R=np.random.default_rng(1).normal(size=(80,3));R/=np.linalg.norm(R,axis=1,keepdims=True);fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);vn=np.zeros_like(V)
    for k in range(3):np.add.at(vn,T[:,k],fn)
    vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-9;hit=np.zeros(len(V));tot=hit.copy();reach=float(np.ptp(V[:,1]))*ao
    for w in R:
        c=vn@w;w1=np.where(c[:,None]<0,-w,w);c=np.abs(c);free=np.ones(len(V))
        for s in np.linspace(b.h*1.5,reach,16):
            q=V+vn*b.h*.5+w1*s
            if meio:q=np.stack([q[:,0],q[:,1],np.abs(q[:,2])],1)
            free*=map_coordinates(d,((q-b.lo)/b.h).T,order=1,mode='nearest')>-b.h*.1
        hit+=c*free;tot+=c
    if dobra:V=dobra(V)
    a=np.clip((hit/np.maximum(tot,1e-6)-.05)/.85,0,1);lo=V.min(0);sz=float((V.max(0)-lo).max());q=np.round((V-lo)/sz*4095).astype('<u2');e=lambda a:base64.b64encode(a.tobytes()).decode()
    json.dump(dict(lo=[round(float(x),3) for x in lo],s=round(sz,4),v=e(q),i=e(T.astype('<u2')),k=e((a*255).astype('u1')),**(extra or {})),open(out,'w'));print(nome,len(V),len(T),V.min(0),V.max(0),round(len(open(out).read())/1024),'KB')
def em_volta(V): # fecha a asa em volta das costas
    V=V.copy();u,w=V[:,0].copy(),V[:,1].copy();V[:,2]+=-6*np.sin(np.clip(u/46,0,1)*2.2)+np.clip(-w/90,0,1)**1.6*4+np.clip(w/40,0,1)*2;return V
if __name__=='__main__':
    nome,out=sys.argv[1:3];b,d,n={'anjo':anjo,'rosto':lambda:anjo(1),'corpo':corpo,'asa':asa}[nome]();grava(nome,b,d,n,out,em_volta if nome=='asa' else None,extra=None)
    if nome=='asa' and len(sys.argv)>3:pele_da_asa(sys.argv[3],sys.argv[3]+'/pedra-cor.jpg')
