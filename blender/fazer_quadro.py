"""Papéis do quadro de investigação: fotos reveladas em preto e branco (cenários do próprio jogo e retratos esculpidos por campo de distância),
   mapa com relevo e curvas de nível, recorte de jornal, laudo, bilhetes e a cortiça com a sombra de cada papel.
   Uso: python3 fazer_quadro.py pasta-das-fontes pasta-de-saida posicoes.json"""
import numpy as np, json, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter, map_coordinates
from skimage import measure
FT,OUT,POS=sys.argv[1:4];rng=np.random.default_rng(7);S=2
font=lambda n,s:ImageFont.truetype(f'{FT}/{n}.ttf',int(s*S))
ELITE,HAND,SERIF,MARK='special-elite','reenie-beanie','old-standard-tt','permanent-marker'
def fbm(w,h,k=5,base=4,seed=0,rough=.5):
    g=np.random.default_rng(seed);o=np.zeros((h,w));a=1
    for i in range(k):
        n=base*2**i;t=g.random((n+3,n+3));yy,xx=np.mgrid[0:h,0:w];o+=a*map_coordinates(t,[yy/h*n+1,xx/w*n+1],order=3,mode='reflect');a*=rough
    return (o-o.min())/(o.max()-o.min())
# ── papel: fibra, dobra, borda escurecida, mancha
def paper(w,h,rgb,seed,folds=0,ring=False,age=1.):
    W,H=w*S,h*S;n=fbm(W,H,6,3,seed);f=np.random.default_rng(seed+1).normal(size=(H,W));f=gaussian_filter(f,(.5,1.3))*.9
    yy,xx=np.mgrid[0:H,0:W];e=np.minimum(np.minimum(xx,W-xx),np.minimum(yy,H-yy))/S;edge=np.exp(-e/7.)*.5+np.exp(-e/26.)*.35
    v=1+(n-.5)*.20*age+f*.022-edge*(.32+.4*(n-.4))*age
    for i in range(folds):
        vert=i%2;p=(W if vert else H)*(.33+.34*(i//2) if folds>2 else .5);d=(xx if vert else yy)-p-6*(n-.5);v+=-.16*np.exp(-(d/1.6)**2)+.07*np.exp(-((d-3.2)/2.2)**2)+.035*np.sign(d)*np.exp(-np.abs(d)/60)
    c=np.array(rgb)/255.;im=np.stack([v*c[0],v*c[1]*(1-.05*edge*age),v*c[2]*(1-.18*edge*age-.05*(n>.6))],-1)
    if ring:
        cx,cy,R=W*.74,H*.72,20*S;d=np.hypot(xx-cx,yy-cy);r=np.exp(-((d-R)/(1.5*S))**2)*(.4+.6*fbm(W,H,3,3,seed+9))+.18*(d<R);im*=1-r[...,None]*np.array([.22,.32,.42])
    return Image.fromarray((np.clip(im,0,1)*255).astype('u1'))
def ink(im,f,strength=.93,seed=0,blur=.45): # tinta que falha na fibra
    m=Image.new('L',im.size,0);f(ImageDraw.Draw(m));a=gaussian_filter(np.asarray(m)/255.,blur*S*.5);n=np.random.default_rng(seed).normal(size=a.shape);a=np.clip(a*(1.04+gaussian_filter(n,1.1)*.55),0,1)*strength;return a
def lay(im,a,rgb):
    b=np.asarray(im)/255.;c=np.array(rgb)/255.;return Image.fromarray(((b*(1-a[...,None])+b*c*a[...,None])*255).astype('u1'))
# ── retratos: cabeça esculpida e fotografada
def head(kind,w=300,h=340):
    ys,xs=np.mgrid[0:h,0:w];fov=.92;yaw={0:.45,1:-.38,2:.15,3:.62}[kind]
    dx=(xs-w/2)/w*fov*w/h;dy=-(ys-h/2)/h*fov;dirv=np.stack([dx,dy,-np.ones_like(dx)],-1);dirv/=np.linalg.norm(dirv,axis=-1,keepdims=True);c,s=np.cos(yaw),np.sin(yaw)
    rot=lambda v:np.stack([v[...,0]*c-v[...,2]*s,v[...,1],v[...,0]*s+v[...,2]*c],-1);o=rot(np.array([0,-.12,4.9]));D=rot(dirv)
    def ell(p,c0,r):
        q=(p-np.array(c0))/np.array(r);k=np.linalg.norm(q,axis=-1);k2=np.linalg.norm(q/np.array(r),axis=-1)+1e-6;return k*(k-1)/k2
    def cap(p,a,b,r0,r1):
        a=np.array(a);b=np.array(b);d=b-a;t=np.clip(((p-a)@d)/(d@d),0,1);return np.linalg.norm(p-a-t[...,None]*d,axis=-1)-(r0+(r1-r0)*t)
    def su(a,b,k):
        q=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*q-k*q*(1-q)
    ss=lambda a,b,k:-su(-a,b,k)
    def sdf(p):
        m=p*np.array([1,1,1]);m=np.concatenate([np.abs(p[...,:1]),p[...,1:]],-1)
        d=su(ell(p,(0,.36,-.12),(.74,.88,.92)),ell(p,(0,-.38,.18),(.52,.66,.62)),.35);d=su(d,ell(p,(0,-.78,.50),(.24,.20,.24)),.22);d=su(d,ell(m,(.42,-.06,.42),(.24,.20,.30)),.18)
        d=ss(d,ell(m,(.30,.17,.92),(.19,.12,.24)),.10);d=su(d,cap(m,(.08,.33,.80),(.46,.33,.60),.07,.05),.10);d=su(d,cap(p,(0,.22,.78),(0,-.14,1.0),.065,.10),.09);d=su(d,ell(m,(.09,-.16,.90),(.08,.06,.09)),.05)
        d=su(d,ell(p,(0,-.44,.76),(.23,.065,.10)),.07);d=su(d,ell(m,(.74,.05,-.05),(.08,.20,.14)),.05);d=su(d,cap(p,(0,-.7,-.05),(0,-1.5,-.15),.36,.42),.12);skin=d
        sh=su(ell(p,(0,-2.55,-.12),(1.75,1.05,.72)),ell(p,(0,-2.2,.2),(.9,.8,.6)),.3);coat=su(sh,cap(m,(.42,-1.28,-.05),(.16,-1.9,.62),.14,.10),.08)
        if kind==0:
            brim=np.maximum(np.abs(p[...,1]-.62-.10*np.abs(p[...,0])**2+.10*(p[...,2]))-.03,np.hypot(p[...,0],p[...,2]*.88)-1.18);crown=su(ell(p,(0,.98,-.05),(.72,.56,.84)),brim,.08);dark=ss(crown,ell(p,(0,1.66,.1),(.2,.3,.8)),.2)
        elif kind==1:
            hair=np.maximum(ell(p,(0,.30,-.18),(.92,1.02,1.02)),-ell(p,(0,-.10,.95),(.56,.92,.72)));dark=su(hair,cap(m,(.72,.1,-.05),(.86,-1.55,.10),.26,.20),.25);dark=dark+.018*np.sin(p[...,0]*46+p[...,1]*5)*np.cos(p[...,2]*22)
        elif kind==2:
            hair=np.maximum(ell(p,(0,.40,-.16),(.80,.94,.99)),-ell(p,(0,.02,.90),(.66,.74,.62)));beard=np.maximum(ell(p,(0,-.62,.40),(.55,.56,.62)),-(ell(p,(0,-.30,1.0),(.40,.18,.34))));beard=np.maximum(beard,p[...,1]+.30);dark=np.minimum(hair,beard)+.012*np.sin(p[...,0]*60)*np.sin(p[...,1]*50)
        else:
            hood=np.maximum(ell(p,(0,.22,-.22),(1.04,1.24,1.18)),-ell(p,(0,.05,.86),(.62,.86,.86)));dark=su(hood,ell(p,(0,-1.5,-.1),(1.2,.7,.75)),.4)
        return skin,coat,dark
    t=np.full((h,w),2.6);hit=np.zeros((h,w),bool)
    for _ in range(70):
        p=o+D*t[...,None];q=np.minimum(np.minimum(*sdf(p)[:2]),sdf(p)[2]);t+=np.where(hit,0,np.clip(q*.8,-.2,.5));hit|=q<.004
    ok=hit&(t<9);p=o+D*t[...,None];e=.012;f=lambda p:np.minimum(np.minimum(*sdf(p)[:2]),sdf(p)[2])
    n=np.stack([f(p+np.array(v)*e)-f(p-np.array(v)*e) for v in np.eye(3)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9
    L=rot(np.array([-.62,.62,.62]));L/=np.linalg.norm(L);L2=rot(np.array([.9,.1,-.35]));L2/=np.linalg.norm(L2)
    shd=np.ones((h,w));tt=.06
    for _ in range(22):
        q=f(p+n*.02+L*tt);shd=np.minimum(shd,np.clip(9*q/tt,0,1));tt+=.09
    ao=np.clip(np.prod([np.clip(.35+f(p+n*k)/k*.65,0,1) for k in (.08,.2,.45)],0),0,1)
    a,b,c2=sdf(p);m=np.argmin(np.stack([a,b,c2]),0);alb=np.choose(m,[.62,.13,.07])
    ax=np.abs(p[...,0]);eye=(((ax-.29)/.115)**2+((p[...,1]-.155)/.050)**2<1)&(p[...,2]>.4)&(m==0);alb=np.where(eye,.30,alb);iris=(((ax-.285)/.045)**2+((p[...,1]-.16)/.052)**2<1)&(p[...,2]>.4)&(m==0);alb=np.where(iris,.02,alb)
    lid=(np.abs(p[...,1]-.205+.35*(ax-.29)**2)<.018)&(np.abs(ax-.29)<.13)&(p[...,2]>.4)&(m==0);brow=(np.abs(p[...,1]-.335+.5*(ax-.28)**2)<.034)&(np.abs(ax-.29)<.18)&(p[...,2]>.4)&(m==0);mouth=(np.abs(p[...,1]+.445)<.013)&(ax<.20)&(p[...,2]>.4)&(m==0);alb=np.where(lid|brow|mouth,.08,alb);lips=(np.abs(p[...,1]+.445)<.055)&(ax<.17)&(p[...,2]>.4)&(m==0)&~mouth;alb=np.where(lips,.40,alb)
    I=alb*(.10*ao+1.25*np.clip(n@L,0,1)*shd+.30*np.clip(n@L2,0,1)*ao)
    bg=.26+.22*np.exp(-(((xs-w*.38)/(w*.5))**2+((ys-h*.38)/(h*.6))**2))+.05*fbm(w,h,4,3,kind+20);I=np.where(ok,I,bg)
    return I
def develop(I,seed,sepia=.5,grain=.050,soft=1.0,gamma=.72,lift=.05): # revelar: foco mole, grão, contraste, vinheta
    g=np.random.default_rng(seed);h,w=I.shape;I=gaussian_filter(I,soft);I=np.clip(I/np.percentile(I,99.2),0,1)**gamma;I=I*I*(3-2*I)*.55+I*.45;I+=gaussian_filter(np.clip(I-.7,0,1),w*.02)*.6
    yy,xx=np.mgrid[0:h,0:w];I*=1-.42*np.clip(np.hypot((xx-w/2)/w,(yy-h/2)/h)*1.35,0,1)**2.2;n=gaussian_filter(g.normal(size=(h,w)),.75)*2.1;I=I+n*grain*(.5+I*(1.3-I)*1.6);I=lift+I*(.90-lift);I*=1-.10*fbm(w,h,3,2,seed+3)
    for _ in range(5): # riscos e poeira
        x0=g.random()*w;y0=g.random()*h;L=g.random()*40;I[(np.abs((xx-x0)-.1*(yy-y0))<.55)&(np.abs(yy-y0)<L)]+=.10
    c=np.stack([I*(1+.10*sepia),I,I*(1-.24*sepia)],-1);return Image.fromarray((np.clip(c,0,1)*255).astype('u1'))
def scene(n,box,**k):
    im=Image.open(f'quadro/{n}.jpg').convert('RGB').crop(box);a=(np.asarray(im)/255.)**1.6@np.array([.36,.52,.12]);return a
def photo(I,w,h,seed,cap=None,white=(224,214,190),**k):
    fr=paper(w,h,white,seed,age=.55);m=int(7*S);bw,bh=w*S-2*m,h*S-m-int(26*S);src=develop(I,seed,**k);r=max(bw/src.width,bh/src.height);src=src.resize((int(src.width*r)+1,int(src.height*r)+1),Image.LANCZOS);x0=(src.width-bw)//2;y0=(src.height-bh)//2;src=src.crop((x0,y0,x0+bw,y0+bh))
    a=Image.new('L',(bw,bh),255).filter(ImageFilter.GaussianBlur(1));fr.paste(src,(m,m));d=ImageDraw.Draw(fr);d.rectangle([m-1,m-1,m+bw,m+bh],outline=(70,62,50))
    if cap:fr=lay(fr,ink(fr,lambda q:q.text((w*S/2,h*S-15*S),cap,font=font(HAND,21),fill=255,anchor='mm'),.9,seed),(28,30,52))
    return fr
A={};AT=Image.new('RGB',(1024*S,768*S),(120,90,60))
def put(name,x,y,im):A[name]=[x,y,im.width//S,im.height//S];AT.paste(im,(x*S,y*S))
PW,PH=148,172;tag=iter(range(30,60))
crop=lambda n,b:scene(n,b)
put('p0',0,404,photo(head(0),PW,PH,31,'the preacher'))
put('p1',152,404,photo(crop('casa',(120,40,600,500)),PW,PH,32,'Ash Hill, 1971',gamma=.60))
put('p2',304,404,photo(crop('motel',(170,60,600,500)),PW,PH,33,'room 7',gamma=.55))
put('p3',456,404,photo(head(1),PW,PH,34,'Mary, 19'))
put('p4',608,404,photo(crop('carro',(20,100,560,480)),PW,PH,35,'plate: 0 T 83',gamma=.50))
put('p5',760,404,photo(crop('anjo',(470,130,640,420)),PW,PH,36,'it moved',gamma=.7,soft=1.6))
put('p6',0,580,photo(crop('tumulo',(180,120,640,520)),PW,PH,37,'empty',gamma=.75))
put('p7',152,580,photo(head(3)*np.linspace(1.1,.75,340)[:,None],PW,PH,38,'?????',soft=2.2,grain=.085))
# ── mapa
def mapa(w,h):
    W,H=w*S,h*S;z=fbm(W,H,5,2,11,.42);z=gaussian_filter(z,2*S);gy,gx=np.gradient(z);sh=np.clip(.5+(-gx*.7-gy*.7)*W*.10,0,1)
    base=np.asarray(paper(w,h,(213,200,160),12,folds=4,ring=False)).astype('f4')/255;forest=gaussian_filter(((fbm(W,H,6,4,13)>.52)&(z>.36)).astype('f4'),1.2*S);im=base*(1-forest[...,None]*np.array([.22,.13,.26]));im*=(.80+.36*sh)[...,None]
    lake=gaussian_filter((z<.24).astype('f4'),.8*S);im=im*(1-lake[...,None])+lake[...,None]*np.array([.47,.56,.55])*(.9+.1*base);sho=np.abs(lake-.5)<.16;im[sho]*=.66
    P=Image.fromarray((np.clip(im,0,1)*255).astype('u1'));dr=ImageDraw.Draw(P)
    ln=Image.new('L',(W,H),0);dl=ImageDraw.Draw(ln)
    for i,l in enumerate(np.arange(.26,.98,.038)):
        for c in measure.find_contours(z,l):
            if len(c)>40:dl.line([(q[1],q[0]) for q in c[::3]],fill=150 if i%5 else 235,width=1 if i%5 else 2)
    P=lay(P,np.asarray(ln)/255.*.62,(126,82,44))
    def path(pts,n=140):
        from scipy.interpolate import splprep,splev
        q=np.array(pts,'f8')*S;t,_=splprep([q[:,0],q[:,1]],s=0,k=min(3,len(q)-1));x,y=splev(np.linspace(0,1,n),t);j=np.random.default_rng(len(pts));return [(a+b,c+d) for a,b,c,d in zip(x,gaussian_filter(j.normal(size=n)*9,6),y,gaussian_filter(j.normal(size=n)*9,6))]
    river=path([(560,60),(470,96),(396,150),(330,160),(268,214),(210,300),(150,340),(120,400)]);dr=ImageDraw.Draw(P)
    for i in range(len(river)-1):dr.line(river[i:i+2],fill=(94,118,122),width=int((1.6+i*.018)*S))
    roads=[([(0,250),(90,236),(190,190),(290,196),(390,240),(480,232),(560,270)],4.4,(196,120,74)),([(290,196),(300,120),(350,60),(360,0)],3.0,(232,222,190)),([(190,190),(160,110),(90,60),(70,0)],2.6,(232,222,190)),([(390,240),(410,310),(380,360),(390,400)],3.0,(232,222,190)),([(410,310),(470,330),(520,390)],2.0,(232,222,190)),([(90,236),(80,320),(30,360)],2.0,(232,222,190))]
    for pts,wd,c in roads:
        q=path(pts);dr.line(q,fill=(74,56,40),width=int((wd+2.0)*S),joint='curve')
    for pts,wd,c in roads:dr.line(path(pts),fill=c,width=int(wd*S),joint='curve')
    rail=path([(0,130),(120,150),(250,250),(330,330),(340,400)]);dr.line(rail,fill=(60,48,40),width=S)
    for i in range(0,len(rail)-1,3):
        (a,b),(c,d)=rail[i],rail[i+1];L=max(1e-6,np.hypot(c-a,d-b));nx,ny=-(d-b)/L*3.2*S,(c-a)/L*3.2*S;dr.line([(a-nx,b-ny),(a+nx,b+ny)],fill=(60,48,40),width=S)
    g=np.random.default_rng(3)
    for cx,cy,n in ((292,200,34),(396,244,12),(92,238,9)): # vilarejo
        for _ in range(n):
            x,y=cx+g.normal()*20,cy+g.normal()*15;s=g.uniform(2,4.6);dr.rectangle([x*S,y*S,(x+s)*S,(y+s*g.uniform(.6,1.2))*S],fill=(64,46,36))
    def lab(q):
        for t,x,y,f,s,a in (('BLACK CREEK',318,176,SERIF,19,0),('Ash Hill',156,98,SERIF,14,0),('LAKE HARROW',70,62,SERIF,14,0),('St. Agnes',400,296,SERIF,13,0),('Old Mill Rd.',60,284,SERIF,10,0),('83',240,186,SERIF,12,0),('Quarry',452,372,SERIF,11,0),('COUNTY SURVEY MAP · SHEET 7',150,384,SERIF,10,0),('1412',212,66,SERIF,9,0),('987',480,36,SERIF,9,0)):q.text((x*S,y*S),t,font=font(f,s),fill=255)
        q.rectangle([10*S,10*S,(w-10)*S,(h-10)*S],outline=255,width=S);q.rectangle([14*S,14*S,(w-14)*S,(h-14)*S],outline=170,width=1)
        x,y=520,346;q.line([(x*S,(y+22)*S),(x*S,(y-20)*S)],fill=255,width=S);q.polygon([(x*S,(y-26)*S),((x-5)*S,(y-12)*S),((x+5)*S,(y-12)*S)],fill=255);q.text((x*S,(y-34)*S),'N',font=font(SERIF,12),fill=255,anchor='mm')
    P=lay(P,ink(P,lab,.9,5),(46,32,26))
    def red(q): # caneta vermelha: dois giros tortos, um X, setas e anotações
        for cx,cy,R,sd in ((182,118,30,1),(404,308,26,2),(486,250,22,3)):
            j=np.random.default_rng(sd);t=np.linspace(.3,.3+2*np.pi*1.75,120);rr=R*(1+.10*np.sin(t*1.3+sd)+.05*np.sin(t*2.7));pts=[((cx+a*np.cos(b)*1.12)*S,(cy+a*np.sin(b)*.94)*S) for a,b in zip(rr,t)]
            for i in range(len(pts)-1):q.line(pts[i:i+2],fill=255,width=int(S*(1.7+.7*np.sin(i*.15+sd))))
        for a,b in (((474,238),(500,262)),((500,238),(473,264))):q.line([(a[0]*S,a[1]*S),(b[0]*S,b[1]*S)],fill=255,width=int(2.6*S))
        q.text((214*S,120*S),'3 AM',font=font(HAND,30),fill=255);q.text((424*S,326*S),'who dug it??',font=font(HAND,24),fill=255)
    return lay(P,ink(P,red,.92,6,.5),(176,28,24))
put('mapa',0,0,mapa(560,400))
# ── jornal, laudo, bilhetes
LO='the sheriff said the door was locked from the inside when deputies arrived late on tuesday and that no window had been broken neighbors heard the bell of the old church ring nine times although the rope was cut down years ago a search of the woods north of the creek found only a shoe and a circle of burned grass the family asks anyone who saw a dark sedan near route 83 to call the office before nightfall'.split()
def cols(q,x,y,w,lines,size,f,seed,lead):
    g=np.random.default_rng(seed);i=int(g.integers(0,40));F=font(f,size)
    for k in range(lines):
        t='';last=k==lines-1
        while F.getlength(t+' '+LO[i%len(LO)])<w*S*(.55 if last else 1):t+=(' ' if t else '')+LO[i%len(LO)];i+=1
        ws=t.split();gap=(w*S-sum(F.getlength(a) for a in ws))/max(1,len(ws)-1) if not last else 3*S;X=x*S
        for a in ws:q.text((X,(y+k*lead)*S),a,font=F,fill=255);X+=F.getlength(a)+gap
def jornal(w,h):
    P=paper(w,h,(203,190,152),41,folds=1)
    def f(q):
        q.text((w/2*S,17*S),'The Harrow Sentinel',font=font(SERIF,20),fill=255,anchor='mm');q.line([(10*S,30*S),((w-10)*S,30*S)],fill=255,width=S);q.line([(10*S,32.5*S),((w-10)*S,32.5*S)],fill=255,width=1)
        q.text((w/2*S,48*S),'THIRD GIRL VANISHES',font=font(SERIF,16.5),fill=255,anchor='mm');q.text((w/2*S,67*S),'AT ASH HILL HOUSE',font=font(SERIF,16.5),fill=255,anchor='mm');cols(q,12,196,94,11,8.2,SERIF,1,9.2);cols(q,114,196,94,11,8.2,SERIF,2,9.2);cols(q,150,84,58,11,8.2,SERIF,3,9.2)
    P=lay(P,ink(P,f,.90,7),(34,28,24));I=develop(crop('casa',(60,60,620,500)),9,0,.02,1.2,.60);I=np.asarray(I.resize((132*S,104*S),Image.LANCZOS)).mean(-1)/255.
    yy,xx=np.mgrid[0:104*S,0:132*S];k=1.55*S;dots=.5+.5*np.cos((xx+yy)*np.pi/k)*np.cos((xx-yy)*np.pi/k);a=np.clip((dots-I*1.05+.12)*3.2,0,1);A0=np.zeros((h*S,w*S));A0[84*S:188*S,12*S:144*S]=a;return lay(P,A0*.88,(36,30,26))
put('jornal',564,0,jornal(220,300))
def laudo(w,h):
    P=paper(w,h,(214,203,172),51,folds=2,ring=True)
    def f(q):
        q.text((14*S,14*S),'COUNTY CORONER',font=font(ELITE,17),fill=255);q.text((14*S,34*S),'REPORT No. 0083-B',font=font(ELITE,11),fill=255);q.line([(14*S,50*S),((w-14)*S,50*S)],fill=255,width=S)
        for i,(a,b) in enumerate((('NAME','unknown'),('AGE','about 60 (?)'),('FOUND','St. Agnes, crypt 2'),('TIME','03:00'))):q.text((14*S,(58+i*15)*S),f'{a}: {b}',font=font(ELITE,11),fill=255)
        cols(q,14,126,w-28,8,10.2,ELITE,5,13);cols(q,14,244,w-28,3,10.2,ELITE,6,13);q.rectangle([60*S,140*S,150*S,149*S],fill=255);q.rectangle([14*S,179*S,96*S,188*S],fill=255)
    P=lay(P,ink(P,f,.86,8,.6),(38,32,34))
    def st(q):q.rectangle([10*S,8*S,150*S,42*S],outline=255,width=int(2.4*S));q.text((80*S,25*S),'CASE CLOSED',font=font(MARK,18),fill=255,anchor='mm')
    m=Image.new('L',(160*S,50*S),0);st(ImageDraw.Draw(m));m=m.rotate(13,expand=True,resample=Image.BICUBIC);M=np.zeros((h*S,w*S));y,x=226*S,58*S;hh=min(m.height,h*S-y);ww=min(m.width,w*S-x);M[y:y+hh,x:x+ww]=np.asarray(m)[:hh,:ww]/255.;M*=np.clip(fbm(w*S,h*S,6,8,77)*1.9-.15,0,1);return lay(P,M*.85,(150,28,24))
put('laudo',788,0,laudo(232,300))
def bilhete(w,h,rgb,seed,lines,size,f=HAND,lead=24,c=(30,30,56),y0=14,rule=False):
    P=paper(w,h,rgb,seed)
    if rule:
        def g(q):
            for y in range(34,h-8,17):q.line([(0,y*S),(w*S,y*S)],fill=160,width=S)
            q.line([(26*S,0),(26*S,h*S)],fill=210,width=S)
        P=lay(P,ink(P,g,.45,1),(120,120,150))
    def t(q):
        for i,l in enumerate(lines):q.text(((34 if rule else 13)*S,(y0+i*lead)*S),l,font=font(f,size),fill=255)
    return lay(P,ink(P,t,.92,seed),c)
put('bilhete',304,580,bilhete(180,180,(219,196,112),61,['salt the door','don\'t answer','the phone','','it knows my name'],26,lead=29))
put('ficha',488,580,bilhete(200,140,(222,215,196),62,['bell 9x = one of us','iron works. fire no.','ask the preacher','about 1911'],24,lead=29,y0=12,rule=True))
def tele(w,h):
    P=paper(w,h,(206,184,128),63,folds=1)
    def f(q):
        q.text((w/2*S,18*S),'WESTERN TELEGRAPH',font=font(SERIF,20),fill=255,anchor='mm');q.line([(12*S,32*S),((w-12)*S,32*S)],fill=255,width=S)
        for i,l in enumerate(('DO NOT COME HOME STOP','IT WEARS HIS FACE STOP','BURN THE LETTERS STOP')):q.text((22*S,(52+i*27)*S),l,font=font(ELITE,18),fill=255)
        q.text(((w-24)*S,150*S),'- E.',font=font(ELITE,18),fill=255,anchor='rm')
    return lay(P,ink(P,f,.88,12,.6),(40,32,32))
put('tele',692,580,tele(330,180))
def cart(w,h):
    P=paper(w,h,(196,170,128),64)
    def f(q):q.rectangle([6*S,6*S,(w-6)*S,(h-6)*S],outline=255,width=S);q.text((w/2*S,28*S),'STARLITE MOTEL',font=font(SERIF,21),fill=255,anchor='mm');q.text((w/2*S,50*S),'Route 83 · Black Creek',font=font(SERIF,12),fill=255,anchor='mm');q.text((w/2*S,74*S),'ROOM 7',font=font(ELITE,20),fill=255,anchor='mm')
    return lay(P,ink(P,f,.9,13),(104,28,24))
put('cartao',564,304,cart(220,96))
AT.resize((1024,768),Image.LANCZOS).save(OUT+'/quadro-papeis.jpg',quality=88)
# ── posições (cm, a partir do centro do quadro de 174 × 108) e cortiça com as sombras
L=[['mapa',1,0,68,48.6,.012],['p1',-46,33,20,23.2,-.06],['p0',-71,31,20,23.2,.07],['p2',-72,1,20,23.2,-.04],['p4',-48,-3,18.6,21.6,.05],['p3',-70,-31,20,23.2,.05],['bilhete',-43,-34,19,19,-.07],
   ['tele',-12,39,36,19.6,.03],['cartao',22,40,22,9.6,-.05],['jornal',49,24,26,35.4,-.025],['p5',74,33,18.6,21.6,.06],['laudo',73,-5,24,31,.035],['p6',48,-18,18.6,21.6,-.06],['p7',69,-37,18.6,21.6,.07],['ficha',-10,-39,25,17.5,.04],['quina',0,0,0,0,0]][:-1]
W,H,q=1044,648,6;n=fbm(W,H,7,8,81,.62);g=np.random.default_rng(5);c=np.ones((H,W));cell=np.zeros((H,W))
for s,a in ((1.1,.10),(2.4,.10),(5,.05)):c+=a*np.sign(k:=gaussian_filter(g.normal(size=(H,W)),s))*np.minimum(1,np.abs(k)/k.std())
c*=.92+.16*n;im=np.stack([c*.50,c*.335,c*.205],-1);sp=gaussian_filter((g.random((H,W))<.004).astype('f4'),1.1)*7;im*=1-np.clip(sp,0,.62)[...,None]
sm=Image.new('L',(W*2,H*2),0);d=ImageDraw.Draw(sm)
for _,x,y,w,h,a in L:
    ca,sa=np.cos(a),np.sin(a);d.polygon([((W/2+(x+u*w/2*ca-v*h/2*sa)*q)*2,(H/2-(y+u*w/2*sa+v*h/2*ca)*q)*2) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],fill=255)
sm=np.asarray(sm.resize((W,H),Image.LANCZOS))/255.;roll=lambda dx,dy:np.roll(np.roll(sm,dx,1),dy,0)
im*=(1-.62*gaussian_filter(roll(4,6),2.6)-.0)[...,None]*(1-.24*gaussian_filter(roll(7,11),9))[...,None]
yy,xx=np.mgrid[0:H,0:W];e=np.minimum(np.minimum(xx,W-xx),np.minimum(yy,H-yy));im*=(1-.5*np.exp(-e/14.))[...,None]
for _ in range(60):x,y=g.random()*W,g.random()*H;im[np.hypot(xx-x,yy-y)<1.5]*=.35
Image.fromarray((np.clip(im,0,1)*255).astype('u1')).save(OUT+'/quadro-cortica.jpg',quality=86)
json.dump({'a':A,'l':L},open(POS,'w'),separators=(',',':'))
