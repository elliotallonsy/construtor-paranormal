"""Texturas do conjunto americano, calculadas direto em Python (sem Blender): fachadas, papéis de parede, telhas e pisos.
Uso: python3 fazer_americano.py PASTA_DO_PROJETO. Paredes cobrem 3 x 2,4 m; pisos e telhas, 3 x 3 m. Todas emendam sem costura."""
import sys, os, json, numpy as np
from PIL import Image, ImageDraw, ImageFilter
R=sys.argv[1].rstrip('/')+'/'; OUT=R+'americano/'; os.makedirs(OUT,exist_ok=True); N=1024; avg={}
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,0,None)**(1/2.4)-.055)
def noise(fx,fy,seed,oct=4,gain=.5): # ruído de valor periódico
    a=np.zeros((N,N)); amp=1; tot=0; rg=np.random.default_rng(seed)
    for o in range(oct):
        gx,gy=int(fx*2**o),int(fy*2**o)
        if gx>N//2 or gy>N//2: break
        g=rg.random((gy,gx)); x=np.arange(N)/N*gx; y=np.arange(N)/N*gy; xi,yi=x.astype(int),y.astype(int); u,v=x-xi,y-yi; u,v=u*u*(3-2*u),v*v*(3-2*v)
        G=lambda j,i:g[np.ix_(j%gy,i%gx)]
        a+=amp*((G(yi,xi)*(1-u)+G(yi,xi+1)*u)*(1-v)[:,None]+(G(yi+1,xi)*(1-u)+G(yi+1,xi+1)*u)*v[:,None]); tot+=amp; amp*=gain
    return a/tot
def blur(a,s):
    k=np.arange(-int(3*s)-1,int(3*s)+2); w=np.exp(-k*k/(2*s*s)); w/=w.sum()
    for ax in (0,1): a=sum(np.roll(a,i,ax)*v for i,v in zip(k,w))
    return a
