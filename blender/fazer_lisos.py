"""Segunda mão nos acabamentos que estavam lisos demais: relevo, variação de peça para peça e brilho que muda, sem encardir.
Uso: python3 fazer_lisos.py PASTA_DO_PROJETO PASTA_COM_AS_VERSÕES_ANTIGAS [saida das médias .json]   (papéis de parede, ladrilho antigo e meia parede partem do desenho antigo)"""
import sys,json,numpy as np
from math import pi
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
R,O=[a.rstrip('/')+'/' for a in sys.argv[1:3]];N=1024;avg={}
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,0,None)**(1/2.4)-.055)
def noise(fx,fy,seed,oct=4,gain=.5):
    a=np.zeros((N,N));amp=1;tot=0;rg=np.random.default_rng(seed)
    for o in range(oct):
        gx,gy=int(fx*2**o),int(fy*2**o)
        if gx>N//2 or gy>N//2:break
        g=rg.random((gy,gx));x=np.arange(N)/N*gx;y=np.arange(N)/N*gy;xi,yi=x.astype(int),y.astype(int);u,v=x-xi,y-yi;u,v=u*u*(3-2*u),v*v*(3-2*v);G=lambda j,i:g[np.ix_(j%gy,i%gx)]
        a+=amp*((G(yi,xi)*(1-u)+G(yi,xi+1)*u)*(1-v)[:,None]+(G(yi+1,xi)*(1-u)+G(yi+1,xi+1)*u)*v[:,None]);tot+=amp;amp*=gain
    return a/tot-.5
blur=lambda a,s:gaussian_filter(a,s,mode='wrap')
Y,X=np.mgrid[0:N,0:N];U=(X+.5)/N;V=1-(Y+.5)/N
rnd=lambda *k:np.modf(np.abs(np.sin(sum(np.asarray(a)*c for a,c in zip(k,(12.9898,78.233,37.719))))*43758.5453))[0]
sm=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
def amostra(a,dx,dy): # lê a textura deslocada (cada peça pega um pedaço diferente)
    return a[(Y+(dy*N).astype(int))%N,(X+(dx*N).astype(int))%N]
def veios(seed,f=3,w=26): # veios de mármore: cristas de ruído torcido
    a=noise(f,f,seed,5);b=noise(f*2,f*2,seed+1,5);v=np.exp(-np.abs(a+.35*b)*w);fina=np.exp(-np.abs(noise(f*3,f*3,seed+2,5)+.3*a)*w*2.4);return v*(.35+1.3*np.clip(b+.5,0,1)),fina
def pedrinhas(nx,ny,seed,jit=.9): # Voronoi periódico: número da pedra, distância até a borda (0 a 1) e centro
    rg=np.random.default_rng(seed);i,j=np.meshgrid(np.arange(nx),np.arange(ny));P=np.stack([(i.ravel()+.5+(rg.random(nx*ny)-.5)*jit)/nx,(j.ravel()+.5+(rg.random(nx*ny)-.5)*jit)/ny],1)
    d,k=cKDTree(P,boxsize=1.).query(np.stack([(X.ravel()+.5)/N,(Y.ravel()+.5)/N],1),k=2);e=(d[:,1]-d[:,0])*nx;return k[:,0].reshape(N,N),e.reshape(N,N),rg.random((nx*ny,4)),P
