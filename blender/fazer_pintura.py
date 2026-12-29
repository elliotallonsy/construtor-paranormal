"""Madeira pintada e chapa pintada, montadas com as texturas que o jogo já tem: o veio dos móveis, as pinceladas e gotas da pintura e os riscos do metal.
Uso: python3 fazer_pintura.py PASTA_DO_PROJETO    Grava antigo/madeira-pintada e antigo/chapa-pintada e mostra as médias para a tabela AVG."""
import sys,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
R=sys.argv[1].rstrip('/')+'/';N=1024
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,0,None)**(1/2.4)-.055)
le=lambda f:np.asarray(Image.open(R+f+'.jpg').convert('RGB').resize((N,N)),float)/255
z=lambda a:(a-a.mean())/(a.std()+1e-9);sm=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
def ru(sx,sy,seed):return z(gaussian_filter(np.random.default_rng(seed).normal(size=(N,N)),(sy,sx),mode='wrap')) # sx = comprimento no sentido do veio
def grava(nome,c,h,r,f=1.):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*f;gy=(np.roll(h,1,0)-np.roll(h,-1,0))*f;n=np.stack([-gx,-gy,np.ones_like(h)],2);n/=np.linalg.norm(n,axis=2,keepdims=True)
    c=np.clip(c,0,1);s=lambda a,k,q:Image.fromarray(np.clip(a*255,0,255).astype('uint8')).save(R+nome+'-'+k+'.jpg',quality=q,subsampling=0)
    s(srgb(c),'cor',86);s(n*.5+.5,'normal',86);s(np.repeat(np.clip(r,.04,1)[...,None],3,2),'aspereza',80);print('"%s":%s'%(nome,[round(float(x),5) for x in c.mean((0,1))]))
veio=z(le('antigo/movel-madeira-cor').mean(2));P=le('props/pintura-cor');M=le('props/metal-cor');F=le('props/ferro-cor')
def madeira():
    pin=ru(70,1.1,1)*.6+ru(34,2.4,2)*.4;mancha=z(P[...,2].T);suja=ru(120,60,3)
    # lascas: compridas no sentido do veio, onde a tinta já está cansada
    k=ru(13,3.2,4)*.75+ru(5,1.6,5)*.45+veio*-.32+mancha*.35+suja*.55;lasca=sm(k,2.42,2.54);beira=np.clip(gaussian_filter(lasca,2.2,mode='wrap')*1.9-lasca,0,1)
    fenda=sm(-np.abs(ru(46,1.5,6)+.12*veio),-.030,-.004)*sm(ru(60,18,7),.55,1.25) # trincas finas na tinta
    t=.44*(1+.065*pin-.095*np.clip(-veio,-1,2.6)+.055*mancha+.045*suja);t*=1-.42*fenda;t*=1-.20*beira
    c=np.stack([t*1.012,t,t*.975],2);w=(.090+.020*veio)[...,None]*np.array([1.30,.96,.70]);c=c*(1-lasca[...,None])+np.clip(w,.02,1)*lasca[...,None]
    h=.10*pin+.16*veio-1.15*gaussian_filter(lasca,.8,mode='wrap')-.45*fenda+.10*ru(3,1.2,8);grava('antigo/madeira-pintada',c,h,.52+.05*pin+.30*lasca+.12*fenda+.04*mancha,.55)
def chapa():
    base=z(P[...,0]);risco=sm(z(M[...,0]-gaussian_filter(M[...,0],5,mode='wrap')),1.5,3.2);poro=z(F[...,0]-gaussian_filter(F[...,0],3,mode='wrap'));gota=sm(P[...,1]-gaussian_filter(P[...,1],24,mode='wrap'),.10,.40);mancha=z(P[...,2]);casca=ru(2.6,2.6,11)
    k=ru(5,5,12)*.7+ru(1.8,1.8,13)*.4+mancha*.6+ru(70,70,14)*.5;ferro=sm(k,2.55,2.75);halo=np.clip(gaussian_filter(ferro,5,mode='wrap')*2.2,0,1)*(1-ferro)
    t=.42*(1+.080*base+.060*mancha+.022*poro);t*=1-.16*gota;t+=.10*risco
    c=np.stack([t,t,t],2)*(1-halo[...,None]*np.array([.10,.24,.36]));q=(.085+.022*z(F[...,2]))[...,None]*np.array([1.55,.82,.46]);c=c*(1-ferro[...,None])+np.clip(q,.02,1)*ferro[...,None]
    h=.16*casca+.10*poro-.55*risco-.8*gaussian_filter(ferro,1,mode='wrap')+.10*base;grava('antigo/chapa-pintada',c,h,.40+.05*mancha+.36*ferro+.12*halo+.10*gota-.05*risco,.42)
madeira();chapa()
# folha de metal das portas simples (parte cinza do atlas): recebe a chapa pintada por cima. Rodar uma vez só, sobre o atlas original.
if '--portas' in sys.argv:
    A=np.asarray(Image.open(R+'portas/folhas-cor.jpg').convert('RGB'),float)/255;c=lin(A);q=lin(le('antigo/chapa-pintada-cor'));q=q/q.mean((0,1));h,w=A.shape[:2];q=np.tile(q,(1,3,1))[:h,:w]
    s=A.max(2)-A.min(2);m=gaussian_filter(((s<.10)&(A.mean(2)>.16)).astype(float),1.5);x0=[0,1380];m[:,470:1405]=0;m[:,1590:]=0
    c=c*(1-m[...,None])+c*q**1.25*m[...,None];Image.fromarray((srgb(np.clip(c,0,1))*255).astype('uint8')).save(R+'portas/folhas-cor.jpg',quality=90,subsampling=0)
