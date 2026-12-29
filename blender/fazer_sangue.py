"""Poça de sangue: espessura calculada pela distância até a borda, então a cor, o brilho e a quina molhada saem da mesma forma.
Uso: python3 fazer_sangue.py PASTA_DO_PROJETO"""
import sys,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf,distance_transform_edt as dt,label
R=sys.argv[1].rstrip('/')+'/antigo/';N=2048;M=1024;rg=np.random.default_rng(12);Y,X=np.mgrid[0:N,0:N]/N
srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,0,None)**(1/2.4)-.055)
def ruido(f,s,o=5,g=.5):
    a=np.zeros((N,N));q=1;r=np.random.default_rng(s)
    for i in range(o):
        n=int(f*2**i)+3;z=np.asarray(Image.fromarray(r.random((n,n)).astype('f4')).resize((N,N),Image.BICUBIC));a+=q*(z-.5);q*=g
    return a
sm=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
wx=X+.036*ruido(3,31)+.007*ruido(24,2,3);wy=Y+.036*ruido(3,33)+.007*ruido(24,4,3)
def bola(x,y,r,sx=1.,sy=1.,a=0.):dx,dy=wx-x,wy-y;u,v=dx*np.cos(a)+dy*np.sin(a),-dx*np.sin(a)+dy*np.cos(a);return (r*r)/((u/sx)**2+(v/sy)**2+1e-6)
# corpo da poça: lobos que se juntam, com um fio que escorre por uma junta do piso
F=sum(bola(*b) for b in [(.43,.44,.092,1.30,.92,.35),(.545,.50,.070,1.35,.80,.45),(.335,.455,.050,1.1,1.,0),(.50,.345,.036,1.0,1.25,.2),(.405,.545,.040,1.2,.9,.8),(.615,.435,.026),(.275,.375,.020,1.5,.9,.8)])
F+=sum(bola(.60+.030*i,.545+.022*i+.006*np.sin(i*1.9),.020-.0013*i) for i in range(10));poca=F>1.55
# gotas satélites: redondas perto, com rabicho para fora quando voaram mais longe
got=np.zeros((N,N),bool);cx,cy=.44,.43
for i in range(150):
    a=rg.normal(.75,.75) if rg.random()<.62 else rg.random()*6.283;d=.17+abs(rg.normal(0,.17));x,y=cx+np.cos(a)*d,cy+np.sin(a)*d*.95;r=.0014+.0085*rg.random()**3.2
    if not(.02<x<.98 and .02<y<.98):continue
    k=1+min(2.2,max(0,(d-.24)*7))*rg.random();x0,x1,y0,y1=[int(np.clip(v,0,1)*N) for v in (x-.05,x+.05,y-.05,y+.05)];s=np.s_[y0:y1,x0:x1];dx,dy=X[s]-x,Y[s]-y;u,v=dx*np.cos(a)+dy*np.sin(a),-dx*np.sin(a)+dy*np.cos(a)
    t=np.clip(-u/(r*k*2.2),0,1);got[s]|=(np.hypot(u/np.where(u<0,k*1.9,1.),v*(1+1.6*t))+r*.07*np.sin(np.arctan2(v,u)*3+i)+r*.04*np.sin(np.arctan2(v,u)*5+i*2))<r
cheio=poca|got
# arrasto: algo saiu daqui puxado; fios paralelos que perdem tinta
a=2.55;u=(X-.36)*np.cos(a)+(Y-.52)*np.sin(a);v=-(X-.36)*np.sin(a)+(Y-.52)*np.cos(a)+.018*np.sin(u*9);larg=.060+.018*np.sin(u*14+1);cerda=np.asarray(Image.fromarray(np.random.default_rng(5).random((1,64)).astype('f4')).resize((N,1),Image.BICUBIC))[0]
fio=cerda[np.clip(((v/.09+1)*.5*N).astype(int),0,N-1)];fim=.34+.10*(fio-.5);rastro=sm(u,-.02,.03)*(1-sm(u,fim-.16,fim))*(1-sm(np.abs(v),larg*.72,larg));rastro*=sm(fio+.30*ruido(30,8,3)+.35*(1-u/.34),.40,.78);rastro=np.clip((rastro*.75+.25*sm(u,-.02,.03)*(1-sm(u,.10,.27))*(1-sm(np.abs(v),larg*.55,larg*.95)))*(.95-1.3*np.clip(u,0,1)),0,1);rastro=gf(rastro,1.2)
D=dt(cheio);D=gf(D,1.2);px=N/1024;esp=1-np.exp(-D/(17*px));esp*=.90+.20*ruido(6,9,4);esp=np.clip(esp,0,1);A=sm(gf(cheio.astype(float),1.1),.25,.75)
borda=np.exp(-(D/(3.2*px))**2)*A;seco=sm(ruido(7,21,5)+.12,.02,.30)*(1-sm(D,14*px,46*px))*A # beirada já secando em alguns trechos
coag=sm(ruido(11,22,5),.10,.34)*sm(D,26*px,70*px)
fino=np.array([.088,.0030,.0030]);fundo=np.array([.0165,.0010,.0014]);c=fino+(fundo-fino)*sm(esp,.02,.60)[...,None];c*=(1-.62*borda)[...,None];c=c*(1-.45*seco[...,None])+np.array([.030,.0050,.0040])*.45*seco[...,None];c*=(1-.38*coag)[...,None]
cr=np.array([.048,.0040,.0040])*(.8+.5*fio)[...,None];ra=rastro*(1-A)*.88;al=A*(.86+.13*sm(esp,0,.4));T=al+ra*(1-al);c=(c*al[...,None]+cr*(ra*(1-al))[...,None])/np.maximum(T,1e-4)[...,None]
# cor continua para fora da borda, senão a miniatura da textura clareia o contorno
ix=dt(T<.02,return_distances=False,return_indices=True);c=c[tuple(ix)]
h=esp*.0052+coag*.0006+rastro*(1-A)*.0002*fio;gx,gy=np.gradient(gf(h,1.),2.55/N)[::-1];n=np.stack([-gx,gy,np.ones_like(h)],2);n/=np.linalg.norm(n,axis=2,keepdims=True)
rug=np.where(A>.5,.10+.42*seco+.22*coag+.10*borda,.62)
q=lambda a:Image.fromarray(np.clip(a*255,0,255).astype('u1')).resize((M,M),Image.LANCZOS)
q(np.dstack([srgb(c),T])).save(R+'sangue.webp',quality=90,method=6,exact=True);q(n*.5+.5).save(R+'sangue-normal.jpg',quality=88);q(np.repeat(rug[...,None],3,2)).save(R+'sangue-aspereza.jpg',quality=84)
fundo=Image.new('RGB',(M,M),(120,92,66));im=Image.open(R+'sangue.webp');fundo.paste(im,(0,0),im);fundo.save('/tmp/sangue.png')
