"""Poça de sangue: o contorno é arredondado pela tensão da superfície, a beirada sobe rápido e o meio é plano e escuro.
Uso: python3 fazer_sangue.py PASTA_DO_PROJETO"""
import sys,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf,distance_transform_edt as dt
R=sys.argv[1].rstrip('/')+'/antigo/';N=2048;M=1024;rg=np.random.default_rng(23);Y,X=np.mgrid[0:N,0:N]/N
srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,0,None)**(1/2.4)-.055)
def ruido(f,s,o=5,g=.5):
    a=np.zeros((N,N));q=1;r=np.random.default_rng(s)
    for i in range(o):
        n=int(f*2**i)+3;z=np.asarray(Image.fromarray(r.random((n,n)).astype('f4')).resize((N,N),Image.BICUBIC));a+=q*(z-.5);q*=g
    return a
sm=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
wx=X+.075*ruido(2.6,31,3)+.026*ruido(7,2,3);wy=Y+.075*ruido(2.6,33,3)+.026*ruido(7,4,3)
def cap(x0,y0,x1,y1,r0,r1): # gota comprida entre dois pontos, com raio que muda
    dx,dy=x1-x0,y1-y0;t=np.clip(((wx-x0)*dx+(wy-y0)*dy)/(dx*dx+dy*dy+1e-9),0,1);return np.hypot(wx-x0-dx*t,wy-y0-dy*t)-(r0+(r1-r0)*t)
def une(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
# corpo: três massas que escorreram juntas, um braço que seguiu o desnível e uma poça menor quase solta
d=cap(.40,.44,.53,.50,.135,.120)
for q,k in [((.33,.49,.36,.56,.075,.060),.05),((.56,.40,.60,.38,.070,.045),.05),((.45,.56,.50,.63,.060,.050),.045),((.58,.52,.665,.575,.060,.030),.05),((.665,.575,.69,.625,.026,.020),.02),((.30,.40,.235,.375,.050,.022),.04),((.38,.62,.375,.675,.045,.018),.03),((.50,.33,.535,.285,.050,.026),.035)]:d=une(d,cap(*q),k)
m=gf((d<0).astype(float),13);poca=m>.5 # arredonda: líquido não faz ponta
cheio=poca.copy()
def gota(x,y,r,a=0.,k=1.):
    global cheio
    if not(.015<x<.985 and .015<y<.985):return
    e=max(.012,r*k*2.4);s=np.s_[int(max(0,y-e)*N):int(min(1,y+e)*N)+1,int(max(0,x-e)*N):int(min(1,x+e)*N)+1];dx,dy=X[s]-x,Y[s]-y;u,v=dx*np.cos(a)+dy*np.sin(a),-dx*np.sin(a)+dy*np.cos(a);p=rg.random()*6.28;w=np.arctan2(v,u)
    cheio[s]|=np.hypot(u/k,v*(1+.35*(k-1)*np.clip(u/(r*k),0,1)))*(1+.045*np.sin(w*3+p)+.03*np.sin(w*5+p*2))<r
for x,y,q in [(.715,.668,.0125),(.738,.692,.0062),(.205,.352,.0098),(.372,.722,.0082),(.392,.741,.0040),(.565,.248,.0088),(.70,.55,.0048)]:gota(x,y,q,rg.random()*3,1+.25*rg.random()) # poças pequenas que se soltaram da maior
# pingos: alguém saiu andando daqui e foi pingando
x,y=.33,.31
for i in range(9):
    a=-2.25+.16*np.sin(i*1.7);p=.040+.016*rg.random();x+=np.cos(a)*p+rg.normal(0,.007);y+=np.sin(a)*p+rg.normal(0,.007);r=.0085*(1-.055*i)*(.65+.6*rg.random());gota(x,y,r)
    for _ in range(rg.integers(0,4)):b=rg.random()*6.28;q=r*(1.7+1.8*rg.random());gota(x+np.cos(b)*q,y+np.sin(b)*q,.0010+.0011*rg.random(),b,1+.5*rg.random())
# respingos do impacto, quase todos para um lado, miúdos e com poucos grandes
for i in range(95):
    a=rg.normal(-.55,.42) if rg.random()<.72 else rg.random()*6.283;q=.20+abs(rg.normal(0,.13));r=.0011+.0062*rg.random()**4;gota(.47+np.cos(a)*q*1.12,.45+np.sin(a)*q,r,a,1+min(1.5,max(0,(q-.25)*6))*rg.random())
px=N/1024;D=gf(dt(cheio),1.);A=sm(gf(cheio.astype(float),1.2),.25,.75)
quina=np.sqrt(np.clip(1-(1-np.clip(D/(7*px),0,1))**2,0,1));prof=1-np.exp(-D/(17*px))
borda=np.exp(-((D-1.6*px)/(1.7*px))**2)*A;seco=sm(ruido(5,21,4),.06,.34)*(1-sm(D,6*px,26*px))*A;onda=ruido(4,9,3)
fino=np.array([.064,.0022,.0022]);fundo=np.array([.0150,.0005,.0008]);c=fino+(fundo-fino)*sm(prof+.10*onda,.10,.92)[...,None]
c*=(1-.42*borda)[...,None];c=c*(1-.50*seco[...,None])+np.array([.026,.0040,.0034])*.50*seco[...,None]
T=A*(.90+.098*sm(D,1*px,7*px))
ix=dt(T<.02,return_distances=False,return_indices=True);c=c[tuple(ix)] # cor continua para fora, senão a miniatura clareia o contorno
h=quina*.0046+prof*.0006+onda*.0007*prof;gx,gy=np.gradient(gf(h,1.1),2.55/N)[::-1];n=np.stack([-gx,gy,np.ones_like(h)],2);n/=np.linalg.norm(n,axis=2,keepdims=True)
rug=np.where(A>.5,.085+.40*seco+.05*borda,.62)
q=lambda a:Image.fromarray(np.clip(a*255,0,255).astype('u1')).resize((M,M),Image.LANCZOS)
q(np.dstack([srgb(c),T])).save(R+'sangue.webp',quality=90,method=6,exact=True);q(n*.5+.5).save(R+'sangue-normal.jpg',quality=90);q(np.repeat(rug[...,None],3,2)).save(R+'sangue-aspereza.jpg',quality=84)
