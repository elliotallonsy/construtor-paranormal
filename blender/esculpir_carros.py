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
def sedan(pasta):
    b=Barro((-296,16,-2.6),(298,147,102),1.3);X,Y,Z=b.X,b.Y,b.Z;p=(X,Y,Z)
    W=90-5.5*np.clip((-X-140)/140,0,1)**2-5*np.clip((X-170)/112,0,1)**2
    lado=np.where(Y>67,-(Y-67)*.21,-(67-Y)*.055)-5.5*np.clip((40-Y)/16,0,1)**2+2.2*g(X,160,66)*g(Y,82,13)+1.0*g(X,-170,60)*g(Y,80,12)
    ro=np.minimum(*[np.hypot(X-w,Y-32) for w in RODAS]);lado=lado+1.7*g(ro,40.5,2.6)*(Y>26)
    T0=Curva([-300,-280,-255,-180,-100,0,110,180,250,284,300],[76,79.5,83.5,88.5,92.4,93,93,92,89,85,82])(X)
    T=T0+2.6*g(Z,73.5,6)*np.clip((np.abs(X-8)-80)/40,0,1)-.00045*Z**2+2.0/(1+np.exp((Z-(30+(X+280)*.05))/1.3))*np.clip((X+276)/30,0,1)*np.clip((-104-X)/22,0,1)
    xf=-283+8*(Z/88)**2+.10*np.clip(76-Y,0,60);xr=286-7*(Z/88)**2-.10*np.abs(Y-72)
    d=sm(Z-(W+lado),Y-T,4.2);d=sm(d,xf-X,5);d=sm(d,X-xr,5);d=sm(d,25-Y,3)
    d=ss(d,caixa(p,(-300,53,-90),(-272,75.5,79),3),1.) # vão da grade e dos faróis
    d=ss(d,caixa(p,(279,57,24),(300,76,79.5),2.4),.8) # vão das lanternas
    d=np.maximum(d,-np.maximum(ro-38.5,56-Z)) # caixas de roda
    cheio=d.copy();R=np.maximum(np.maximum(113-X,X-273),Z-67.5);tampa=np.maximum(np.maximum(cheio,-(cheio+2.6)),np.maximum(R,78-Y))
    d=np.maximum(d,-np.maximum(R-1.0,(T-3.6)-Y)) # rebaixo da tampa
    d=np.maximum(d,-caixa(p,(121,44,-90),(264,120,63),5));
    # cabine: casca com colunas finas e vidros à parte
    wc=78-(Y-92)*.33;Tt=140-.0024*Z**2-.0013*(X-10)**2;pf=-(X-.0022*Z**2+100)*.60+(Y-92)*.80;pt=(X+.0020*Z**2-122)*.57+(Y-92)*.82
    c=sm(sm(Z-wc,Y-Tt,6),sm(pf,pt,2),5);casca=np.maximum(np.maximum(c,-(c+3.8)),90-Y)
    topo=Y-(Tt-5.6);jan=sm(sm(pf+6.5,pt+15,3),sm(topo,95.4-Y,2),3);jan=np.maximum(jan,3.0-np.abs(X-7));casca=np.maximum(casca,-np.maximum(jan,44-Z))
    for q in (pf,pt):casca=np.maximum(casca,-sm(sm(Z-(wc-7),94.6-Y,3),sm(Y-(Tt-4.6),np.abs(q)-9,1),3))
    casca=gaussian_filter(casca,.75);d=np.maximum(d,-np.maximum(caixa(p,(-98,36,-90),(100,118,75.5),4),np.where(Y>84,c+3.2,-99.))) # o vão do interior não passa da cabine
    d=su(d,casca,1.6);M=Medidor(b,np.minimum(cheio,casca))
    px=lambda y,z,f:(-100+.0022*z**2+(y-92)*.80/.60+1.6) if f else (122-.0020*z**2-(y-92)*.82/.57-1.6);larg=lambda y:78-(y-92)*.33
    alto=lambda u,t:93.6+(131.9-.0024*(u*60)**2-93.6)*t # o alto do vidro acompanha a curva do teto
    V=[vidro(lambda u,t:(px(alto(u,t),u*(larg(alto(u,t))-6),f),alto(u,t),u*(larg(alto(u,t))-6)),np.linspace(-1,1,13),(0,1)) for f in (1,0)]
    lat=lambda x0,x1:vidro(lambda u,y:(x0(y)+(x1(y)-x0(y))*u,y,larg(y)-2.6),(0,.5,1),(94,127.5));pa=lambda y:-100+.0022*70**2+(y-92)*.80/.60+7;pc=lambda y:122-.0020*70**2-(y-92)*.82/.57-17
    V2=[lat(pa,lambda y:6),lat(lambda y:8,pc)]
    L=dict(frestas=[M.linha([(-91,91),(-92,60),(-88,33)]),M.linha([(7,91.5),(7,33)]),M.linha([(103,91),(105,64),(113,52),(125,43)]),M.linha([(-88,33),(122,33)]),M.linha([(-267,63.5),(-190,65),(-106,66)],9,'y'),M.linha([(-267,0),(-267,63.5)],9,'y'),M.linha([(205,76),(220,76),(220,66),(205,66),(205,76)],5)],
      frisos=[M.linha([(-268,67.4),(-187,67.4)],16),M.linha([(-143,67.4),(146,67.4)],16),M.linha([(190,67.4),(276,67.4)],16),M.linha([(-126,35),(129,35)],20),M.linha([(-90,94.2),(108,94.2)],14)],vidros=V,vidrosl=V2)
    grava('seda',b,d,4600,pasta+'/seda.json',extra=L,meio=True,ao=.3);grava('sedat',b,tampa,260,pasta+'/sedat.json',meio=True,ao=.1)
