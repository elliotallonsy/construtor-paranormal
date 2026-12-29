"""Texturas dos móveis e objetos. Cada -cor.jpg guarda três desenhos: R = claro e escuro pintado (0,5 = a cor escolhida), G = variação de matiz, B = desgaste.
O jogo pinta com uma rampa: sombra puxada para o frio, meio na cor escolhida, luz puxada para o quente. Uso: python3 fazer_props.py PASTA [nomes]"""
import sys, os, numpy as np
from math import pi
from PIL import Image
from scipy import ndimage as nd
R=sys.argv[1].rstrip('/')+'/'; OUT=R+'props/'; os.makedirs(OUT,exist_ok=True); N=1024
Y,X=np.mgrid[0:N,0:N]; U=(X+.5)/N; V=1-(Y+.5)/N; W='wrap'
def noise(fx,fy,seed,oct=4,gain=.5):
    a=np.zeros((N,N)); amp=1; tot=0; rg=np.random.default_rng(seed)
    for o in range(oct):
        gx,gy=int(fx*2**o),int(fy*2**o)
        if gx>N//2 or gy>N//2: break
        g=rg.random((gy,gx)); x=np.arange(N)/N*gx; y=np.arange(N)/N*gy; xi,yi=x.astype(int),y.astype(int); u,v=x-xi,y-yi; u,v=u*u*(3-2*u),v*v*(3-2*v)
        G=lambda j,i:g[np.ix_(j%gy,i%gx)]
        a+=amp*((G(yi,xi)*(1-u)+G(yi,xi+1)*u)*(1-v)[:,None]+(G(yi+1,xi)*(1-u)+G(yi+1,xi+1)*u)*v[:,None]); tot+=amp; amp*=gain
    return a/tot
