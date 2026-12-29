"""Sedã e furgão esculpidos por campos de distância. Só a metade esquerda é guardada: o jogo espelha.
   Uso: python3 esculpir_carros.py pasta    Medidas em cm; x = comprimento (frente no negativo), y = altura, z = largura."""
import numpy as np, sys
from scipy.ndimage import gaussian_filter
from esculpir import Barro,su,ss,grava
from scipy.interpolate import PchipInterpolator as Curva, RegularGridInterpolator as Leitor
def sm(a,b,k):return -su(-a,-b,k)
def caixa(p,lo,hi,r=2.):
    q=[np.abs(p[i]-(lo[i]+hi[i])/2)-(hi[i]-lo[i])/2+r for i in range(3)];return np.sqrt(sum(np.maximum(a,0)**2 for a in q))+np.minimum(np.maximum(q[0],np.maximum(q[1],q[2])),0)-r
g=lambda v,c,s:np.exp(-((v-c)/s)**2)
class Medidor: # acha a lataria a partir de fora, para as frestas e frisos assentarem nela
    def __init__(s,b,d):s.b=b;s.f=Leitor((b.X[:,0,0],b.Y[0,:,0],b.Z[0,0,:]),d,bounds_error=False,fill_value=9.)
    def bate(s,p,eixo,de,ate):
        q=np.repeat(np.array([p],'f8'),900,0);q[:,eixo]=np.linspace(de,ate,900);v=s.f(q);k=np.argmax(v<0);k=max(k,1);a,c=v[k-1],v[k];return q[k-1,eixo]+(q[k,eixo]-q[k-1,eixo])*a/(a-c+1e-9)
    def lado(s,x,y):return s.bate((x,y,0),2,100,20)
    def topo(s,x,z):return s.bate((x,0,z),1,s.b.Y.max(),40)
    def linha(s,P,passo=7.,eixo='z'):
        o=[];P=np.array(P,'f8')
        for a,c in zip(P,P[1:]):
            n=max(1,int(np.ceil(np.linalg.norm(c-a)/passo)))
            for i in range(n+(c is P[-1] or np.array_equal(c,P[-1]))):o.append(a+(c-a)*i/n)
        return [[round(float(v),2) for v in ((u,w,s.lado(u,w)) if eixo=='z' else (u,s.topo(u,w),w))] for u,w in o]
    def faixa(s,x0,x1,ys,passo=14): # tira larga colada na lateral
        n=max(1,int(np.ceil((x1-x0)/passo)));return [[[round(float(v),2) for v in (x,y,s.lado(x,y))] for y in ys] for x in np.linspace(x0,x1,n+1)]