def save(name,tint,h,W,H,rough,ao=1.0,mask=None,wall=True): # tint: variação de cor (1 = neutro), h: altura em metros
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*W/N); dy=(np.roll(h,1,0)-np.roll(h,-1,0))/(2*H/N)
    n=np.stack([-dx,-dy,np.ones_like(h)],2); n/=np.linalg.norm(n,axis=2,keepdims=True)
    occ=np.clip(1-ao*np.clip(blur(h,5)-h,0,None)/.006,.35,1)
    c=np.asarray(tint,float); c=c if c.ndim==3 else np.repeat(c[...,None],3,2); c=np.clip(c*occ[...,None]*.42,0,1)
    m=np.ones((N,N),bool) if mask is None else mask; A=c[m].mean(0); avg['americano/'+name]=[round(float(x),5) for x in A]
    s=lambda a,k,q:Image.fromarray(np.clip(a*255,0,255).astype('uint8')).save(OUT+name+'-'+k+'.jpg',quality=q,subsampling=0)
    r=np.repeat(np.clip(rough,0,1)[...,None],3,2) if np.ndim(rough) else np.full((N,N,3),float(rough)); r=r.copy(); r[...,2]=m
    s(srgb(c),'cor',88); s(n*.5+.5,'normal',88); s(r,'aspereza',84)
    t=Image.fromarray((np.clip(srgb(np.clip(c/A*.62,0,1)),0,1)*255).astype('uint8')); t=t.resize((320,256)) if wall else t.crop((0,0,N*2//3,N*2//3)).resize((256,256)); t.save(R+'miniaturas/'+name+'.jpg',quality=80)
Y,X=np.mgrid[0:N,0:N]; U=(X+.5)/N; V=1-(Y+.5)/N # V cresce para cima
grain=lambda s,fx=3,fy=160:noise(fx,fy,s,3)
rnd=lambda *k:np.modf(np.abs(np.sin(sum(np.asarray(a)*c for a,c in zip(k,(12.9898,78.233,37.719))))*43758.5453))[0]
# tábuas horizontais sobrepostas: 20 fiadas de 12 cm, emendas desencontradas
def clapboard():
    n=20; r=np.floor(V*n); f=V*n-r; off=rnd(r,3); L=np.floor((U+off)*1.0+0); seam=np.abs(((U+off)%1)-.5)<.0011
    h=.011*(1-f)+.0002*(grain(1)-.5); h=np.where(f<.045,.004*f/.045,h); h=np.where(seam,h-.003,h)
    save('tabua-americana',1+.05*(rnd(r,L)-.5)+.06*(grain(2)-.5)+.05*(noise(4,4,3)-.5),h,3,2.4,.62,.8)
def batten(): # tábua larga vertical com mata-junta a cada 30 cm
    n=10; f=(U*n)%1; b=np.abs(f-.5)<.085; g=noise(160,3,4,3); h=np.where(b,.018,0)+.0002*(g-.5); e=np.abs(np.abs(f-.5)-.085)<.008; h=np.where(e,h*.6,h)
    save('ripa-e-junta',1+.05*(rnd(np.floor(U*n),1)-.5)+.06*(g-.5),h,3,2.4,.62,.8)
def shingles(name,rows,cols,H,jag,col,wall): # telhas planas em fiadas
    r=np.floor(V*rows); f=V*rows-r; o=rnd(r,5)*.6+(r%2)*.5; k=np.floor(U*cols+o); w=(U*cols+o)%1; kk=k%cols; cut=jag*(rnd(r,kk,2)-.5); thick=.5+.8*rnd(r,kk,9)
    h=.006*thick*(1-f)+.0006*noise(256,256,6,1); h=np.where(f<.05+cut,h*.25,h); gap=(w<.018)|(w>.982); h=np.where(gap,h-.004,h)
    t=1+col*(rnd(r,kk)-.5)+.22*(noise(256,256,7,1)-.5)*(0 if wall else 1.6)+.10*(noise(5,5,8)-.5)
    if wall: t=t+.16*(noise(200,4,9,2)-.5)
    save(name,t,h,3,H,.86,1.0,None,wall)
def metal(): # chapa com vinco em pé a cada 40 cm (o vinco corre na descida)
    f=(U*7.5*2/2*1)%1; n=8; f=(U*n)%1; h=np.where(np.abs(f-.5)<.028,.022,0)+.0006*np.where(np.abs(np.abs(f-.5)-.25)<.02,1,0); save('telha-metal',1+.05*(noise(6,6,10)-.5)+.03*(noise(40,3,11)-.5),blur(h,1),3,3,.42+.12*(noise(8,8,12)-.5),.7,None,False)
def pedra(): # pedra irregular em fiadas
    rg=np.random.default_rng(5); n=11; p=[(i+rg.uniform(.15,.85),j+rg.uniform(.2,.8)) for j in range(n) for i in range(8)]; P=np.array(p); d1=np.full((N,N),9.); d2=d1.copy(); idn=np.zeros((N,N),int); wx=.12*(noise(9,9,13)-.5); wy=.12*(noise(9,9,14)-.5)
    for q,(a,b) in enumerate(P):
        for ox in (-8,0,8):
            for oy in (-n,0,n):
                d=np.maximum(np.abs(U*8+wx*3-a-ox)*1.0,np.abs(V*n+wy*3-b-oy)*1.15)
                m=d<d1; d2=np.where(m,d1,np.minimum(d2,d)); idn=np.where(m,q,idn); d1=np.where(m,d,d1)
    e=np.clip((d2-d1)/.16,0,1); h=.022*np.sqrt(e)*(.7+.5*rnd(idn,1))+.004*noise(24,24,15); st=e>.25
    t=np.where(st,.78+.5*rnd(idn,4)+.35*(noise(30,30,16)-.5),.95+.2*(noise(90,90,17)-.5)); hue=(rnd(idn,8)-.5)*.14; save('pedra',np.stack([t*(1+hue),t,t*(1-hue)],2),h,3,2.4,.88,1.0)
def azulejo(): # metrô branco 15 x 7,5 cm
    r=np.floor(V*32); f=V*32-r; w=(U*20+(r%2)*.5)%1; k=np.floor(U*20+(r%2)*.5)%20; g=(np.minimum(f,1-f)<.035)|(np.minimum(w,1-w)<.018); h=np.where(g,0,.0025); h=blur(h,1.2)
    save('azulejo',np.where(g,.62,1+.05*(rnd(r,k)-.5)),h,3,2.4,np.where(g,.85,.18),.5)
def tiled(draw,nx,ny,S=4): # desenho repetido nx por ny vezes
    w,h_=N*S//nx//2*2,N*S//ny//2*2; im=Image.new('L',(w,h_),0); draw(ImageDraw.Draw(im),w,h_); im=im.resize((N//nx if N%nx==0 else round(N/nx),N//ny if N%ny==0 else round(N/ny)),Image.LANCZOS); a=np.asarray(im,float)/255; return np.tile(a,(ny+1,nx+1))[:N,:N]
def papel(name,m,c1,sheen=.10,fib=.05): # m: desenho de 0 a 1; c1: tom do desenho em relação ao fundo
    b=1+fib*(noise(256,256,20,1)-.5)+.03*(noise(4,4,21)-.5); save(name,b[...,None]*(1+m[...,None]*(np.array(c1)-1)),.0004*m,3,2.4,.82-sheen*m*3,.2)
def damasco(d,w,h): # malha em ogiva com um ramo simétrico em cada vão
    def petal(cx,cy,a,L,B,c=255): # pétala que sai de (cx,cy) no ângulo a (0 = para cima)
        P=[(t,B*np.sin(np.pi*t)**1.2*(1-.35*t)) for t in np.linspace(0,1,24)]; P=[(t*L,b*L) for t,b in P]+[(t*L,-b*L) for t,b in P[::-1]]
        d.polygon([(cx+np.sin(a)*u+np.cos(a)*v,cy-np.cos(a)*u+np.sin(a)*v) for u,v in P],fill=c)
    def ramo(cx,cy):
        s=w*.44
        for a,L,B in ((0,.95,.20),(.55,.78,.17),(-.55,.78,.17),(1.15,.62,.16),(-1.15,.62,.16)): petal(cx,cy+s*.10,a,s*L,B)
        for a in (0,.55,-.55): petal(cx,cy-s*.02,a,s*.52,.09,0)
        for a,L in ((np.pi,.80),(np.pi-.75,.55),(np.pi+.75,.55)): petal(cx,cy+s*.16,a,s*L,.15)
        d.ellipse((cx-s*.12,cy+s*.02,cx+s*.12,cy+s*.26),fill=255); d.ellipse((cx-s*.05,cy+s*.09,cx+s*.05,cy+s*.19),fill=0)
        for g in (1,-1): d.ellipse((cx+g*s*.62-s*.06,cy+s*.50,cx+g*s*.62+s*.06,cy+s*.62),fill=255)
    y=np.linspace(-.25,1.25,160)
    for x0 in (-1,0,1,2):
        for g in (1,-1):
            for k,W_,c in ((0,.030,255),(0,.010,0)): d.line([((x0+.25*g*np.cos(2*np.pi*t)+.5*0+.25*1)*w,t*h) for t in y],fill=c,width=max(2,int(W_*w)))
    ramo(w*.25,h*0); ramo(w*.25,h); ramo(w*.75,h*.5); ramo(-w*.25,h*.5)
def floral(d,w,h):
    rg=np.random.default_rng(3)
    for cx,cy,s in ((.28,.30,.15),(.74,.72,.17),(.80,.22,.09),(.24,.78,.09)):
        for ox in (-1,0,1):
            for oy in (-1,0,1):
                X0,Y0=(cx+ox)*w,(cy+oy)*h; q=s*w
                for k in range(6): a=k*np.pi/3; d.ellipse((X0+np.cos(a)*q*.55-q*.42,Y0+np.sin(a)*q*.55-q*.42,X0+np.cos(a)*q*.55+q*.42,Y0+np.sin(a)*q*.55+q*.42),fill=215)
                d.ellipse((X0-q*.30,Y0-q*.30,X0+q*.30,Y0+q*.30),fill=60)
                for a in (.6,2.2,4.1): x1,y1=X0+np.cos(a)*q*1.55,Y0+np.sin(a)*q*1.55; d.ellipse((x1-q*.42,y1-q*.18,x1+q*.42,y1+q*.18),fill=140); d.line((X0+np.cos(a)*q*.9,Y0+np.sin(a)*q*.9,x1,y1),fill=140,width=max(2,int(q*.07)))
def retro(d,w,h): # círculos e losangos dos anos 60
    for cx,cy in ((w/2,h/2),(0,0),(w,0),(0,h),(w,h)):
        for r,c in ((.46,255),(.37,0),(.29,150),(.18,0),(.10,255)): d.ellipse((cx-w*r,cy-w*r,cx+w*r,cy+w*r),fill=c)
def carpete():
    a=noise(256,256,30,2); b=blur(np.random.default_rng(4).random((N,N)),1.0); b=(b-b.min())/(b.max()-b.min()); save('carpete',.72+.62*b+.10*(noise(4,4,31)-.5),.004*b,3,3,.97,1.2,None,False)
def xadrez(): # vinil de 30 cm
    n=10; i,j=np.floor(U*n),np.floor(V*n); m=(i+j)%2==0; f=np.minimum.reduce([(U*n)%1,1-(U*n)%1,(V*n)%1,1-(V*n)%1]); h=np.where(f<.010,-.0008,0); t=np.where(m,1+.05*(rnd(i,j)-.5),.045)+.02*(noise(40,40,33)-.5); save('xadrez',np.where(f<.010,t*.7,t),blur(h,1),3,3,.34+.1*(noise(12,12,34)-.5),.3,m&(f>.02),False)
def deque(): # tábuas pintadas de varanda, 15 cm
    n=20; k=np.floor(V*n); f=(V*n)%1; o=rnd(k,2); seam=np.abs(((U+o)%1)-.5)<.0012; g=(np.minimum(f,1-f)<.045)|seam; save('deque',np.where(g,.30,1+.10*(rnd(k,np.floor(U+o))-.5)+.10*(grain(35)-.5)),np.where(g,-.006,0)+.0003*grain(36),3,3,.6,.9,None,False)
def hexagono(): # ladrilho branco de banheiro
    s=1/24; q=U/s; r=V/(s*np.sqrt(3)/2*1.0)*1.0; ny=28; r=V*ny; row=np.floor(r); w=(U*24+(row%2)*.5); a=(w%1)-.5; b=(r%1)-.5; g=(np.abs(a)>.46)|(np.abs(b)>.45)|(np.abs(a)+np.abs(b)>.78); k=np.floor(w)%24; dark=rnd(k,row,4)>.93
    save('ladrilho-banheiro',np.where(g,.5,np.where(dark,.16,1+.05*(rnd(k,row)-.5))),blur(np.where(g,0,.0018),1),3,3,np.where(g,.85,.22),.4,None,False)
clapboard(); batten(); shingles('telha-madeira',12,20,2.4,.10,.34,True); shingles('telha-asfaltica',20,18,3,.04,.34,False); metal(); pedra(); azulejo()
papel('papel-damasco',tiled(damasco,8,4),(1.42,1.36,1.22)); papel('papel-floral',tiled(floral,8,6),(.52,.60,.50)); papel('papel-retro',tiled(retro,8,6),(1.45,1.18,.72))
stripe=((U*16)%1<.5).astype(float); pin=(np.abs((U*16)%1-.25)<.03).astype(float); papel('papel-listras',blur(stripe-.8*pin,1),(1.30,1.27,1.20))
carpete(); xadrez(); deque(); hexagono()
json.dump(avg,open('/tmp/avg_americano.json','w'))