def grava(nome,c,h,W,H,rough,ao=1.,mask=None,cinza=False,wall=True,neutro=True,ref=None):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*W/N);dy=(np.roll(h,1,0)-np.roll(h,-1,0))/(2*H/N);n=np.stack([-dx,-dy,np.ones_like(h)],2);n/=np.linalg.norm(n,axis=2,keepdims=True)
    occ=np.clip(1-ao*np.clip(blur(h,4)-h,0,None)/.004,.4,1);c=np.asarray(c,float);c=c if c.ndim==3 else np.repeat(c[...,None],3,2);c=np.clip(c*occ[...,None]*(.42 if neutro else 1),0,1)
    m=np.ones((N,N),bool) if mask is None else mask;A=c[m].mean(0);avg[nome]=[round(float(x),5) for x in A];s=lambda a,k,q:Image.fromarray(np.clip(a*255,0,255).astype('uint8')).save(R+nome+'-'+k+'.jpg',quality=q,subsampling=0)
    r=np.repeat(np.clip(rough+np.zeros((N,N)),.04,1)[...,None],3,2)
    if not cinza:r[...,2]=m
    s(srgb(c),'cor',87);s(n*.5+.5,'normal',87);s(r,'aspereza',82);t=Image.fromarray((np.clip(srgb(np.clip(c/A*.62 if neutro else c*1.0,0,1)),0,1)*255).astype('uint8'))
    if neutro and nome.split('/')[0] in('americano','antigo'):(t.resize((320,256)) if wall else t.crop((0,0,N*2//3,N*2//3)).resize((256,256))).save(R+'miniaturas/'+nome.split('/')[1]+'.jpg',quality=80)
    mini=R+'miniaturas/'+nome.split('/')[1]+'.jpg'
    if not neutro or nome.startswith('acab'): # miniatura com o mesmo brilho da antiga
        try:v=np.asarray(Image.open(O+'miniaturas/'+nome.split('/')[1]+'.jpg').convert('RGB'),float);w=Image.fromarray((srgb(c)*255).astype('uint8'));w=np.asarray((w if wall and 'piso' not in nome and 'rua' not in nome else w.crop((0,0,N*2//3,N*2//3))).resize(v.shape[1::-1]),float);w=w*v.mean((0,1))/w.mean((0,1));Image.fromarray(np.clip(w,0,255).astype('uint8')).save(mini,quality=80)
        except FileNotFoundError:print('sem miniatura',mini)
    print(nome,avg[nome],c.std().round(3))
def antiga(nome):
    f=lambda k:np.asarray(Image.open(O+nome+'-'+k+'.jpg').convert('RGB'),float)/255;return lin(f('cor')),f('aspereza')
q=lambda n,m=None:((U*n)%1,(V*(m or n))%1,np.floor(U*n),np.floor(V*(m or n)))
borda=lambda a,b,wa,wb:np.minimum(np.minimum(a,1-a)/wa,np.minimum(b,1-b)/wb) # 1 = fim da faixa da borda

# ── pisos ──
def vinil():
    a,b,i,j=q(10);par=(i+j)%2==0;f=np.minimum.reduce([a,1-a,b,1-b]);gx,gy=rnd(i,j,1),rnd(i,j,2)
    k=[noise(5,46,11,4),noise(46,5,12,4)];r1=np.where(par,amostra(k[0],gx,gy),amostra(k[1],gx,gy));fio=np.exp(-np.abs(r1)*34);mancha=np.where(par,amostra(noise(9,26,13),gy,gx),amostra(noise(26,9,14),gy,gx)) # marmorizado, com o veio virado a cada placa
    cl=1.03+.10*(rnd(i,j)-.5)-.26*fio*np.clip(mancha*3+.5,0,1)+.20*mancha;es=.050+.030*(rnd(i,j,5)-.5)+.17*fio*np.clip(mancha*3+.35,0,1)+.02*mancha
    c=np.where(par,cl,es);c=np.where(f<.012,c*.45,c);quente=np.where(par,.035*fio,0.)
    h=.0011*sm(f,.004,.045)+.0010*((a-.5)*(rnd(i,j,3)-.5)+(b-.5)*(rnd(i,j,4)-.5))+.00010*noise(60,60,15)
    grava('americano/xadrez',np.stack([c*(1+quente),c,c*(1-quente*1.6)],2),h,3,3,.30+.16*noise(6,6,16)+.10*(rnd(i,j,6)-.5)+.22*(f<.012),.5,par&(f>.02),wall=False)
def banheiro(): # sextavado branco com florzinhas pretas, como em banheiro americano dos anos 20
    nx,ny=40,46;x=U*nx;y=V*ny;best=np.full((N,N),9.);sec=best.copy();I=np.zeros((N,N));Jj=I.copy();sy=nx/ny*1.0
    for dj in(-1,0,1,2):
        jj=np.floor(y)+dj;off=np.where(jj%2==0,0,.5)
        for di in(-1,0,1,2):
            ii=np.floor(x-off)+di;d=np.maximum(np.abs(x-ii-off-.0),np.abs(x-ii-off)*.5+np.abs(y-jj)*sy*.866);nb=d<best;sec=np.where(nb,best,np.minimum(sec,d));I=np.where(nb,ii,I);Jj=np.where(nb,jj,Jj);best=np.where(nb,d,best)
    ddx=x-I-np.where(Jj%2==0,0,.5);ddy=y-Jj;I%=nx;Jj%=ny;e=sec-best;g=e<.085;cx=I+np.where(Jj%2==0,0,.5) # flores numa malha de 8 por 46/4
    flor=np.zeros((N,N),bool)
    for fx,fy in [(a*10+(b%2)*5,b*11.5) for a in range(4) for b in range(4)]:
        fy=round(fy);ox=0 if fy%2==0 else .5;dx=(cx-fx-ox+nx/2)%nx-nx/2;dy=(Jj-fy+ny/2)%ny-ny/2;d=np.maximum(np.abs(dy),np.abs(dx)+np.abs(dy)*.5);flor|=np.abs(d-1)<.1
    dome=sm(e,.085,.40);c=1.02+.10*(rnd(I,Jj)-.5)+.05*noise(40,40,21);c=np.where(flor,.055+.03*(rnd(I,Jj,2)-.5),c);c=np.where(g,.50+.12*noise(50,50,22),c);t=(rnd(I,Jj,7)-.5)*.05
    h=.0021*dome+.0016*(ddx*(rnd(I,Jj,3)-.5)+ddy*(rnd(I,Jj,4)-.5))*(~g)+np.where(g,.00025*noise(120,120,23),0)
    grava('americano/ladrilho-banheiro',np.stack([c*(1+t),c,c*(1-t)],2),h,3,3,np.where(g,.88,.17+.10*(rnd(I,Jj,5)-.5)+.05*noise(12,12,24)),.55,~flor&~g,wall=False)
def carpete(): # laçadas em fileira, com o pelo deitado em faixas de aspirador
    k,e,r,P=pedrinhas(150,150,31,.62);d=np.clip(e*1.5,0,1);lado=noise(3,5,32,3);faixa=.5+.5*np.sin((U*3+.12*noise(3,3,33))*2*pi);t=.62+.46*d**.8+.26*(r[k,0]-.5)+.20*lado+.07*(faixa-.5);t*=1-.18*(r[k,1]>.93)
    hu=(r[k,2]-.5)*.07;grava('americano/carpete',np.stack([t*(1+hu),t,t*(1-hu)],2),.0062*np.sqrt(d)+.0025*noise(70,70,34)+.004*noise(6,6,35),3,3,.97,.75,None,wall=False)
def liso(): # cimento queimado: passadas de desempenadeira e manchas de cura
    a=np.zeros((N,N));rg=np.random.default_rng(41)
    for i in range(70): # arcos largos
        cx,cy,r0,w=rg.random(),rg.random(),.10+.22*rg.random(),.012+.03*rg.random();dx=(U-cx+.5)%1-.5;dy=(V-cy+.5)%1-.5;an=np.arctan2(dy,dx);d=np.hypot(dx,dy);a+=(rg.random()-.5)*np.exp(-((d-r0)/w)**2)*np.clip(np.cos(an-rg.random()*6.28)*1.6,0,1)
    a=np.clip(a,-1,1);nuv=noise(3,3,42,6);risc=noise(4,180,43,2)*.5+noise(180,4,44,2)*.5;poro=blur(np.random.default_rng(45).random((N,N)),1.1);poro=(poro>np.quantile(poro,.9965))*1.
    t=1+.30*nuv+.16*a+.05*risc-.30*blur(poro,.8);hu=.05*noise(4,4,46,4);b=np.array([1.012,1.001,.98]);grava('acabamentos/piso-liso',np.stack([t*(1+hu),t,t*(1-hu)],2)*b,.0013*a+.0010*nuv-.0008*blur(poro,1)+.00012*risc,3,3,.44-.22*a+.20*nuv,.3,None,True,False)
def asfalto():
    k,e,r,P=pedrinhas(250,250,51,.95);k2,e2,r2,P2=pedrinhas(120,120,52,.95);grande=(r2[k2,0]>.72)&(e2>.10);d=np.clip(np.where(grande,e2*1.5,e*1.35),0,1);q0=np.where(grande,r2[k2,1],r[k,0]);tom=np.where(q0>.93,.20,np.where(q0>.60,.115,.078))*(.8+.4*np.where(grande,r2[k2,2],r[k,1]))
    hu=(np.where(grande,r2[k2,3],r[k,2])-.5)*.22;piche=.030;c=piche+(tom-piche)*sm(d,.10,.45);c*=1+.45*noise(3,3,53,5);C=np.stack([c*(1+hu),c*1.01,c*(1.05-hu)],2)
    h=.0040*np.sqrt(d)*np.where(grande,1.25,.8)+.002*noise(8,8,54);grava('rua/asfalto-novo',C*.66,h,3,3,.90-.30*sm(d,.25,.0)-.12*noise(4,4,55),.55,None,True,False,neutro=False)
def marmore():
    a,b=(U-V)*4,(U+V)*4;i,j=np.floor(a),np.floor(b);a,b=a-i,b-j;par=(i+j)%2==0;i,j=i%4,j%8;f=np.minimum.reduce([a,1-a,b,1-b]);gx,gy=rnd(i,j,1),rnd(i,j,2);vira=rnd(i,j,8)>.5
    v,fi=veios(61,3,20);w,wi=veios(65,3,30);L=lambda t:np.where(vira,amostra(t,gx,gy),amostra(t.T,gy,gx));v,fi,w,wi=L(v),L(fi),L(w),L(wi);nv=L(noise(5,5,69,5))
    cl=1.10+.10*(rnd(i,j)-.5)+.22*nv-.44*v-.16*fi;es=.050+.05*nv*nv+.34*w**1.5+.12*wi;c=np.where(par,cl,es);tq=np.where(par,.05*v+.03*nv,.10*w);c=np.where(f<.007,.34,c)
    grava('antigo/marmore',np.stack([c*(1+tq),c,c*(1-tq)],2),.0009*sm(f,.003,.022)+.0007*((a-.5)*(rnd(i,j,3)-.5)+(b-.5)*(rnd(i,j,4)-.5)),3,3,.13+.07*(rnd(i,j,6)-.5)+.12*noise(6,6,70)+.10*v+.45*(f<.007),.35,par&(f>.012),wall=False)
def ladrilho():
    c,r=antiga('antigo/ladrilho');n=5;a,b,i,j=q(n);f=np.minimum.reduce([a,1-a,b,1-b]);c=c/.42;l=c.mean(2);t=1+.26*(rnd(i,j)-.5)+.22*noise(7,7,71,5)+.10*noise(90,90,72,3);hu=(rnd(i,j,2)-.5)*.10+.06*noise(5,5,73);gasto=sm(noise(4,4,74,5),.10,.30)*.30;c=c*(1-gasto[...,None])+(l.mean()*1.1)*gasto[...,None];c=c*np.stack([t*(1+hu),t,t*(1-hu)],2);c=np.where((f<.010)[...,None],np.array([.34,.31,.27]),c)
    grava('antigo/ladrilho',c,.0016*sm(f,.004,.030)+.0012*((a-.5)*(rnd(i,j,3)-.5)+(b-.5)*(rnd(i,j,4)-.5))+.0005*noise(50,50,75)-.0003*blur(l,1),3,3,.34+.22*noise(8,8,76)+.16*gasto+.4*(f<.010),.6,None,wall=False)
def madeira(k,o,semente,anel=9.): # veio de tábua serrada: anéis esticados, com nó de vez em quando
    dx,dy=rnd(k,o,1),rnd(k,o,2);w=amostra(noise(2,26,semente,4),dx,dy);g=np.sin((w*anel+amostra(noise(1,8,semente+1,3),dx,dy)*6)*pi*2);return g,amostra(noise(6,220,semente+2,2),dx,dy)
def deque():
    n=20;k=np.floor(V*n);f=(V*n)%1;o=rnd(k,2);p=0*k;s=np.abs(((U+o)%1)-.5);e=np.minimum(np.minimum(f,1-f)/.055,s/.0022);g=e<1;an,fib=madeira(k,p,81);t=1+.34*(rnd(k,p)-.5)+.11*an+.42*fib+.12*noise(5,40,84)
    x=(U*5)%1;par=np.hypot((x-.5)*3/5,(np.minimum(np.abs(f-.24),np.abs(f-.76)))*3/20*1.0)/.0042;cab=par<1;t=np.where(cab,.42,t)*np.where((par>=1)&(par<1.7),.72,1);t=np.where(g,.13,t);hu=(rnd(k,p,3)-.5)*.10
    aba=np.clip((np.minimum(f,1-f)-.055)/.12,0,1);h=np.where(g,-.006,.0030*np.sqrt(aba)-.0012*(2*f-1)**2+.0006*an*.5+.0012*fib)-.0008*cab;grava('americano/deque',np.stack([t*(1+hu),t,t*(1-hu)],2),blur(h,.6),3,3,.62-.12*an*.5+.2*fib+.25*g,.8,None,wall=False)
def portuguesa():
    k,e,r,P=pedrinhas(30,30,91,.50);d=sm(e,.10,.34);g=e<.12;t=.95+.42*(r[k,0]-.5)+.16*noise(60,60,92,3);hu=(r[k,1]-.5)*.10;c=np.where(g[...,None],np.array([.115,.10,.085])*(1+.5*noise(90,90,93))[...,None],np.stack([t*(1+hu),t*.965,t*(.88-hu)],2)*.40)
    dx=((U-P[k,0]+.5)%1-.5)*30;dy=(((1-V)-P[k,1]+.5)%1-.5)*30;h=.0055*d+.0028*(dx*(r[k,2]-.5)+dy*(r[k,3]-.5))*d+.0010*noise(80,80,94)*d;grava('rua/calcada-portuguesa',c,h,1.5,1.5,.80-.18*d+.12*(r[k,1]-.5),.6,None,True,False,neutro=False)
# ── paredes ──
def papel(nome,emenda=6,forca=1.,brilho=.0,fibra=1.):
    c,r=antiga('americano/'+nome);c=c/.42;base=np.median(c.reshape(-1,3),0);d=(c-base);p=np.clip(np.abs(d).sum(2)/np.quantile(np.abs(d).sum(2),.97),0,1);sinal=np.sign(d.sum(2));alto=blur(p,1.1);x=(U*emenda)%1;k=np.floor(U*emenda);junta=np.minimum(x,1-x)/emenda*3000 # em mm
    trama=.5*np.sin(V*N*pi/2.0)*.4+noise(256,256,101,1)+.6*noise(12,400 if 400<N//2 else 256,102,1);t=1+.05*(rnd(k,3)-.5)+.075*noise(3,4,103,5)+.045*fibra*trama-.24*np.exp(-(junta/2.2)**2)+.05*np.exp(-((junta-7)/5)**2)
    sombra=np.clip(np.roll(alto,(-3,3),(0,1))-alto,0,1)-np.clip(alto-np.roll(alto,(-3,3),(0,1)),0,1)*.0;C=(base+d*(1.18+.25*noise(8,8,104,4))[...,None])*t[...,None]*(1-.20*forca*sombra)[...,None];hu=.035*noise(3,3,105,4);C=C*np.stack([1+hu,1+0*hu,1-hu],2)
    grava('americano/'+nome,C,.0011*forca*alto+.00016*fibra*trama-.0007*np.exp(-(junta/1.6)**2)+.0016*noise(3,3,106,3),3,2.4,.84-(.30+brilho)*alto-.05*noise(9,9,107),.45,None)
def azulejo():
    m=30;n=20;row=np.floor(V*m);o=(row%2)*.5;x=(U*n+o)%1;k=np.floor(U*n+o)%n;y=(V*m)%1;f=np.minimum(np.minimum(x,1-x)*3/n,np.minimum(y,1-y)*2.4/m);g=f<.0017;bis=sm(f,.0017,.0085);t=1+.13*(rnd(k,row)-.5)+.05*noise(30,30,111)-.10*(1-sm(f,.0017,.006))+.06*np.exp(-((f-.0095)/.0025)**2);hu=(rnd(k,row,2)-.5)*.035
    t=np.where(g,.60+.14*noise(120,120,112),t);h=.0036*bis+.0024*((x-.5)*(rnd(k,row,3)-.5)+(y-.5)*(rnd(k,row,4)-.5))*(~g)+.0004*noise(24,24,113)+np.where(g,.0004*noise(200,200,114,2),0);grava('americano/azulejo',np.stack([t*(1+hu),t,t*(1-hu)],2),h,3,2.4,np.where(g,.9,.13+.07*(rnd(k,row,5)-.5)+.05*noise(16,16,115)),.45,~g)
def parede(): # pintura de rolo sobre massa: casca de laranja miúda e a mão do pedreiro por baixo
    cas=blur(np.random.default_rng(121).random((N,N))-.5,2.3);cas/=cas.std();mao=noise(4,5,122,4);rolo=noise(9,2,123,3);t=1+.016*cas+.11*mao+.055*rolo+.03*noise(60,60,124);c0=np.array([1.012,1.004,.979]);hu=.02*noise(3,3,125);grava('acabamentos/parede-lisa',np.stack([t*(1+hu),t,t*(1-hu)],2)*c0*1.12,.00036*cas+.0030*mao+.0012*rolo,3,2.4,.72+.02*cas-.14*rolo,.25,None,True)
def ripa(): # tábua em pé com ripa na junta, pintada a pincel
    n=10;x=U*n;k=np.floor(x);f=x-k;d=np.minimum(f,1-f);rp=d<.105;kk=np.where(rp,np.round(x)+50,k)%60;tt=rnd(kk,1);an=np.sin((amostra(noise(26,2,131,4),rnd(kk,2),rnd(kk,3))*8)*2*pi);fib=amostra(noise(220,5,132,2),rnd(kk,4),rnd(kk,5));pinc=noise(180,7,133,2)
    y=(V*3)%1;prego=np.minimum(np.hypot((f-.30)*.3,(y-.5)*.8),np.hypot((f-.70)*.3,(y-.5)*.8))/.0042;c=(prego<1)&~rp;t=1+.10*(tt-.5)+.05*an+.26*fib+.12*pinc+.05*noise(4,3,134);t=np.where((d>.105)&(d<.125),t*.62,t);t=np.where(c,.80*t,t);h=np.where(rp,.020-.004*sm(d,.080,.105),.0016*sm(d,.105,.16)+.0012*np.cos((f-.5)*2*pi))+.0007*an+.0024*fib+.0010*pinc-.0012*c
    grava('americano/ripa-e-junta',t,blur(h,.7),3,2.4,.60+.22*fib-.10*an,.7,None)
def tabua(): # siding: tábuas deitadas que se sobrepõem
    c,r=antiga('americano/tabua-americana');n=20;k=np.floor(V*n);f=(V*n)%1;o=rnd(k,7);p=0*k;an,fib=madeira(k,p,141,6);t=(c[...,0]/.42)*(1+.12*(rnd(k,p,8)-.5)+.05*an+.26*fib+.10*noise(7,160,144,2));s=np.abs(((U+o)%1)-.5)<.0011;pr=np.hypot((np.abs(((U*6+rnd(k,9))%1)-.5))*.5,(f-.20)*.12)/.0036<1;t=np.where(s,t*.5,t)*np.where(pr,.8,1)
    grava('americano/tabua-americana',t,.017*(1-f)-.004*s+.0005*an+.0022*fib+.0004*noise(7,160,144,2)-.001*pr,3,2.4,.60+.2*fib,.7,None)
def meia():
    c,r=antiga('antigo/meia-parede');m=r[...,2]>.5;c=c/.42;cas=blur(np.random.default_rng(151).random((N,N))-.5,2.3);cas/=cas.std();mao=noise(4,5,152,4);x=(U*6)%1;j=np.minimum(x,1-x)/6*3000;lis=np.where(np.abs(((U*18)%1)-.5)<.27,1.,0.);lis=blur(lis,1.2);t=1+.10*mao+.02*cas-.075*lis+.05*np.sin(V*N*pi/2)*.3-.2*np.exp(-(j/2)**2) # listra tom sobre tom acima do lambri
    n=np.asarray(Image.open(O+'antigo/meia-parede-normal.jpg').convert('RGB'),float)/255*2-1;C=np.where(m[...,None],c*t[...,None],c*(1+.25*noise(90,8,153,2))[...,None]);h=np.where(m,.0004*cas*.4+.0024*mao+.0007*lis,0);grava('antigo/meia-parede',C,h,3,2.4,np.where(m,.80-.20*lis,r[...,0]),.2,m)
    a=np.asarray(Image.open(R+'antigo/meia-parede-normal.jpg').convert('RGB'));b=np.asarray(Image.open(O+'antigo/meia-parede-normal.jpg').convert('RGB'));Image.fromarray(np.where(m[...,None],a,b).astype('uint8')).save(R+'antigo/meia-parede-normal.jpg',quality=87,subsampling=0)
if __name__=='__main__':
    vinil();banheiro();carpete();liso();asfalto();marmore();ladrilho();deque();portuguesa();papel('papel-damasco',6,1.5,.15);papel('papel-listras',6,.9,.1);papel('papel-retro',6,1.1,.05);papel('papel-floral',6,1.);azulejo();parede();ripa();tabua();meia()
    if len(sys.argv)>3:json.dump(avg,open(sys.argv[3],'w'))
