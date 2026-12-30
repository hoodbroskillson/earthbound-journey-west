"""paintings -> SNES 4bpp tiles, and the LZ packer"""
import os,numpy as np,functools
from PIL import Image,ImageFilter
A=os.path.dirname(os.path.abspath(__file__))+'/art/'
def quant(a,k=15,fixed=(),it=25,seed=1):
    """k-means in a rough perceptual space, frequent colours merged"""
    p=a.reshape(-1,3).astype('f4'); w=np.array([.55,.8,.45],'f4'); q=(p//8*8+4); u,inv,c=np.unique(q,axis=0,return_inverse=True,return_counts=True); inv=inv.ravel()
    rng=np.random.default_rng(seed); wt=c.astype('f4')**.6; C=[u[np.argmax(wt)]]
    for _ in range(k-1): d=np.min([(((u-x)*w)**2).sum(1) for x in C],0); C.append(u[np.argmax(d*wt)])
    C=np.array(C)
    for _ in range(it):
        l=np.argmin((((u[:,None]-C[None])*w)**2).sum(2),1)
        for j in range(k):
            m=l==j
            if m.any(): C[j]=np.average(u[m],0,weights=wt[m])
    C=np.round(C/8.2258).clip(0,31)*8.2258; l=np.argmin((((u[:,None]-C[None])*w)**2).sum(2),1); return l[inv].reshape(a.shape[:2]),C.clip(0,255).astype('u1')
def clean(ix,C,n=2):
    """drop single stray pixels: a pixel whose colour no 4-neighbour shares becomes its most common neighbour, unless it is high contrast (stars, eyes)"""
    for _ in range(n):
        p=np.pad(ix,1,mode='edge'); N=np.stack([p[:-2,1:-1],p[2:,1:-1],p[1:-1,:-2],p[1:-1,2:]]); lone=(N!=ix).all(0)
        best=N[0].copy(); bc=(N==N[0]).sum(0)
        for k in range(1,4): c=(N==N[k]).sum(0); m=c>bc; best[m]=N[k][m]; bc[m]=c[m]
        d=np.abs(C[ix].astype(int)-C[best]).sum(2); m=lone&(d<150); ix=np.where(m,best,ix)
    return ix
def scene(n,w=256,h=176,k=15,yoff=.5):
    im=Image.open(A+n+'.png').convert('RGB'); W,H=im.size; cw=min(W,H*w/h); ch=cw*h/w; x=(W-cw)/2; y=(H-ch)*yoff
    im=im.resize((w,h),Image.BOX,box=(x,y,x+cw,y+ch)).filter(ImageFilter.UnsharpMask(1,60,2)); ix,C=quant(np.asarray(im),k); return clean(ix,C),C
def tiles4(ix):
    """h,w multiple of 8, values 0-15 -> list of 32-byte tiles, row by row"""
    h,w=ix.shape; o=[]
    for y in range(0,h,8):
        for x in range(0,w,8):
            t=ix[y:y+8,x:x+8]; b=bytearray()
            for a,c in((0,1),(2,3)):
                for r in t: b.append(int(''.join(str(int(v)>>a&1) for v in r),2)); b.append(int(''.join(str(int(v)>>c&1) for v in r),2))
            o.append(bytes(b))
    return o
def split(ts):                      # store plane bytes of each tile as 4 runs of 8: packs better
    return b''.join(t[0:16:2]+t[1:16:2]+t[16:32:2]+t[17:32:2] for t in ts)
def pack(d):
    """LZ: control byte, 8 flags (1=literal). match: 2 bytes: offset low, offset high(4)|len-3(4); len 18 -> extra byte adds 0-255. window 4096. Optimal-ish parse"""
    n=len(d); H={}; best=[None]*n
    for i in range(n-2):
        k=d[i:i+3]; L=H.setdefault(k,[]); bl=0;bo=0
        for j in reversed(L[-160:]):
            if i-j>4095: break
            l=3
            while i+l<n and l<273 and d[j+l]==d[i+l]: l+=1
            if l>bl: bl,bo=l,i-j
            if l>=273: break
        if bl: best[i]=(bl,bo)
        L.append(i)
    c=[0]*(n+1); ch=[None]*n
    for i in range(n-1,-1,-1):
        c[i]=c[i+1]+9; ch[i]=1
        if best[i]:
            bl,bo=best[i]
            for l in range(3,bl+1):
                if 18<l<bl and l>40: continue
                x=c[i+l]+17+(8 if l>=18 else 0)
                if x<c[i]: c[i]=x; ch[i]=l
    o=bytearray(); i=0; 
    while i<n:
        p=len(o); o.append(0); f=0
        for b in range(8):
            if i>=n: break
            if ch[i]==1: f|=1<<b; o.append(d[i]); i+=1
            else:
                l,bo=ch[i],best[i][1]; m=min(l,18)-3; o+=bytes([bo&255,bo>>8<<4|m]); 
                if m==15: o.append(l-18)
                i+=l
        o[p]=f
    return bytes(o)
def unpack(z,n):
    o=bytearray(); i=0
    while len(o)<n:
        f=z[i]; i+=1
        for b in range(8):
            if len(o)>=n: break
            if f>>b&1: o.append(z[i]); i+=1
            else:
                bo=z[i]|z[i+1]>>4<<8; l=(z[i+1]&15)+3; i+=2
                if l==18: l+=z[i]; i+=1
                for _ in range(l): o.append(o[-bo])
    return bytes(o)
if __name__=='__main__':
    import lzma,time
    S=['egg','sea','death','heaven','pillars','buddha','mountain']; o=Image.new('RGB',(4*260,2*180)); T=0
    for i,n in enumerate(S):
        ix,C=scene(n); t=tiles4(ix); s=split(t); t0=time.time(); z=pack(s); assert unpack(z,len(s))==s; T+=len(z)
        print(n,'tiles',len(set(t)),'raw',len(s),'lz',len(z),'lzma',len(lzma.compress(s)),round(time.time()-t0,1)); o.paste(Image.fromarray(C[ix]),(i%4*260,i//4*180))
    print('total',T); o.resize((2080,720),0).save('out/scenes.png')
