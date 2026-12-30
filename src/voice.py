"""voices -> BRR at low rates. Splits at the pauses, trims, evens loudness, brightens to undo the chip's soft interpolation"""
import os,wave,numpy as np,brr
D=os.path.dirname(os.path.abspath(__file__))+'/'
def load(i):
    w=wave.open(D+f'voice/v_{i}.wav'); return np.frombuffer(w.readframes(1<<30),'i2').astype(float)
def fres(x,r0,r1,bright=0.0,hp=110):
    n=int(len(x)*r1/r0)//16*16; X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/r0); X*=1/(1+(hp/np.maximum(f,1))**6); X*=1+bright*np.clip((f-1200)/(r1/2-1200),0,1); Y=np.zeros(n//2+1,complex); k=min(len(X),len(Y)); Y[:k]=X[:k]; e=f[:k]; Y[:k]*=np.clip((r1/2-e)/(r1/2*.06),0,1); return np.fft.irfft(Y,n)*n/len(x)
def comp(x,r,amt=.45):
    n=int(r*.02); e=np.sqrt(np.convolve(x**2,np.ones(n)/n,'same'))+60; g=(e/e.max())**(-amt); g=np.minimum(g,4); y=x*g; return y/abs(y).max()*30000
def cut(x,a,b,r=32000):
    y=x[int(a*r):int(b*r)].copy(); k=int(.006*r); y[:k]*=np.linspace(0,1,k); k=int(.03*r); y[-k:]*=np.linspace(1,0,k); return y
def make(x,rate,bright=1.0):
    y=comp(fres(x,32000,rate,bright),rate); y=np.concatenate([np.zeros(16),y]); return brr.encode(y)
def gauss_play(b,rate):          # about what the chip outputs: decode then smooth like the 4-point gaussian at 32 kHz
    y=brr.decode(b).astype(float); n=int(len(y)*32000/rate); p=np.arange(n)*rate/32000; i=p.astype(int); f=p-i; y=np.concatenate([y,np.zeros(4)]); o=0
    w=[np.exp(-((f+1-k)**2)/(2*.52**2)) for k in range(4)]; s=sum(w)
    for k in range(4): o=o+y[np.minimum(i+k,len(y)-1)]*w[k]/s
    return o
def save(p,x,r=32000):
    w=wave.open(p,'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(r); w.writeframes(np.clip(x,-32768,32767).astype('i2').tobytes()); w.close()
if __name__=='__main__':
    for r in(7000,8000,9000,10000):
        for i in range(12):
            b=make(load(i),r); save(D+f'cap/t{r}_{i}.wav',gauss_play(b,r)*.9)