VAN=(-171.,165.)
def furgao(pasta):
    b=Barro((-300,18,-3.2),(302,234,104),1.6);X,Y,Z=b.X,b.Y,b.Z;p=(X,Y,Z);ro=np.minimum(*[np.hypot(X-w,Y-35) for w in VAN])
    W=93.5-5*np.clip((-X-200)/90,0,1)**2;lado=-np.clip(Y-118,0,200)*.10-np.clip(118-Y,0,200)*.028-5*np.clip((46-Y)/18,0,1)**2+2.2*g(ro,43.5,3.2)*(Y>28)
    painel=np.minimum(np.minimum(X+22,262-X),np.minimum(Y-128,194-Y));lado=lado-1.5/(1+np.exp(-np.clip(painel,-30,30)/.7)) # chapa estampada
    pf=-(X-.0022*Z**2+224)*.875+(Y-128)*.485;Tt=222-.0017*Z**2-.0002*(X-40)**2
    alto=sm(sm(Z-(W+lado),Y-Tt,13),pf,6);nariz=sm(sm(Z-(W+lado),Y-(118+(X+286)*.17-.0011*Z**2),7),sm((-287+9*(Z/92)**2+.05*np.abs(Y-88))-X,X+150,5),7)
    d=su(alto,nariz,2);d=sm(d,X-(286-3*(Z/92)**2-.012*np.clip(Y-120,0,200)),6);d=sm(d,30-Y,3)
    d=ss(d,caixa(p,(-310,72,-90),(-279,105,80),4),1.2);d=np.maximum(d,-np.maximum(ro-41.5,58-Z));cheio=d.copy()
    oco=np.maximum(np.maximum(d+4.2,48-Y),np.maximum(-214-X,X-292));oco=np.maximum(oco,np.where(ro<46,Z-54,-99))
    d=np.maximum(d,-oco);Tj=Y-(Tt-19)
    j=sm(sm(pf+9,X+100,3),sm(Tj,131-Y,2),4);d=np.maximum(d,-np.maximum(j,50-Z));wj=W+lado;d=np.maximum(d,-sm(sm(Z-(wj-9),131-Y,4),sm(Tj+2,np.abs(pf)-10,1),4))
    # as duas folhas de trás são chapas planas com janela, montadas no jogo
    R=np.maximum(np.maximum(Z-72,Y-196),np.maximum(48-Y,272-X));d=gaussian_filter(d,.6);d=np.maximum(d,-(R-1.0))
    M=Medidor(b,cheio);px=lambda y,z:-224+.0022*z**2+(y-128)*.485/.875+2;larg=lambda y:93.5-.10*np.clip(y-118,0,99)-2.0
    alto=lambda u,t:130.4+(194.5-.0016*(u*78)**2-130.4)*t;V=[vidro(lambda u,t:(px(alto(u,t),u*(larg(alto(u,t))-7)),alto(u,t),u*(larg(alto(u,t))-7)),np.linspace(-1,1,13),(0,1))];V2=[vidro(lambda u,y:(px(y,84)+8+(-98-px(y,84)-8)*u,y,larg(y)-2.6),(0,.5,1),(129,197))]
    F=[M.faixa(-268,279,(90,96,102)),M.faixa(-268,279,(104.5,107))]
    L=dict(frestas=[M.linha([(-214,128),(-216,100),(-213,84)]),M.linha([(-93,200),(-93,128),(-93,45)],9),M.linha([(-120,45),(-93,45)],9),M.linha([(-80,199),(-80,120),(-80,45),(44,45),(44,120),(44,199),(-80,199)],12)],
      frisos=[M.linha([(44,121),(270,121)],20),M.linha([(-118,38),(112,38)],24)],faixas=F,vidros=V,vidrosl=V2)
    grava('van',b,d,4200,pasta+'/van.json',extra=L,meio=True,ao=.2)
if __name__=='__main__':
    for f in (sedan,furgao):
        if len(sys.argv)<3 or sys.argv[2]==f.__name__:f(sys.argv[1])
