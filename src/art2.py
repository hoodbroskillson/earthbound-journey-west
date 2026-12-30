"""sprites, effects, font, mode 7 pictures, egg patch"""
import numpy as np,gfx
from PIL import Image,ImageDraw,ImageFont,ImageFilter
A=gfx.A
def cutout(im):
    a=np.asarray(im.convert('RGB')).astype(int); return (a[...,0]>150)&(a[...,2]>150)&(a[...,1]<120)&(abs(a[...,0]-a[...,2])<90)
def shrink(im,w,h):
    """box shrink that ignores the magenta; returns rgb and coverage"""
    a=np.asarray(im.convert('RGB')).astype(float); m=(~cutout(im)).astype(float); S=lambda z:np.asarray(Image.fromarray(z.astype('f4')).resize((w,h),Image.BOX)); c=S(m); rgb=np.stack([S(a[...,k]*m) for k in range(3)],2)/np.maximum(c,1e-3)[...,None]; return rgb.clip(0,255),c
def poses():
    im=Image.open(A+'sheet.png').convert('RGB'); cells=[]
    for r in range(2):
        for c in range(3):
            q=im.crop((c*512,r*512,c*512+512,r*512+512)); m=~cutout(q); ys=np.where(m.sum(1)>3)[0]; xs=np.where(m.sum(0)>3)[0]; q=q.crop((xs[0],ys[0],xs[-1]+1,ys[-1]+1)); cells.append(q)
    out=[]
    for i,q in enumerate(cells):
        s=min(62/q.width,62/q.height,1/6.9) if i else 38/q.height; w,h=max(1,round(q.width*s)),max(1,round(q.height*s)); q2=q.filter(ImageFilter.UnsharpMask(3,90,2)); rgb,c=shrink(q2,w,h); a=np.zeros((64,64,3)); k=np.zeros((64,64)); x=(64-w)//2; y=63-h; a[y:y+h,x:x+w]=rgb; k[y:y+h,x:x+w]=c; out.append((a,k>.5))
    allp=np.concatenate([a[k] for a,k in out]); ix,C=gfx.quant(allp[None].astype('u1'),15,seed=3); ix=ix[0]; o=[]; p=0
    for a,k in out:
        z=np.zeros((64,64),int); n=k.sum(); z[k]=ix[p:p+n]+1; p+=n
        if len(o)==0: z[56:,:18]=0; k=z>0
        # dark outline so he reads on every background
        d=np.pad(z>0,1); e=(d[:-2,1:-1]|d[2:,1:-1]|d[1:-1,:-2]|d[1:-1,2:])&(z==0); dark=int(C.astype(int).sum(1).argmin())+1; z[e]=dark; o.append(z)
    return o,C
