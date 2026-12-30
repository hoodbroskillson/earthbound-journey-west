import numpy as np
def encode(x,loop=None):
    """x: int16-like array, multiple of 16. loop: sample index (multiple of 16) or None. First and loop blocks use filter 0"""
    x=np.asarray(x,float); x=np.concatenate([x,np.zeros(-len(x)%16)]); n=len(x)//16; o=bytearray(); p1=p2=0
    F,R=np.meshgrid(np.arange(4),np.arange(0,13),indexing='ij'); F=F.ravel(); R=R.ravel()
    for b in range(n):
        A=np.full(len(F),int(p1)); B=np.full(len(F),int(p2)); err=np.zeros(len(F)); N=np.zeros((len(F),16),int)
        if b==0 or (loop is not None and b==loop//16): err[F>0]=1e30
        for i in range(16):
            q=B>>1; pr=np.where(F==0,0,np.where(F==1,(A>>1)+((-A)>>5),np.where(F==2,A-q+(q>>4)+((A*-3)>>6),A-q+((A*-13)>>7)+((q*3)>>4)))); t=x[b*16+i]
            nb=np.clip(np.round((t/2-pr)*2/(1<<R)),-8,7).astype(int); s=((nb<<R)>>1)+pr; s=np.clip(s,-32768,32767); s=((s*2+32768)&65535)-32768; err+=(s-t)**2; N[:,i]=nb; B=A; A=s
        k=int(np.argmin(err)); p1,p2=int(A[k]),int(B[k]); e=b==n-1; o.append(R[k]<<4|F[k]<<2|(2 if e and loop is not None else 0)|(1 if e else 0)); 
        for i in range(0,16,2): o.append((N[k,i]&15)<<4|(N[k,i+1]&15))
    return bytes(o)
def decode(d):
    p1=p2=0; o=[]
    for b in range(0,len(d),9):
        h=d[b]; r=h>>4; f=h>>2&3
        for i in range(16):
            v=d[b+1+i//2]; v=v>>4 if i%2==0 else v&15; v-=16*(v>7); s=(v<<r)>>1; q=p2>>1
            s+=[0,(p1>>1)+((-p1)>>5),p1-q+(q>>4)+((p1*-3)>>6),p1-q+((p1*-13)>>7)+((q*3)>>4)][f]; s=max(-32768,min(32767,s)); s=((s*2+32768)&65535)-32768; p2=p1; p1=s; o.append(s)
    return np.array(o)
