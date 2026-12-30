"""synthesized instruments, all pitched ones with period 64 samples (500 Hz at pitch $1000)"""
import numpy as np,brr
rng=np.random.default_rng(7); T=2*np.pi
def norm(x,p=26000): x=x-0; return x/abs(x).max()*p
def cyc(h,n=64,cyc=1): t=np.arange(n)/n*cyc; return sum(a*np.sin(T*k*t+ph) for k,a,ph in h)
def pluck():            # guzheng: Karplus-Strong, bright, plucked near the bridge
    N=64; b=rng.uniform(-1,1,N); b=np.sign(b)*abs(b)**.6; b=b-np.roll(b,9); o=[]; b=b-b.mean()
    for c in range(30): o.append(b.copy()); b=.5*(b+np.roll(b,1))*.35+b*.65
    x=np.concatenate(o); L=len(x); x*=np.exp(-np.arange(L)/2600); return enc(x,L-64)
def enc(x,lp=None,p=26000):
    if lp is None: return brr.encode(norm(x,p)),None
    x=norm(x,p); b=brr.encode(x,lp); return b,lp//16*9
def flute():            # dizi: strong 1,2,3 with buzzing reed membrane, breath attack
    N=64*2; one=cyc([(2,1,0),(4,.62,.3),(6,.34,1.1),(8,.2,2),(10,.17,.5),(12,.12,1.7),(14,.08,.2)],N,1); at=np.tile(one,6)*np.linspace(.1,1,N*6)**.7; ns=np.convolve(rng.normal(size=N*6),[.25,.5,.25],'same')*np.linspace(1,0,N*6)*.45; return enc(np.concatenate([at+ns,one]),N*6)
def strings():          # erhu/strings: 16 cycles, two detuned layers (15/16/17 cycles in the loop)
    N=1024; t=np.arange(N)/N; x=0
    for c,g in((16,1),(15,.35),(17,.35)):
        for k in range(1,14):
            f=c*k; x=x+g*np.sin(T*f*t+k*k*.7+c)/k**.9*(1.7 if 3<=k<=5 else 1)
    return enc(x,0)
def choir():
    N=1024; t=np.arange(N)/N; x=0
    for c,g in((16,1),(15,.6),(17,.6)):
        for k in range(1,9): x=x+g*np.sin(T*c*k*t+k*1.3+c*.9)*[1,.8,.55,.2,.1,.13,.1,.05][k-1]
    return enc(x,0)
def bass(): N=64; one=cyc([(1,1,0),(2,.6,.4),(3,.35,1),(4,.2,.2),(5,.1,2)],N); return enc(np.concatenate([one*1.0+cyc([(7,.3,0),(9,.2,1)],N)*g for g in(1,.7,.5,.3,.2,.1)]+[one]),64*6)
def taiko():            # played at about 8 kHz (pitch ~$0400)
    r=8000; t=np.arange(int(.42*r))/r; f=62+75*np.exp(-t*26); x=np.sin(T*np.cumsum(f)/r)*np.exp(-t*8); x+=.55*rng.normal(size=len(t))*np.exp(-t*85)+.25*np.sin(T*185*t)*np.exp(-t*22); return enc(np.tanh(x*1.6)*np.minimum(1,(t[-1]-t)*40))
def gong():             # loop of inharmonic partials with integer cycles
    N=2048; t=np.arange(N)/N; x=sum(a*np.sin(T*k*t+k) for k,a in((23,1),(31,.8),(47,.7),(59,.55),(74,.5),(97,.45),(121,.35),(163,.3),(211,.22),(277,.16),(331,.12),(419,.1))); hit=rng.normal(size=N)*np.exp(-np.arange(N)/420)*1.4; return enc(np.concatenate([x*np.linspace(.75,1,N)+hit,x]),N)
def block(): r=16000; t=np.arange(int(.07*r))/r; return enc((np.sin(T*1150*t)+.5*np.sin(T*2370*t))*np.exp(-t*70)+.3*rng.normal(size=len(t))*np.exp(-t*300))
def crash():            # noise loop for cymbals, whooshes, wind
    N=1024; X=np.fft.rfft(rng.normal(size=N)); X*=np.linspace(.15,1,len(X)); return enc(np.fft.irfft(X,N),0)
def all(): return dict(pluck=pluck(),flute=flute(),strings=strings(),choir=choir(),bass=bass(),taiko=taiko(),gong=gong(),block=block(),noise=crash())
if __name__=='__main__':
    s=all(); print({k:len(v[0]) for k,v in s.items()},sum(len(v[0]) for v in s.values()))