FXP=[(8,6,16),(96,8,24),(200,24,32),(248,88,56),(120,64,16),(208,144,24),(248,208,64),(255,240,168),(255,255,255),(120,96,184),(176,216,248),(64,32,16),(248,160,184),(96,216,160),(56,48,96)]
def fx():
    f=np.zeros((64,128),int)               # two 64x64 cells next to each other
    def cyl(x0,y0,w,h,cap=0):
        for x in range(w):
            t=x/(w-1); v=[12,5,6,7,8,7,6,6,5,12][min(9,int(t*10))] if 0<x<w-1 else 1; f[y0:y0+h,x0+x]=v
        if cap:
            for x in range(w):
                t=x/(w-1); f[y0:y0+h,x0+x]=1 if x in(0,w-1) else [2,3,3,4,4,3,3,2][min(7,int(t*8))]
            f[y0,x0:x0+w]=1; f[y0+h-1,x0:x0+w]=1; f[y0+2,x0+1:x0+w-1]=7; f[y0+h-3,x0+1:x0+w-1]=7
    cyl(0,0,48,16); cyl(0,16,48,16,1); cyl(52,0,8,16); cyl(52,16,8,16,1); cyl(4,32,24,16); cyl(36,32,24,16,1)
    def star(cx,cy,r,c=(9,8,7)):
        for y in range(-r,r+1):
            for x in range(-r,r+1):
                d=(abs(x)**.55+abs(y)**.55)/(r**.55)
                if d<=1: f[cy+y,cx+x]=c[0] if d<.62 else c[1] if d<.84 else c[2]
    star(7,55,7); star(23,55,4); f[54:57,38:41]=9; f[53,39]=f[57,39]=f[55,37]=f[55,41]=11     # snow at block 14
    for y in range(16):
        for x in range(16):
            if (x-7.5)**2/60+(y-9)**2/30<1: f[48+y,48+x]=9 if (x-7)**2/40+(y-7.5)**2/16<1 else 11
    F=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',16)
    for i,c in enumerate('孫悟空'):
        im=Image.new('1',(20,20)); d=ImageDraw.Draw(im); d.fontmode='1'; d.text((2,2),c,font=ImageFont.truetype('C:/Windows/Fonts/simsun.ttc',16),fill=1); a=np.asarray(im); ys=np.where(a.any(1))[0]; xs=np.where(a.any(0))[0]; a=a[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]; h,w=a.shape; oy,ox=(16-h)//2,(16-w)//2; f[oy:oy+h,64+i*16+ox:64+i*16+ox+w][a]=1
    # tiny signature for the finger
    s=["#.#.###","###.#.#",".#..###",".......","###.#..","#.#.###","###..#."]
    for y,l in enumerate(s):
        for x,c in enumerate(l):
            if c=='#': f[4+y,112+4+x]=1
    rng=np.random.default_rng(4)            # brush stroke 16 wide, 4 segments (top, mid, mid, tail)
    for y in range(64):
        w=7*min(1,(y+2)/7)*(1 if y<40 else max(.12,1-(y-40)/26)); c=7.5+np.sin(y/11)*1.2
        for x in range(16):
            d=abs(x-c)/max(w,.1)
            if d<1 and not(y>30 and rng.random()<(y-30)/60 and int(x*1.7)%3==0): 
                sx=64+16*(y//16)+x; f[16+y%16,sx]=4 if d<.35 else 3 if d<.8 else 2
    for y in range(32):                      # burst 32x32 and smoke 32x32
        for x in range(32):
            dx,dy=x-15.5,y-15.5; r=np.hypot(dx,dy); a=np.arctan2(dy,dx); R=15.5*(.55+.45*abs(np.cos(a*4))**3)
            if r<R: f[32+y,64+x]=9 if r<R*.45 else 8 if r<R*.65 else 7 if r<R*.82 else 3
            b=min(np.hypot(x-10,y-19)/9,np.hypot(x-21,y-18)/10,np.hypot(x-15,y-10)/9)
            if b<1: f[32+y,96+x]=9 if b<.55 else 11 if b<.85 else 10
    return f,np.array(FXP,'u1')
def obj():
    P,C=poses(); f,C2=fx(); s=np.zeros((256,128),int)
    for i,z in enumerate(P): s[i//2*64:i//2*64+64,i%2*64:i%2*64+64]=z
    s[192:256]=f; return s,C,C2
def hand():
    im=Image.open(A+'hand.png'); rgb,c=shrink(im.filter(ImageFilter.UnsharpMask(3,60,2)),124,124); ix,C=gfx.quant(rgb.astype('u1')[c>.5][None],13); z=np.zeros((128,128),int); q=np.zeros((124,124),int); q[c>.5]=ix[0]+1; z[2:126,2:126]=q; z[:8,:8]=0; return z,C
def splash():
    """shouting close-up over turning rays, 128x128"""
    n=128; y,x=np.mgrid[0:n*4,0:n*4]/4.; a=np.arctan2(y-62,x-64); k=(np.floor(a/(2*np.pi)*28)%2).astype(int); r=np.hypot(x-64,y-62); bg=np.where(k[...,None]==0,np.array([200,24,32]),np.array([248,136,40])).astype('u1'); bg[r<34]=(255,216,88)
    im=Image.open(A+'sheet.png').convert('RGB').crop((1024,512,1536,1024)); q=im.crop((20,20,492,360)); rgb,c=shrink(q.filter(ImageFilter.UnsharpMask(3,90,2)),126,round(126*340/472)); B=np.asarray(Image.fromarray(bg).resize((n,n),Image.NEAREST)).copy(); h,w=c.shape; Y=24; m=c>.5; e=np.pad(m,2); e=(e[:-4,2:-2]|e[4:,2:-2]|e[2:-2,:-4]|e[2:-2,4:])&~m; B[Y:Y+h,1:1+w][e]=(24,8,16); B[Y:Y+h,1:1+w][m]=rgb[m].astype('u1'); ix,C=gfx.quant(B,15); return ix+1,C
def eggpatch(ix):
    """hatched egg: tile region 64x48 at (96,24): sun behind, jagged shell bottom stays"""
    X,Y=96,24; z=ix.copy(); sun=ix[40,108]
    for y in range(Y,Y+48):
        for x in range(X,X+64):
            if ((x-127.5)/14.5)**2+((y-50)/18.5)**2<1 and y<58+[0,2,4,2][x//2%4]: z[y,x]=sun
    return z[Y:Y+48,X:X+64],X,Y
def font():
    F=ImageFont.truetype('C:/Windows/Fonts/consolab.ttf',15); g=np.zeros((96,16,8),int)
    for i in range(1,96):
        im=Image.new('L',(8,16)); d=ImageDraw.Draw(im); d.fontmode='1'; d.text((0,0),chr(32+i),font=F,fill=255); a=np.asarray(im)>0; z=np.where(a,1,0); sh=np.zeros_like(a); sh[1:,1:]=a[:-1,:-1]; z[sh&~a]=2; g[i]=z
    return g
if __name__=='__main__':
    import cm
    s,C,C2=obj(); print('obj',len(cm.enc(s)[0])); h,Ch=hand(); print('hand',len(cm.enc(h)[0])); p,Cp=splash(); print('splash',len(cm.enc(p)[0]))
    def pic(z,C,bg=(70,110,120)): return np.concatenate([[bg],C]).astype('u1')[z]
    a=pic(s,C); a[192:]=pic(s[192:],C2); o=Image.new('RGB',(128*3+20+0,400),(30,30,30)); o.paste(Image.fromarray(a),(0,0)); o.paste(Image.fromarray(pic(h,Ch)),(134,0)); o.paste(Image.fromarray(pic(p,Cp)),(268,0))
    g=font(); t="JOURNEY TO THE WEST"; t2="FROM A STONE, A MONKEY WAS BORN."
    for k,l in enumerate((t,t2)):
        for i,c in enumerate(l): o.paste(Image.fromarray(np.array([[0,0,0],[255,240,200],[120,60,40]],'u1')[g[ord(c)-32]]),(134+i*8,140+k*18))
    ix,C=gfx.scene('egg'); o.paste(Image.fromarray(C[ix]),(134,200)); o.resize((404*3,1200),0).save('out/art2.png')
