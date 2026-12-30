"""Context coder for palette pictures. Encoder + reference decoder; the SNES decoder follows the same steps.
range 16 bit kept in 8000-FFFF, probability byte p (chance of 0, 1..255); split = (range>>8)*p."""
import numpy as np
class Enc:
    def __init__(s): s.lo=0; s.r=0xFFFF; s.bits=[]; s.pend=0; s.n=0
    def bit(s,P,i,b):
        p=P[i]; sp=(s.r>>8)*p; s.n+=1
        if b: s.lo+=sp; s.r-=sp; P[i]=p-(p>>4) if p>15 else max(1,p-1) if p>1 else 1
        else: s.r=sp; P[i]=min(255,p+((256-p)>>4)) if 256-p>15 else min(255,p+1)
        while s.r<0x8000: s.r<<=1; s.out(s.lo>>15); s.lo=(s.lo&0x7FFF)<<1
    def out(s,b):                      # b may be 0,1,2(carry)
        if b>=2:
            j=len(s.bits)-1
            while s.bits[j]: s.bits[j]=0; j-=1
            s.bits[j]=1; b-=2
        s.bits.append(b)
    def done(s):
        for _ in range(17): s.out(s.lo>>15); s.lo=(s.lo&0x7FFF)<<1
        b=s.bits; b+= [0]*(-len(b)%8); return bytes(int(''.join(map(str,b[i:i+8])),2) for i in range(0,len(b),8))
class Dec:
    def __init__(s,z): s.z=z; s.i=2; s.code=z[0]<<8|z[1]; s.r=0xFFFF; s.b=0; s.k=0
    def bit(s,P,i):
        p=P[i]; sp=(s.r>>8)*p
        if s.code<sp: s.r=sp; b=0; P[i]=min(255,p+((256-p)>>4)) if 256-p>15 else min(255,p+1)
        else: s.code-=sp; s.r-=sp; b=1; P[i]=p-(p>>4) if p>15 else max(1,p-1) if p>1 else 1
        while s.r<0x8000:
            if s.k==0: s.b=s.z[s.i] if s.i<len(s.z) else 0; s.i+=1; s.k=8
            s.k-=1; s.r<<=1; s.code=s.code<<1|(s.b>>s.k&1)
        return b
def walk(h,w,get,code):
    """shared model. code(ctxindex,bit or None)"""
    im=np.zeros((h+1,w+3),int); G=[0]*(w//8); walk.skip=0
    for y in range(h):
        x=-1
        while x<w-1:
            x+=1
            if x&7==0:
                W=int(im[y+1,x+1])
                if G[x>>3]==W:
                    b=None if get is None else int(any(get(y,x+i)!=W for i in range(8)))
                    if code(2048+W*17,b)==0: im[y+1,x+2:x+10]=W; x+=7; walk.skip+=8; continue
            W,N,NW,NE,WW=im[y+1,x+1],im[y,x+2],im[y,x+1],im[y,x+3-(x==w-1)],im[y+1,x]; v=get(y,x) if get else None
            W,N,NW,NE,WW=map(int,(W,N,NW,NE,WW))
            c=W<<7|N<<3|(NW==W)<<2|(NE==N)<<1|(WW==W)
            if code(c,None if v is None else int(v!=W))==0: r=W
            else:
                r=None
                if N!=W and code(2048+(N<<4|W)+256*(NE==N),None if v is None else int(v!=N))==0: r=N
                if r is None:
                    if NE!=N and NE!=W and code(2560+(NE<<4|N),None if v is None else int(v!=NE))==0: r=NE
                    if r is None:
                        n=1
                        for b in(3,2,1,0): n=n<<1|code(2816+(W<<4|n),None if v is None else v>>b&1)
                        r=n&15
            im[y+1,x+2]=r
            if x&7==7: q=im[y+1,x-5:x+3]; G[x>>3]=int(r) if (q==r).all() else 255
    return im[1:,2:2+w]
NCTX=2816+256
def enc(ix):
    P=[128]*NCTX; e=Enc(); 
    def code(c,b): e.bit(P,c,b); return b
    walk(*ix.shape,lambda y,x:int(ix[y,x]),code); return e.done(),e.n
def dec(z,h,w):
    P=[128]*NCTX; d=Dec(z); return walk(h,w,None,lambda c,b:d.bit(P,c))
if __name__=='__main__':
    import gfx
    T=0
    for n in ['egg','sea','death','heaven','pillars','buddha','mountain']:
        ix,C=gfx.scene(n); z,k=enc(ix); T+=len(z); print(n,len(z),'skipped',round(walk.skip/ix.size,2),'decisions',k, 'ok' if n!='pillars' else (dec(z,*ix.shape)==ix).all(),flush=True)
    print('total',T)