n0=lambda *a,**k:(noise(*a,**k)-.5)*2
sat=lambda a,lo=0,hi=1:np.clip((a-lo)/(hi-lo),0,1)
def ss(a,lo,hi): t=sat(a,lo,hi); return t*t*(3-2*t)
def warp(a,dx,dy): return nd.map_coordinates(a,[(Y+dy)%N,(X+dx)%N],order=1,mode='grid-wrap')
def brush(a,r=3): # filtro de pincelada (Kuwahara): junta o ruído em manchas com borda, como tinta
    k=r+1; m=nd.uniform_filter(a,k,mode=W); s=nd.uniform_filter(a*a,k,mode=W)-m*m; o=k//2+1; best=None
    for dy in (-o//1,o):
        for dx in (-o,o):
            M=np.roll(m,(dy,dx),(0,1)); S=np.roll(s,(dy,dx),(0,1))
            best=(M,S) if best is None else (np.where(S<best[1],M,best[0]),np.minimum(S,best[1]))
    return best[0]
def norm(v,mean=.5,std=.17): v=(v-v.mean())/v.std()*std+mean; return np.clip(v,.02,.98)
def save(name,val,hue,wear,h,k=1.0):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; gy=(np.roll(h,1,0)-np.roll(h,-1,0))*k; n=np.stack([-gx,-gy,np.ones_like(h)],2); n/=np.linalg.norm(n,axis=2,keepdims=True)
    f=lambda a:np.clip(a*255,0,255).astype('uint8')
    Image.fromarray(np.dstack([f(val),f(hue),f(wear)])).save(OUT+name+'-cor.jpg',quality=88,subsampling=0); Image.fromarray(f(n*.5+.5)).save(OUT+name+'-normal.jpg',quality=86)
def grunge(seed): return brush(norm(noise(7,7,seed,6,.62)+.35*noise(40,40,seed+1,3),.5,.2),2)
rndk=lambda k:np.modf(np.abs(np.sin(k*12.9898+4.1))*43758.5453)[0]
def grain(seed,rings=13,knots=3,flat=1.0): # veio no sentido x, com catedrais, nós, poros e fibras
    rg=np.random.default_rng(seed); w=.60*n0(1,2,seed,2)+.22*n0(2,6,seed+1,3)+.05*n0(6,40,seed+2,2); ph=V*rings+w*3.0; kn=np.zeros((N,N))
    for _ in range(knots):
        a,b,s=rg.random(),rg.random(),rg.uniform(.018,.034); dx=((U-a+.5)%1-.5)/2.6; dy=(V-b+.5)%1-.5; d=np.hypot(dx,dy)/s; ph+=np.sign(dy)*2.2*np.exp(-d*.62); kn=np.maximum(kn,np.exp(-(d*1.5)**2)); 
    f=ph%1; amp=.35+.65*rndk(np.floor(ph)); ring=1-amp*(.30*f+.70*ss(f,.55,.90)*(1-ss(f,.93,1)))
    fib=n0(5,170,seed+3,3); pore=ss(noise(26,340,seed+4,1),.70,.90)*ss(noise(3,9,seed+5),.30,.6); tone=n0(2,5,seed+6,2)
    v=.62*ring+.24*fib+.20*tone*flat-.42*pore-.75*kn; return v,ring,fib,pore,kn,tone
def madeira(): # tábua polida de móvel
    v,ring,fib,pore,kn,tone=grain(11,30,3); g=grunge(15); v=.55*brush(v,3)+.45*v; v=norm(v,.50,.185); sc=ss(noise(3,300,19,1),.955,.985)*ss(noise(4,6,20),.5,.7); v=np.clip(v+.20*sc,0,1)
    v=np.clip(.51+(v-.5)*.68,0,1); save('madeira',v,norm(.6*tone+.5*n0(2,12,21),.5,.18),g,nd.gaussian_filter(.5*ring+.5*fib-.8*pore-kn,.8,mode=W),1.6)
def tabuas(): # tampo rústico de cinco tábuas, com fresta, prego e quina comida
    n=5; k=np.floor(V*n); y=V*n-k; v=np.zeros((N,N)); h=np.zeros((N,N)); hue=np.zeros((N,N)); rg=np.random.default_rng(5)
    for i in range(n):
        a,ring,fib,pore,kn,tone=grain(40+i*9,24,2); m=k==i; s=int(rg.integers(N)); a=np.roll(a,s,1); v=np.where(m,norm(a,.5+rg.uniform(-.12,.12),.145),v); h=np.where(m,np.roll(.5*ring+.5*fib-.8*pore-kn,s,1),h); hue=np.where(m,rg.uniform(.25,.75)+.15*tone,hue)
    e=np.minimum(y,1-y)*(1/n)*N; e=e+4*n0(30,14,71,3); gap=1-ss(e,1.5,5); lip=ss(e,4,8)*(1-ss(e,9,20)); v=.5*brush(v,3)+.5*v; v=v*(1-.85*gap)+.20*lip*ss(noise(18,18,72),.35,.6)
    nl=np.zeros((N,N))
    for i in range(n):
        for a in (.06,.56):
            for dd in (.28,.72): d=np.hypot((U-a+.5)%1-.5,V-(i+dd)/n)*N; nl=np.maximum(nl,1-ss(d,5,7.5)); v=np.where((d>7)&(d<13),v*.72,v)
    v=np.where(nl>.5,.16,v); save('tabuas',np.clip(v,.02,.98),hue,grunge(75),nd.gaussian_filter(h*.6-4*gap-1.5*nl,1,mode=W),1.5)
def couro(): # couro velho: grão de seixo, vincos e brilho de uso
    rg=np.random.default_rng(3); pts=rg.random((5200,2))*N; P=np.concatenate([pts+[a*N,b*N] for a in (-1,0,1) for b in (-1,0,1)]); from scipy.spatial import cKDTree; d,i=cKDTree(P).query(np.stack([X.ravel(),Y.ravel()],1),k=2); c=(d[:,1]-d[:,0]).reshape(N,N); cell=ss(c,.6,4.5)
    big=n0(4,4,83,4); f=np.abs(noise(5,5,84,4)-.5); cr=(np.exp(-f*62)+.5*np.exp(-np.abs(noise(9,7,85,4)-.5)*85))*ss(noise(4,4,851),.40,.62); worn=ss(noise(5,5,86,5),.52,.74); v=.26*cell+.26*big-.46*cr+.40*worn*ss(noise(60,60,87,2),.35,.6)
    v=.45*brush(v,2)+.55*v; save('couro',norm(v,.48,.165),norm(big+.5*n0(9,9,88),.5,.17),grunge(89),nd.gaussian_filter(1.1*cell-1.7*cr,1,mode=W),1.1)
def capitone(): # gomo com botão: luz pintada em cima, sombra funda na dobra
    n=6; a,b=U*n+V*n,U*n-V*n; i,j=np.round(a),np.round(b); da,db=np.abs(a-i),np.abs(b-j); bt=np.hypot(da,db); p=np.sqrt(np.abs(np.sin(a*pi)*np.sin(b*pi))); h=p*46; h=nd.gaussian_filter(h,2,mode=W); gy=np.roll(h,1,0)-np.roll(h,-1,0); gy=nd.gaussian_filter(gy,2,mode=W)
    v=.10+.55*p**.8-.05*gy; hot=np.exp(-(((a%1)-.5-.15)**2+((b%1)-.5+.15)**2)/.022); v+=.34*hot; v+=.10*n0(4,4,92,4)+.05*n0(150,150,93,1); v=np.where(bt<.085,.62-.55*sat(bt/.085)**2,v); v=np.where((bt>=.085)&(bt<.15),v*.55,v)
    save('capitone',np.clip(norm(v,.47,.20),.02,.98),norm(n0(3,3,94),.5,.12),grunge(95),np.where(bt<.085,h+10,h),.5)
def tecido(): # trama grossa com dobras largas e fio puxado
    n=88; x,y=(U*n)%1,(V*n)%1; q=(np.floor(U*n)+np.floor(V*n))%2; w=np.where(q==0,np.sin(x*pi)**.7*(.65+.35*np.sin(y*pi)),np.sin(y*pi)**.7*(.65+.35*np.sin(x*pi))); yn=np.where(q==0,noise(88,6,101,1),noise(6,88,102,1)); fold=n0(3,4,103,3); st=ss(noise(4,4,104,5),.56,.72)
    v=.48*w+.36*(yn-.5)+.24*fold-.08*st+.10*n0(12,12,105); save('tecido',norm(.35*brush(v,2)+.65*v,.5,.125),norm(st+fold*.4,.5,.09),grunge(106),1.2*w+6*nd.gaussian_filter(fold,8,mode=W),.9)
def pedra(): # pedra talhada: manchas, lascas, rachas e poros
    m=n0(4,4,111,6,.58); f=np.abs(noise(4,4,112,6)-.5); cr=np.exp(-f*95)*ss(noise(3,3,113),.42,.62); chip=ss(noise(18,18,114,4,.6),.66,.73)*ss(noise(4,4,1141),.42,.62); po=ss(noise(130,130,115,1),.80,.95); tool=n0(90,18,116,2); v=.44*m-.85*cr-.24*chip-.32*po+.05*tool+.16*n0(40,40,117,3)
    ed=nd.gaussian_filter(chip,1.5,mode=W); v+=.55*np.clip(np.roll(ed,-3,0)-ed,0,1); v=.6*brush(v,3)+.4*v; save('pedra',norm(v,.52,.125),norm(n0(3,3,118)+.5*m,.5,.17),grunge(119),nd.gaussian_filter(-2.2*cr-2.4*chip-1.3*po+.15*tool+1.2*m,1,mode=W),1.5)
def pintura(): # tinta velha: pincelada, escorrido, craquelado
    st=n0(120,5,121,3); fl=n0(4,5,122,5); run=ss(noise(60,3,123,3),.60,.78)*ss(noise(3,5,124),.4,.62); f=np.abs(noise(16,16,125,3)-.5); ck=np.exp(-f*120)*ss(noise(4,4,126),.50,.66); mn=n0(26,26,128,4); v=.05*st+.20*fl+.24*mn-.06*run-.30*ck; v=.6*brush(v,3)+.4*v; save('pintura',norm(v,.52,.070),norm(fl+run,.5,.15),grunge(127),nd.gaussian_filter(.25*st+.5*mn-1.6*ck,1,mode=W),1.0)
def metal(): # metal batido e manuseado: escovado, risco claro, mancha escura
    br=n0(4,220,131,3); pat=n0(5,5,132,6,.58); rg=np.random.default_rng(7); sc=np.zeros((N,N))
    for _ in range(90):
        x,y,a,L=rg.random()*N,rg.random()*N,rg.normal(0,.6),rg.uniform(20,170); t=np.linspace(0,L,int(L*1.5)); sc[(y+np.sin(a)*t).astype(int)%N,(x+np.cos(a)*t).astype(int)%N]=rg.uniform(.4,1)
    sc=nd.gaussian_filter(sc,.7,mode=W)*1.8; pit=ss(noise(70,70,133,2),.74,.88); dim=nd.gaussian_filter(n0(34,34,136,2),3,mode=W); v=.42*pat+.26*dim+.42*sc-.06*pit; save('metal',norm(.5*brush(v,3)+.5*v,.50,.095),norm(pat+.4*n0(9,9,134),.5,.12),grunge(135),nd.gaussian_filter(1.6*dim-.8*pit-sc,1,mode=W),1.0)
def ferro(): # ferro fundido e plástico duro: grão fino e mancha suave
    a=n0(5,5,181,5,.55); g=nd.gaussian_filter(np.random.default_rng(182).random((N,N))-.5,1.3,mode=W); g/=g.std(); v=.5*a+.10*g; save('ferro',norm(.4*brush(v,3)+.6*v,.50,.10),norm(a,.5,.12),grunge(183),nd.gaussian_filter(.5*g+.4*a,.8,mode=W),1.1)
def vidro(): # garrafa: V dá a volta; dois reflexos em pé, borda escura, nível do líquido fica por conta da cor
    q=V; hot=np.exp(-((q-.22)/.030)**2)*(.75+.25*n0(6,3,185))+.55*np.exp(-((q-.31)/.012)**2)+.35*np.exp(-((q-.72)/.05)**2); v=.34+.62*hot+.05*n0(3,4,186); save('vidro',np.clip(v,.03,.98),norm(n0(3,3,187),.5,.08),grunge(188),n0(3,3,189)*2,.5)
def fosco(): # capa de livro, plástico, cera, papelão: mancha pintada e borda gasta
    a=n0(5,5,141,6,.6); b=n0(60,60,142,2); f=ss(noise(9,9,143,4),.60,.75); v=.42*a+.22*b+.12*f; save('fosco',norm(.6*brush(v,3)+.4*v,.5,.085),norm(a,.5,.16),grunge(144),nd.gaussian_filter(b*.6+a,1,mode=W),.9)
def papel(): # pergaminho: fibra, mancha de umidade com anel, dobra
    a=n0(4,4,151,5,.6); s=noise(3,3,152,5); ring=np.exp(-np.abs(s-.56)*85); st=ss(s,.56,.60); fi=ss(noise(40,220,153,1),.78,.95); fold=np.minimum(np.abs(U-.5),np.abs(V-.5))*N; fd=np.exp(-fold/3); v=.45*a-.22*ring-.12*st-.14*fi-.22*fd+.10*np.roll(fd,4,0); save('papel',norm(v,.56,.12),norm(st*.6+a*.6,.5,.10),grunge(154),nd.gaussian_filter(a*2-fd,1,mode=W),.8)
def vime(): # palha trançada
    n=20; m=28; x,y=(U*n)%1,(V*m)%1; q=(np.floor(U*n)+np.floor(V*m))%2; hx=np.sin(np.where(q==0,(x*.9+.05),((x+.0)))*pi); up=np.where(q==0,1,0); b=np.sin(y*pi)**.6; v=b*(np.where(q==0,.45+.55*np.sin(x*pi)**.8,.40*np.abs(np.cos(x*pi))**1.2+.05)); fi=n0(30,220,161,2); t=noise(20,28,162,1); v=.95*v+.16*fi+.30*(t-.5); save('vime',norm(v,.47,.22),norm(t,.5,.2),grunge(163),nd.gaussian_filter(v*9,1,mode=W),.8)
def tijolo(): # tijolo de lareira: fuligem e massa clara
    r=np.floor(V*16); y=V*16-r; x=U*6+.5*(r%2); c=np.floor(x)%6; fx=x-np.floor(x); rnd=np.modf(np.abs(np.sin(r*12.9898+c*78.233))*43758.5453)[0]; e=np.minimum(np.minimum(fx,1-fx)*170,np.minimum(y,1-y)*64)+4*n0(40,40,171,3); g=ss(e,3,7); v=np.where(g>.5,.42+.42*(rnd-.3)+.20*n0(20,20,172,4),.74+.10*n0(50,50,173)); v=v+.22*ss(e,6,9)*(1-ss(e,10,16))-.30*(1-g)*ss(e,-2,3); save('tijolo',np.clip(.5*brush(v,2)+.5*v,.03,.97),np.where(g>.5,rnd,.95),grunge(174),nd.gaussian_filter(g*6+n0(60,60,175),1.2,mode=W),1.0)
def folhas(): # corte de livro fechado: folhas empilhadas, umas mais escuras, umidade leve
    y=V*46; r=np.floor(y); f=y-r; tone=np.modf(np.abs(np.sin(r*12.9898))*43758.5453)[0]; wav=n0(3,40,191,3); v=.52+.30*(tone-.5)+.16*wav-.30*ss(np.abs(f-.5),.34,.5)-.22*ss(noise(4,3,192,4),.62,.8); save('folhas',norm(v,.55,.15),norm(n0(3,3,193,4),.5,.08),grunge(194),nd.gaussian_filter(-6*ss(np.abs(f-.5),.3,.5)+wav*3,1,mode=W),1.0)
# ── Tapetes: desenhados nó por nó (cada nó = 4 pixels), com quatro espelhos, tinta que varia por faixa, área rala e franja ──
from PIL import ImageDraw
MAD,NAVY,IVO,OURO,SAL,FERR,PRET=(104,34,32),(30,36,56),(182,164,128),(150,112,62),(84,92,74),(136,66,42),(26,20,22)
def flor(d,x,y,r,a,b,c,n=8,rot=0): # roseta: pétalas com contorno, miolo claro
    for k in range(n):
        t=rot+k*2*pi/n; px,py=x+np.cos(t)*r*.62,y+np.sin(t)*r*.62; q=r*.44
        d.ellipse([px-q-1,py-q-1,px+q+1,py+q+1],fill=PRET)
    for k in range(n):
        t=rot+k*2*pi/n; px,py=x+np.cos(t)*r*.62,y+np.sin(t)*r*.62; q=r*.44; d.ellipse([px-q,py-q,px+q,py+q],fill=a if k%2 else b)
    q=r*.42; d.ellipse([x-q-1,y-q-1,x+q+1,y+q+1],fill=PRET); d.ellipse([x-q,y-q,x+q,y+q],fill=c)
def folha(d,x,y,t,L,c): # folha com ponta e nervura
    ux,uy=np.cos(t),np.sin(t); nx,ny=-uy,ux; P=[(x,y),(x+ux*L*.4+nx*L*.24,y+uy*L*.4+ny*L*.24),(x+ux*L,y+uy*L),(x+ux*L*.4-nx*L*.24,y+uy*L*.4-ny*L*.24)]; d.polygon(P,fill=c,outline=PRET); d.line([x,y,x+ux*L*.7,y+uy*L*.7],fill=PRET)
def lobo(cx,cy,rx,ry,n,amp,pw=.7,m=240): return [(cx+np.cos(t)*rx*(1-amp+amp*abs(np.cos(n*t/2))**pw),cy+np.sin(t)*ry*(1-amp+amp*abs(np.cos(n*t/2))**pw)) for t in np.linspace(0,2*pi,m,endpoint=False)]
def ramo(d,P,c,fl,rg,cs): # galho em curva com folhas e botões
    d.line(P,fill=c,width=1)
    for i in range(3,len(P)-1,4):
        (x0,y0),(x1,y1)=P[i-1],P[i+1]; t=np.arctan2(y1-y0,x1-x0); folha(d,*P[i],t+(1 if i//4%2 else -1)*.95,5+rg.random()*2,fl[i%len(fl)])
def espiral(x,y,r,t0,voltas,sg,m=34): return [(x+np.cos(t0+sg*q*voltas*2*pi)*r*(1-q*.86),y+np.sin(t0+sg*q*voltas*2*pi)*r*(1-q*.86)) for q in np.linspace(0,1,m)]
def tecer(im,nome,seed,franja=True,puido=.55):
    a=np.asarray(im,float)/255; h,w=a.shape[:2]; rg=np.random.default_rng(seed); K=4; H,Wd=h*K,w*K
    def nz(fx,fy,s,o=4):
        g=np.random.default_rng(s); z=np.zeros((h,w)); A=1; T=0
        for k in range(o): q=g.random((max(2,int(fy*2**k))+1,max(2,int(fx*2**k))+1)); z+=A*nd.zoom(q,(h/q.shape[0],w/q.shape[1]),order=1,grid_mode=True,mode='nearest')[:h,:w]; T+=A; A*=.55
        return z/T
    faixa=np.repeat(nd.gaussian_filter1d(rg.random(h),2.2)[:,None],w,1); faixa=(faixa-.5)*1.5; no=rg.random((h,w))
    a=a*(1+.34*faixa+.26*(no-.5))[...,None]; quente=(nz(3,4,seed+1)-.5)[...,None]*np.array([.16,.02,-.12]); a=a*(1+quente*1.6)
    p=ss(nz(4,5,seed+2,5),.56,.74)*puido*(.55+.45*no); urd=np.array([.56,.49,.37])*(.86+.24*rg.random((h,w)))[...,None]; a=a*(1-p[...,None])+urd*p[...,None]
    es=ss(nz(3,3,seed+3),.55,.75)[...,None]; a=a*(1-.30*es*np.array([.8,1,1.05]))
    b=np.repeat(np.repeat(a,K,0),K,1); y,x=np.mgrid[0:H,0:Wd]; fx,fy=(x%K)/K-.375,(y%K)/K-.375; nk=1-.55*(fx**2+fy**2)*3; tr=.93+.07*np.sin((x/K+(y//K)*.5)*2*pi)
    b=b*(nk*tr)[...,None]; b=nd.gaussian_filter(b,(.7,.7,0))
    if franja:
        F=26; r2=np.random.default_rng(seed+7); cor=np.array([.66,.59,.45])
        for lado in (0,1):
            f=np.zeros((F,Wd,3))+.05
            for i in range(0,Wd,7):
                L=int(F*(.55+.45*r2.random())); c=cor*(.7+.4*r2.random()); f[F-L:,i:i+5]=c; f[F-L:,i+5:i+7]=c*.45
            b[:F]=f if lado==0 else b[:F]; 
            if lado: b[-F:]=f[::-1]
    Image.fromarray((np.clip(b*1.38,0,1)*255).astype('uint8')).save(R+'antigo/'+nome+'.jpg',quality=86)
def tapete(nome,campo,med,barra,claro,seed,w=192,h=284):
    im=Image.new('RGB',(w,h),campo); d=ImageDraw.Draw(im); rg=np.random.default_rng(seed); cx,cy=w/2,h/2
    B=[(0,PRET),(2,FERR),(4,OURO),(6,PRET),(7,claro),(13,PRET),(14,barra),(34,PRET),(35,claro),(41,PRET),(42,OURO),(44,PRET),(45,campo)]
    for o,c in B: d.rectangle([o,o,w-1-o,h-1-o],fill=c)
    for o,c,q in ((7,MAD,6),(35,NAVY,6)): # frisos: dente de serra e contas
        for i in range(o,w-o,q): d.polygon([(i,o),(i+q-1,o),(i+q/2,o+4)],fill=c); d.polygon([(i,h-1-o),(i+q-1,h-1-o),(i+q/2,h-5-o)],fill=c)
        for i in range(o,h-o,q): d.polygon([(o,i),(o,i+q-1),(o+4,i+q/2)],fill=c); d.polygon([(w-1-o,i),(w-1-o,i+q-1),(w-5-o,i+q/2)],fill=c)
    m=24; nx,ny=5,8 # barra grande: roseta, folha, roseta
    for k in range(nx+1):
        x=m+(w-2*m)*k/nx
        for y in (m,h-1-m):
            if k<nx: X=x+(w-2*m)/nx/2; d.line([x,y,x+(w-2*m)/nx,y],fill=SAL); folha(d,X-7,y-3,.35,9,SAL); folha(d,X+7,y+3,pi+.35,9,FERR)
            flor(d,x,y,7,claro,FERR if k%2 else MAD,OURO)
    for k in range(ny+1):
        y=m+(h-2*m)*k/ny
        for x in (m,w-1-m):
            if k<ny: Yy=y+(h-2*m)/ny/2; d.line([x,y,x,y+(h-2*m)/ny],fill=SAL); folha(d,x+3,Yy-7,pi/2+.35,9,SAL); folha(d,x-3,Yy+7,-pi/2+.35,9,FERR)
            flor(d,x,y,7,claro,FERR if k%2 else MAD,OURO)
    # campo: um quarto com arabescos, depois espelhado
    q=im.crop((0,0,w//2,h//2)); e=ImageDraw.Draw(q)
    for (x,y,r,t,v,sg) in ((64,60,17,0,1.35,1),(84,84,15,2.4,1.3,-1),(58,98,14,1.2,1.3,1),(82,116,13,4,1.2,-1),(56,130,13,.6,1.25,1)):
        P=espiral(x,y,r,t,v,sg); ramo(e,P,OURO,[SAL,claro,FERR],rg,None); flor(e,*P[-1],5,claro,FERR,PRET,6)
    for _ in range(26):
        x,y=rg.uniform(48,94),rg.uniform(48,138); flor(e,x,y,2.6,claro,OURO,MAD,5)
    e.polygon([(45,45),(84,45)]+[(84-39*np.sin(t)*(1+.10*np.sin(t*9)),45+54*(1-np.cos(t))*(1+.08*np.sin(t*9))) for t in np.linspace(0,pi/2,40)]+[(45,99)],fill=med,outline=OURO)
    ramo(e,espiral(58,59,11,.8,1.1,1,26),claro,[SAL,FERR],rg,None); flor(e,58,59,5,claro,FERR,OURO,7)
    im.paste(q,(0,0)); f=q.transpose(Image.FLIP_LEFT_RIGHT); im.paste(f,(w//2,0)); im.paste(im.crop((0,0,w,h//2)).transpose(Image.FLIP_TOP_BOTTOM),(0,h//2)); d=ImageDraw.Draw(im)
    for rx,ry,c,n,am in ((50,78,OURO,16,.10),(48,76,PRET,16,.10),(47,75,med,16,.10),(36,56,OURO,12,.13),(35,55,PRET,12,.13),(34,54,campo,12,.13),(20,28,OURO,8,.18),(19,27,claro,8,.18)): d.polygon(lobo(cx,cy,rx,ry,n,am),fill=c)
    for s in (-1,1): d.polygon([(cx,cy+s*98),(cx-9,cy+s*86),(cx,cy+s*74),(cx+9,cy+s*86)],fill=med,outline=OURO); flor(d,cx,cy+s*86,4,claro,FERR,OURO,6)
    for k in range(16): t=k*pi/8; flor(d,cx+np.cos(t)*40.5,cy+np.sin(t)*64,3.4,claro,FERR,OURO,6)
    for k in range(8): t=k*pi/4+pi/8; folha(d,cx+np.cos(t)*19,cy+np.sin(t)*30,t,12,SAL if k%2 else FERR); flor(d,cx+np.cos(t-pi/8)*26,cy+np.sin(t-pi/8)*40,3.6,claro,OURO,MAD,6)
    flor(d,cx,cy,13,med,MAD,OURO,10); flor(d,cx,cy,5,claro,OURO,PRET,6)
    tecer(im,nome,seed)
def corredor():
    w,h=108,432; im=Image.new('RGB',(w,h),MAD); d=ImageDraw.Draw(im)
    for o,c in ((0,PRET),(2,OURO),(4,PRET),(5,NAVY),(17,PRET),(18,OURO),(20,PRET),(21,MAD)): d.rectangle([o,o,w-1-o,h-1-o],fill=c)
    for i in range(11,h-10,12):
        for x in (11,w-12): flor(d,x,i,4,IVO,FERR,OURO,6)
    for i in range(23,w-20,12):
        for y in (11,h-12): flor(d,i,y,4,IVO,FERR,OURO,6)
    for k in range(6):
        cy=54+k*64.8; cx=w/2
        for r,c in ((30,PRET),(29,OURO),(27,PRET),(26,NAVY if k%2 else (120,52,38)),(17,OURO),(16,MAD)): d.polygon([(cx,cy-r),(cx+r*.92,cy),(cx,cy+r),(cx-r*.92,cy)],fill=c)
        flor(d,cx,cy,9,IVO,FERR,OURO,8)
        for s in (-1,1):
            for u in (-1,1): folha(d,cx+s*24,cy+u*22,np.arctan2(u,s),9,SAL); flor(d,cx+s*24,cy+u*22,4,IVO,OURO,MAD,6)
    tecer(im,'tapete-corredor',31)
def redondo():
    w=236; im=Image.new('RGB',(w,w),PRET); d=ImageDraw.Draw(im); c=w/2; E=lambda r,f:d.ellipse([c-r,c-r,c+r,c+r],fill=f)
    for r,f in ((117,PRET),(115,OURO),(112,PRET),(111,NAVY),(88,PRET),(87,IVO),(81,PRET),(80,OURO),(78,PRET),(77,(96,40,36))): E(r,f)
    for k in range(48): t=k*pi/24; d.polygon([(c+np.cos(t-.05)*87,c+np.sin(t-.05)*87),(c+np.cos(t+.05)*87,c+np.sin(t+.05)*87),(c+np.cos(t)*82,c+np.sin(t)*82)],fill=MAD)
    for k in range(20):
        t=k*pi/10; flor(d,c+np.cos(t)*99.5,c+np.sin(t)*99.5,7.5,IVO,FERR if k%2 else MAD,OURO); folha(d,c+np.cos(t+.11)*103,c+np.sin(t+.11)*103,t+pi/2+.5,9,SAL); folha(d,c+np.cos(t+.11)*95,c+np.sin(t+.11)*95,t+pi/2-.5,9,FERR)
    rg=np.random.default_rng(2)
    for k in range(10):
        t=k*pi/5; s=1 if k%2 else -1; ramo(d,espiral(c+np.cos(t)*60,c+np.sin(t)*60,13,t,1.2,s,28),OURO,[SAL,IVO,FERR],rg,None); flor(d,c+np.cos(t)*60,c+np.sin(t)*60,5,IVO,FERR,OURO,7)
    for r,f,n,a in ((46,OURO,10,.16),(44.5,PRET,10,.16),(43.5,NAVY,10,.16),(26,OURO,8,.2),(25,IVO,8,.2)): d.polygon(lobo(c,c,r,r,n,a),fill=f)
    for k in range(10): t=k*pi/5; flor(d,c+np.cos(t)*33,c+np.sin(t)*33,4.4,IVO,FERR,OURO,6)
    flor(d,c,c,15,MAD,FERR,OURO,10); flor(d,c,c,5,IVO,OURO,PRET,6)
    tecer(im,'tapete-redondo',17,franja=False)
def tapetes(): tapete('tapete-vermelho',MAD,NAVY,NAVY,IVO,5); tapete('tapete-claro',(170,152,116),(96,42,38),(98,44,38),(196,180,146),9); corredor(); redondo()
F=dict(ferro=ferro,vidro=vidro,tapetes=tapetes,folhas=folhas,madeira=madeira,tabuas=tabuas,couro=couro,capitone=capitone,tecido=tecido,pedra=pedra,pintura=pintura,metal=metal,fosco=fosco,papel=papel,vime=vime,tijolo=tijolo)
if __name__=='__main__':
    for k in (sys.argv[2:] or F): F[k](); print(k)
