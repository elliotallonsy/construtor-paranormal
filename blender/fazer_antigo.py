"""Texturas de casa antiga, igreja e móveis (ardósia, laje, mármore, lambri, couro, tecido, tapetes, livros), em Python puro.
Uso: python3 fazer_antigo.py PASTA_DO_PROJETO"""
import sys, os, json, numpy as np
from PIL import Image, ImageDraw, ImageFilter
R=sys.argv[1].rstrip('/')+'/'; OUT=R+'antigo/'; os.makedirs(OUT,exist_ok=True); N=1024; avg={}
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
    m=np.ones((N,N),bool) if mask is None else mask; A=c[m].mean(0); avg['antigo/'+name]=[round(float(x),5) for x in A]
    s=lambda a,k,q:Image.fromarray(np.clip(a*255,0,255).astype('uint8')).save(OUT+name+'-'+k+'.jpg',quality=q,subsampling=0)
    r=np.repeat(np.clip(rough,0,1)[...,None],3,2) if np.ndim(rough) else np.full((N,N,3),float(rough)); r=r.copy(); r[...,2]=m
    s(srgb(c),'cor',88); s(n*.5+.5,'normal',88); s(r,'aspereza',84)
    t=Image.fromarray((np.clip(srgb(np.clip(c/A*.62,0,1)),0,1)*255).astype('uint8')); t=t.resize((320,256)) if wall else t.crop((0,0,N*2//3,N*2//3)).resize((256,256)); t.save(R+'miniaturas/'+name+'.jpg',quality=80)
Y,X=np.mgrid[0:N,0:N]; U=(X+.5)/N; V=1-(Y+.5)/N # V cresce para cima
grain=lambda s,fx=3,fy=160:noise(fx,fy,s,3)
rnd=lambda *k:np.modf(np.abs(np.sin(sum(np.asarray(a)*c for a,c in zip(k,(12.9898,78.233,37.719))))*43758.5453))[0]

from math import pi
def stones(n,m,ox,seed,jit,wx=.0): # lajes retangulares: cada bloco n x m vira 1, 2 ou 3 pedras
    rg=np.random.default_rng(seed); idn=np.zeros((N,N)); e=np.full((N,N),9.); q=0
    gx,gy=U*n+wx*(noise(9,9,seed+1)-.5),V*m+wx*(noise(9,9,seed+2)-.5); used=np.zeros((m,n),int)-1; rects=[]
    for j in range(m):
        for i in range(n):
            if used[j,i]>=0: continue
            w=1+(rg.random()<.55); h=1+(rg.random()<.4); 
            if used[j,(i+w-1)%n]>=0: w=1
            if any(used[(j+a)%m,(i+b)%n]>=0 for a in range(h) for b in range(w)): h=1
            for a in range(h):
                for b in range(w): used[(j+a)%m,(i+b)%n]=len(rects)
            rects.append((i,j,w,h))
    for k,(i,j,w,h) in enumerate(rects):
        for sx in (-n,0,n):
            for sy in (-m,0,m):
                x,y=gx-i-sx,gy-j-sy; ins=(x>=0)&(x<w)&(y>=0)&(y<h); d=np.minimum.reduce([x,w-x,y,h-y]); idn=np.where(ins,k+1,idn); e=np.where(ins,d,e)
    return idn,e
def ardosia():
    k,e=stones(8,8,0,41,.1,.05); g=np.clip(e/.05,0,1); t=.78+.45*rnd(k,2)+.22*(noise(20,20,42)-.5)+.12*(noise(110,110,43)-.5); hue=(rnd(k,6)-.5)*.16
    h=.006*g+.004*(rnd(k,9)-.5)*g+.0030*noise(14,14,44,5); t=np.where(e<.03,.42,t); save('ardosia',np.stack([t*(1+hue),t,t*(1-hue*.6)],2),h,3,3,.52+.25*(noise(18,18,45)-.5),1.0,None,False)
def laje(): # laje clara de igreja, junta escura e canto gasto
    k,e=stones(6,6,0,51,.1,.03); g=np.clip(e/.05,0,1); t=.88+.22*rnd(k,2)+.16*(noise(7,7,52)-.5)+.08*(noise(120,120,53)-.5); vein=np.abs(noise(6,6,54,5)-.5)<.006; t=np.where(vein,t*.88,t); t=np.where(e<.035,.30,t)
    save('laje',t,.005*g+.0012*noise(24,24,55)+.002*(rnd(k,5)-.5)*g,3,3,.44+.2*(noise(9,9,56)-.5),.9,None,False)
def marmore(): # mármore xadrez, 50 cm, na diagonal
    a,b=(U+V)*6,(U-V)*6; i,j=np.floor(a),np.floor(b); m=(i+j)%2==0; f=np.minimum.reduce([a-i,1-a+i,b-j,1-b+j]); w=noise(5,5,61,6); v=np.exp(-np.abs(np.sin((w*9+U*4+rnd(i%12,j%12)*7)*pi))*11); v2=np.exp(-np.abs(np.sin((noise(8,8,62,6)*8)*pi))*16)
    t=np.where(m,1.06-.30*v-.12*v2,.075+.16*v2+.05*v); t=np.where(f<.012,.35,t); save('marmore',t,np.where(f<.012,-.0008,0),3,3,.16+.10*(noise(10,10,63)-.5)+np.where(f<.012,.5,0),.3,m&(f>.02),False)
def ladrilho(): # ladrilho hidráulico pequeno com losangos escuros, como os corredores antigos
    n=20; i,j=np.floor(U*n),np.floor(V*n); x,y=U*n-i,V*n-j; gr=np.minimum.reduce([x,1-x,y,1-y])<.03; cx,cy=np.abs((U*5)%1-.5),np.abs((V*5)%1-.5); dia=(cx+cy)<.20; ring=(np.abs(cx+cy-.33)<.035); bd=(np.abs((U*5)%1-.5)>.46)|(np.abs((V*5)%1-.5)>.46)
    t=1+.12*(rnd(i,j)-.5)+.10*(noise(9,9,72)-.5); c=np.stack([t,t*.93,t*.80],2); c[dia]=np.stack([t*.42,t*.27,t*.20],1)[...] if False else (t[dia][:,None]*np.array([.42,.26,.19])); c[ring]=t[ring][:,None]*np.array([.62,.46,.32]); c[bd]=t[bd][:,None]*np.array([.70,.58,.43]); c[gr]*=.55
    save('ladrilho',c,np.where(gr,-.0012,0)+.0004*noise(30,30,73),3,3,.40+.25*(noise(14,14,74)-.5)+gr*.3,.5,None,False)
def cortada(): # pedra aparelhada, fiadas de 20 cm
    r=np.floor(V*12); f=V*12-r; o=rnd(r,3); w=(U*7+o); k=np.floor(w)%7; x=w-np.floor(w); wb=.05*(noise(20,20,81)-.5); d=np.minimum(np.minimum(x,1-x)*2.1,np.minimum(f,1-f))+wb; g=np.clip(d/.14,0,1); st=d>.045
    t=np.where(st,.80+.42*rnd(r,k)+.30*(noise(26,26,82)-.5)+.12*(noise(130,130,83)-.5),.55); hue=(rnd(r,k,4)-.5)*.16; h=.016*np.sqrt(g)*(.8+.4*rnd(r,k,7))+.006*noise(26,26,82)
    save('pedra-cortada',np.stack([t*(1+hue),t,t*(1-hue)],2),h,3,2.4,.86,1.0)
def moldado(boxes,W,H): # altura de almofadas: rampa para dentro e miolo levantado
    h=np.zeros((N,N)); xm,ym=U*W,V*H; ed=np.zeros((N,N))
    for x0,y0,x1,y1,p in boxes:
        d=np.minimum.reduce([xm-x0,x1-xm,ym-y0,y1-ym]); a=np.clip(d/.018,0,1); b=np.clip((d-.055)/.035,0,1); h+=np.where(d>0,-.012*a+.010*b,0); ed=np.maximum(ed,np.where((d>0)&(d<.05),1-np.abs(d-.02)/.03,0))
    return h,np.clip(ed,0,1)
def wood(seed,along=0,s=1): # veio de madeira polida
    a=noise(3,70,seed,4) if along==0 else noise(70,3,seed,4); b=noise(2,14,seed+1,3) if along==0 else noise(14,2,seed+1,3); r=np.abs(np.sin((b*7+a*.8)*pi)); fine=noise(8,256,seed+2,1) if along==0 else noise(256,8,seed+2,1)
    return .74+.34*r**.6*1.0+.24*(a-.5)+.16*(fine-.5)
def carvalho(): # painel de almofadas do chão ao teto
    B=[]; 
    for i in range(5):
        x=.6*i+.05; B+= [(x,.22,x+.50,.92,0),(x,1.02,x+.50,2.18,0)]
    h,e=moldado(B,3,2.4); rail=(V*2.4<.20)|(np.abs(V*2.4-.97)<.05)|(V*2.4>2.20); t=np.where(rail,wood(91),wood(94,1)); h+=np.where(V*2.4>2.30,.02,0)+np.where(V*2.4<.14,.012,0); save('painel-carvalho',t*(1-.35*e),h,3,2.4,.42+.12*(t-.9),1.1)
def meia(): # lambri até 1,05 m e reboco em cima
    y=V*2.4; B=[(.5*i+.05,.20,.5*i+.45,.86,0) for i in range(6)]; h,e=moldado(B,3,2.4); low=y<1.05; cap=(y>.97)&(y<1.05); h=np.where(low,h+.018,0); h=np.where(cap,.045-.5*np.abs(y-1.01),h); h+=np.where(y<.13,.012,0)
    w=wood(97,1); w=np.where((y<.18)|(y>.88),wood(99),w)*(1-.35*e); p=1+.10*(noise(5,5,101)-.5)+.05*(noise(90,90,102)-.5); wood_c=np.stack([w*.30,w*.165,w*.10],2)*1.0; c=np.where(low[...,None],wood_c,p[...,None]*np.ones(3)); h=np.where(low,h,.0012*noise(40,40,103)); save('meia-parede',c,h,3,2.4,np.where(low,.42,.88),1.1,~low)
def movel_madeira():
    t=wood(111); save('movel-madeira',t,.0004*t,2,2,.38+.16*(t-.9),.3,None,False)
def capitone(): # couro acolchoado com botões em losango
    n=6; a,b=U*n+V*n,U*n-V*n; i,j=np.round(a),np.round(b); da,db=np.abs(a-i),np.abs(b-j); bt=np.hypot(da,db); puff=np.sqrt(np.clip(np.minimum(np.abs(np.sin(a*pi)),1)*np.abs(np.sin(b*pi)),0,1)); h=.030*puff+.0006*noise(200,200,121,2); h=np.where(bt<.07,.010*(1-bt/.07),h); t=.72+.34*puff+.10*(noise(12,12,122)-.5)+.08*(noise(200,200,123,2)-.5); save('couro-capitone',t,blur(h,1.5),1.2,1.2,.36+.22*(noise(40,40,124)-.5),.9,None,False)
def couro():
    c=noise(220,220,131,2); f=np.abs(noise(9,9,132,5)-.5); t=.95+.10*(noise(7,7,133)-.5)+.10*(c-.5)-.12*np.exp(-f*50); save('couro',t,.0006*c-.0012*np.exp(-f*60),1.2,1.2,.40+.2*(noise(30,30,134)-.5),.5,None,False)
def tecido():
    n=128; x,y=(U*n)%1,(V*n)%1; k=(np.floor(U*n)+np.floor(V*n))%2; w=np.where(k==0,np.sin(x*pi),np.sin(y*pi)); t=.80+.26*w+.12*(rnd(np.floor(U*n),np.floor(V*n))-.5)+.12*(noise(5,5,141)-.5); save('tecido',t,.0010*w+.004*noise(4,5,142),1.5,1.5,.95,.4,None,False)
def pedra_lisa(): # pedra talhada numa peça só, sem junta: veio leve e poro fino
    w=noise(4,4,151,6); v=np.exp(-np.abs(np.sin((w*5+U*1.5+V)*pi))*26); t=.95+.12*(noise(5,5,152)-.5)+.12*(noise(200,200,153,2)-.5)-.13*v; save('pedra-lisa',t,.0009*noise(120,120,154,3)-.0004*v,2,2,.62+.2*(noise(16,16,155)-.5),.6,None,False)
# tapetes: desenho com quatro espelhos, borda tripla, medalhão e flores; cor já vem pronta
def tapete(name,cs,seed,ratio=1.5,medal=True):
    S=3; H=1024*S//2; W=int(H/ratio); im=Image.new('RGB',(W,H),cs[0]); d=ImageDraw.Draw(im); rg=np.random.default_rng(seed)
    def flower(x,y,r,a,b):
        for k in range(8): t=k*pi/4; d.ellipse((x+np.cos(t)*r*.62-r*.34,y+np.sin(t)*r*.62-r*.34,x+np.cos(t)*r*.62+r*.34,y+np.sin(t)*r*.62+r*.34),fill=a)
        d.ellipse((x-r*.36,y-r*.36,x+r*.36,y+r*.36),fill=b); d.ellipse((x-r*.14,y-r*.14,x+r*.14,y+r*.14),fill=a)
    def leaf(x,y,L,t,c):
        P=[(u*L,.24*L*np.sin(pi*u)) for u in np.linspace(0,1,12)]; P+= [(u,-v) for u,v in P[::-1]]; d.polygon([(x+np.cos(t)*u-np.sin(t)*v,y+np.sin(t)*u+np.cos(t)*v) for u,v in P],fill=c)
    # campo: trepadeiras
    for q in range(26):
        x,y=rg.uniform(.14,.5)*W,rg.uniform(.1,.5)*H; t=rg.uniform(0,6.3); pts=[]
        for s in range(26): pts.append((x,y)); t+=.23*(1 if q%2 else -1)*(1-s/60); x+=np.cos(t)*W*.012; y+=np.sin(t)*W*.012; (s%5==2) and leaf(x,y,W*.028,t+(1 if s%2 else -1)*1.0,cs[3+(s+q)%2])
        d.line(pts,fill=cs[2],width=int(W*.0045)); flower(pts[-1][0],pts[-1][1],W*rg.uniform(.016,.03),cs[1+q%3],cs[4-(q%2)])
    if medal:
        cx,cy=W/2,H/2
        for r,c in ((.335,cs[2]),(.315,cs[1]),(.27,cs[4]),(.255,cs[5]),(.17,cs[2]),(.155,cs[1]),(.07,cs[3])):
            d.polygon([(cx+np.cos(t)*W*r*(1+.09*np.cos(16*t))*.92,cy+np.sin(t)*W*r*(1+.09*np.cos(16*t))*1.35) for t in np.linspace(0,2*pi,200)],fill=c)
        for k in range(16): t=k*pi/8+pi/16; flower(cx+np.cos(t)*W*.205,cy+np.sin(t)*W*.285,W*.022,cs[1],cs[3]); leaf(cx+np.cos(t)*W*.08,cy+np.sin(t)*W*.11,W*.07,t,cs[4])
        for g in (-1,1): d.polygon([(cx,cy+g*W*.60),(cx-W*.05,cy+g*W*.49),(cx,cy+g*W*.43),(cx+W*.05,cy+g*W*.49)],fill=cs[2]); flower(cx,cy+g*W*.50,W*.026,cs[1],cs[3])
        for gx in (0,1): # cantoneiras
            for gy in (0,1): x,y=(W*.12 if gx==0 else W*.88),(W*.12 if gy==0 else H-W*.12); d.pieslice((x-W*.2,y-W*.2,x+W*.2,y+W*.2),0,360,fill=cs[2]); d.pieslice((x-W*.18,y-W*.18,x+W*.18,y+W*.18),0,360,fill=cs[5]); [leaf(x,y,W*.17,t,cs[1+int(t*3)%4]) for t in np.linspace(0,2*pi,17)]; 
    # bordas
    def ring(a,b,c):
        for s in ((a,a,W-a,b),(a,H-b,W-a,H-a),(a,a,b,H-a),(W-b,a,W-a,H-a)): d.rectangle(s,fill=c)
    u=W*.12; ring(0,u*.14,cs[4]); ring(u*.14,u*.24,cs[1]); ring(u*.24,u*.82,cs[5]); ring(u*.82,u*.90,cs[1]); ring(u*.90,u,cs[2])
    m=u*.53; nx=9; ny=round((H-2*m)/((W-2*m)/nx))
    P=[(m+(W-2*m)*i/nx,y) for i in range(nx+1) for y in (m,H-m)]+[(x,m+(H-2*m)*i/ny) for i in range(1,ny) for x in (m,W-m)]
    for k,(x,y) in enumerate(P): flower(x,y,u*.19,cs[1+k%2*2],cs[4]); 
    for i in range(nx): 
        for y in (m,H-m): x=m+(W-2*m)*(i+.5)/nx; leaf(x-u*.16,y,u*.32,0,cs[3+i%2])
    for i in range(ny):
        for x in (m,W-m): y=m+(H-2*m)*(i+.5)/ny; leaf(x,y-u*.16,u*.32,pi/2,cs[3+i%2])
    a=np.asarray(im,float); a=np.minimum(a,255); h=a[:H//2,:W//2]; h=np.concatenate([h,h[:,::-1]],1); a=np.concatenate([h,h[::-1]],0); im=Image.fromarray(a.astype('uint8')).resize((683 if ratio>1.2 else 1024,1024),Image.LANCZOS)
    a=np.asarray(im,float)/255; hh,ww=a.shape[:2]; yy,xx=np.mgrid[0:hh,0:ww]; knot=.90+.14*((np.sin(yy*pi/1.5)*.5+.5))+.10*(np.random.default_rng(8).random((hh,ww))-.5); fade=noise(4,4,seed+9)[:hh,:ww]; a=a*knot[...,None]*(.86+.28*fade)[...,None]; Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).save(OUT+name+'.jpg',quality=88)
def corredor():
    W,H=400,1600; im=Image.new('RGB',(W,H),(98,22,32)); d=ImageDraw.Draw(im)
    for a,b,c in ((0,10,(150,112,52)),(10,18,(60,12,20)),(40,46,(150,112,52)),(58,61,(150,112,52))): [d.rectangle(s,fill=c) for s in ((a,a,W-a,b),(a,H-b,W-a,H-a),(a,a,b,H-a),(W-b,a,W-a,H-a))]
    for y in range(120,H-80,110):
        x=W/2; d.polygon([(x,y-42),(x+30,y),(x,y+42),(x-30,y)],outline=(140,98,46),width=4); d.ellipse((x-7,y-7,x+7,y+7),fill=(150,112,52))
        for g in (-1,1): d.ellipse((x+g*92-9,y-9,x+g*92+9,y+9),fill=(122,40,42)); d.line((x+g*36,y,x+g*78,y),fill=(122,40,42),width=4)
    a=np.asarray(im,float)/255; k=np.random.default_rng(3).random((H,W)); a=a*(.88+.24*k)[...,None]; Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).save(OUT+'tapete-corredor.jpg',quality=88)
def livros(): # lombadas em quatro prateleiras
    rg=np.random.default_rng(12); W,H=1024,1024; im=Image.new('RGB',(W,H),(14,10,8)); d=ImageDraw.Draw(im); C=[(84,30,28),(40,58,50),(38,46,66),(96,72,42),(62,42,32),(120,104,78),(52,34,52),(30,30,32),(110,56,34)]
    for r in range(4):
        x=4; y1=(r+1)*256
        while x<W-14:
            w=int(rg.integers(20,48)); h=int(rg.integers(168,236)); c=np.array(C[rg.integers(len(C))])*rg.uniform(.7,1.15)
            if rg.random()<.07: x+=w; continue
            for i in range(w): s=.45+.75*np.sin(pi*(i+.5)/w)**.6; d.line((x+i,y1-h,x+i,y1),fill=tuple(int(min(255,v*s)) for v in c))
            g=(176,142,78) if rg.random()<.6 else tuple(int(v*.5) for v in c)
            for q in (.10,.14,.80,.84): d.line((x+3,y1-h*(1-q),x+w-4,y1-h*(1-q)),fill=g,width=2)
            if w>26: d.rectangle((x+6,y1-h*.72,x+w-7,y1-h*.50),fill=tuple(int(v*.55) for v in c)); [d.line((x+9,y1-h*t,x+w-10,y1-h*t),fill=g,width=2) for t in (.67,.61,.55)]
            x+=w+1
    im.save(OUT+'livros.jpg',quality=86)
for f in (ardosia,laje,marmore,ladrilho,cortada,carvalho,meia,movel_madeira,capitone,couro,tecido,pedra_lisa): f()
tapete('tapete-vermelho',[(74,20,22),(168,126,72),(30,26,34),(186,152,100),(112,40,34),(36,34,52)],4)
tapete('tapete-claro',[(178,160,126),(92,40,36),(52,58,72),(120,96,64),(206,190,156),(140,118,86)],9)
corredor(); livros(); json.dump(avg,open('/tmp/avg2.json','w')); print(json.dumps(avg,separators=(',',':')))