def vidro(f,us,vs):return [[[round(float(q),2) for q in f(u,v)] for v in vs] for u in us]
RODAS=(-165.,168.)
def sedan(pasta): # chapa lisa, teto reto e cabine em trapézio, como no primeiro carro do jogo
    b=Barro((-296,16,-2.6),(298,147,102),1.3);X,Y,Z=b.X,b.Y,b.Z;p=(X,Y,Z)
    W=88-2.5*np.clip((-X-200)/80,0,1)**2-2.5*np.clip((X-210)/75,0,1)**2;lado=np.where(Y>66,-(Y-66)*.09,-(66-Y)*.025)-3*np.clip((36-Y)/12,0,1)**2;ro=np.minimum(*[np.hypot(X-w,Y-32) for w in RODAS])
    T=Curva([-300,-280,-262,-105,30,165,255,284,300],[78,80,82.5,88.5,89.5,90,86.5,83,82])(X)-.0003*Z**2
    xf=-280+2.5*(Z/88)**2+.10*np.clip(60-Y,0,60);xr=283-2.5*(Z/88)**2-.06*np.clip(Y-60,0,40)
    d=sm(Z-(W+lado),Y-T,8);d=sm(d,xf-X,7);d=sm(d,X-xr,7);d=sm(d,25-Y,3)
    d=ss(d,caixa(p,(-300,57.5,-90),(-274,73.5,50),1.),.5);d=ss(d,caixa(p,(279.5,60,40),(300,72,83),1.),.5);d=np.maximum(d,-np.maximum(ro-38.5,56-Z))
    cheio=d.copy();R=np.maximum(np.maximum(168-X,X-270),Z-70);tampa=np.maximum(np.maximum(cheio,-(cheio+2.6)),np.maximum(R,76-Y))
    d=np.maximum(d,-np.maximum(R-1.0,(T-3.6)-Y));d=np.maximum(d,-caixa(p,(174,44,-90),(264,120,54),4))
    wc=71-(Y-88)*.12;Tt=139-.0006*Z**2-.0002*(X-28)**2;pf=-(X-.0006*Z**2+104)*.645+(Y-88)*.764;pt=(X+.0006*Z**2-160)*.632+(Y-88)*.775
    c=sm(sm(Z-wc,Y-Tt,2.6),sm(pf,pt,2),2.6);casca=np.maximum(np.maximum(c,-(c+3.8)),86-Y)
    jan=sm(sm(pf+5.4,pt+6,1.5),sm(Y-(Tt-5.4),92-Y,1.5),1.5);jan=np.maximum(jan,2.6-np.abs(X-30));casca=np.maximum(casca,-np.maximum(jan,44-Z))
    for q in (pf,pt):casca=np.maximum(casca,-sm(sm(Z-(wc-4.6),91.4-Y,1.5),sm(Y-(Tt-4.6),np.abs(q)-9,1),1.5))
    casca=gaussian_filter(casca,.6);d=np.maximum(d,-np.maximum(caixa(p,(-102,36,-90),(158,118,68.5),3),np.where(Y>80,c+3.2,-99.)));d=su(d,casca,.8);M=Medidor(b,cheio)
    px=lambda y,z,f:(-104+.0006*z**2+(y-88)*1.184+1.6) if f else (160-.0006*z**2-(y-88)*1.226-1.6);larg=lambda y:71-(y-88)*.12;alto=lambda u,t:90.6+(134-.0006*(u*60)**2-90.6)*t
    V=[vidro(lambda u,t:(px(alto(u,t),u*(larg(alto(u,t))-4),f),alto(u,t),u*(larg(alto(u,t))-4)),np.linspace(-1,1,7),(0,1)) for f in (1,0)]
    lat=lambda x0,x1:vidro(lambda u,y:(x0(y)+(x1(y)-x0(y))*u,y,larg(y)-1.7),(0,.5,1),(91.2,133.2));pa=lambda y:-104+(y-88)*1.184+8;pc=lambda y:160-(y-88)*1.226-9;V2=[lat(pa,lambda y:29),lat(lambda y:31,pc)]
    L=dict(frestas=[M.linha([(-98,82),(-98,34)]),M.linha([(30,82),(30,34)]),M.linha([(134,82),(134,64)]),M.linha([(-98,34),(126,34)]),M.linha([(-264,71),(-108,71)],9,'y'),M.linha([(-264,0),(-264,71)],9,'y')],frisos=[M.linha([(-262,73.4),(262,73.4)],24)],vidros=V,vidrosl=V2)
    grava('seda',b,d,3900,pasta+'/seda.json',extra=L,meio=True,ao=.3);grava('sedat',b,tampa,200,pasta+'/sedat.json',meio=True,ao=.1)
VAN=(-171.,165.)
def furgao(pasta): # caixa alta de teto quase reto e quina curta, como na primeira versão
    b=Barro((-300,18,-3.2),(302,234,104),1.6);X,Y,Z=b.X,b.Y,b.Z;p=(X,Y,Z);ro=np.minimum(*[np.hypot(X-w,Y-35) for w in VAN])
    W=92-2*np.clip((-X-220)/70,0,1)**2;lado=-np.clip(Y-104,0,200)*.018-.00022*np.clip(Y-104,0,200)**2-.00035*np.clip(104-Y,0,200)**2-.000012*(X-30)**2-3*np.clip((42-Y)/14,0,1)**2
    rampa=lambda v,a,b,k:np.clip((v-a)/k,0,1)*np.clip((b-v)/k,0,1);liso=lambda t:t*t*(3-2*t)
    for a,c in((-74,34),(54,266)):lado=lado-1.7*liso(rampa(X,a,c,5.))*liso(rampa(Y,137,197,5.)) # chapas estampadas no lugar das janelas
    lado=lado+1.5*np.exp(-((Y-120)/3.6)**2)*np.clip((X+262)/30,0,1)-.9*liso(rampa(Y,50,84,5.))*liso(rampa(X,-116,112,6.)) # vinco na cintura e almofada embaixo
    lado=lado+2.6*np.exp(-((ro-46)/3.4)**2)*(Y<92) # beiço dos para-lamas
    pf=-(X-.0005*Z**2+218)*.875+(Y-128)*.485;Tt=219-.0011*Z**2-.00012*(X-40)**2
    alto=sm(sm(Z-(W+lado),Y-Tt,9),pf,8);nariz=sm(sm(Z-(W+lado),Y-(119+(X+280)*.13-.0004*Z**2),8),sm((-284+3*(Z/92)**2+.13*np.clip(Y-70,0,90))-X,X+150,6),8)
    d=su(alto,nariz,2);d=sm(d,X-(284-.012*np.clip(Y-120,0,200)),7);d=sm(d,30-Y,3)
    d=np.maximum(d,-np.maximum(ro-41.5,58-Z));cheio=d.copy()
    oco=np.maximum(np.maximum(d+4.2,48-Y),np.maximum(-208-X,X-292));oco=np.maximum(oco,np.where(ro<46,Z-54,-99));d=np.maximum(d,-oco);Tj=Y-(Tt-26)
    j=sm(sm(pf+12,X+104,2),sm(Tj,134-Y,2),2);d=np.maximum(d,-np.maximum(j,50-Z));wj=W+lado;d=np.maximum(d,-sm(sm(Z-(wj-13),136-Y,2),sm(Tj+2,np.abs(pf)-10,1),2))
    # as duas folhas de trás são chapas planas com janela, montadas no jogo
    R=np.maximum(np.maximum(Z-72,Y-196),np.maximum(48-Y,270-X));d=gaussian_filter(d,.6);d=np.maximum(d,-(R-1.0));M=Medidor(b,cheio)
    px=lambda y,z:-218+.0005*z**2+(y-128)*.554+2;larg=lambda y:91.6-.018*np.clip(y-104,0,99)-.00022*np.clip(y-104,0,99)**2;alto=lambda u,t:135.2+(186.5-.0011*(u*78)**2-135.2)*t
    V=[vidro(lambda u,t:(px(alto(u,t),u*(larg(alto(u,t))-12)),alto(u,t),u*(larg(alto(u,t))-12)),np.linspace(-1,1,7),(0,1))];V2=[vidro(lambda u,y:(px(y,84)+11+(-103-px(y,84)-11)*u,y,larg(y)-2.6),(0,.5,1),(133,194))]
    F=[M.faixa(-270,277,(90,96,102)),M.faixa(-270,277,(104.5,107))]
    L=dict(frestas=[M.linha([(-212,118),(-212,82)]),M.linha([(-96,204),(-96,45)],12),M.linha([(-84,204),(-84,45)],12),M.linha([(44,204),(44,45)],12)]+[M.linha([(x,0),(x,72)],18,'y') for x in (-110,-35,40,115,190)],
      frisos=[M.linha([(-60,127),(270,127)],24),M.linha([(-140,204.5),(268,204.5)],24)],faixas=F,vidros=V,vidrosl=V2)
    grava('van',b,d,5200,pasta+'/van.json',extra=L,meio=True,ao=.2,agg=4)
if __name__=='__main__':
    for f in (sedan,furgao):
        if len(sys.argv)<3 or sys.argv[2]==f.__name__:f(sys.argv[1])
