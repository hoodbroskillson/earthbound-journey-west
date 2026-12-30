"""Journey to the West for EarthBound: everything that gets typed in. build() -> (first program, second stream)"""
import os,sys; HERE=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,HERE)
import numpy as np,math,pickle,os,hashlib
import gfx,cm,art2,brr,voice,instr,music,driver,engine
D=HERE; FPS=60.0988
def cached(name,fn):
    p=D+f'out/{name}.pkl'
    if os.path.exists(p): return pickle.load(open(p,'rb'))
    os.makedirs(D+'out',exist_ok=True); r=fn(); pickle.dump(r,open(p,'wb')); return r
def pal(C): return b''.join(((int(r)>>3)|(int(g)>>3)<<5|(int(b)>>3)<<10).to_bytes(2,'little') for r,g,b in C)
def pics():
    o={}
    for n in ['title','egg','sea','death','heaven','pillars','buddha','mountain','sunset']:
        ix,C=gfx.scene(n,yoff={'egg':.35,'heaven':.6}.get(n,.5)); o[n]=(cm.enc(ix+1)[0],256,176,C,ix+1)
    z,x,y=art2.eggpatch(o['egg'][4]); o['patch']=(cm.enc(z)[0],64,48,None,z)
    s,C,C2=art2.obj(); o['obj']=(cm.enc(s)[0],128,256,(C,C2),s); h,C=art2.hand(); o['hand']=(cm.enc(h)[0],128,128,C,h); p,C=art2.splash(); o['splash']=(cm.enc(p)[0],128,128,C,p); return o
R=9000
CUTS=dict(L1=(0,0,1.16,R),L2=(0,1.24,2.72,R),S1=(3,0,1.12,R),S2=(3,1.28,2.3,R),S3=(3,2.48,3.22,R),N=(4,0,1.2,R),G1=(6,0,1.62,8800),G2=(6,1.94,2.96,R),B=(9,0,1.5,8000),M1=(10,0,.62,R),M2=(10,.92,1.66,R))
def voices(): return {k:voice.make(voice.cut(voice.load(i),a,b),r) for k,(i,a,b,r) in CUTS.items()}
P=lambda i:(i//2*8)*16+(i%2)*8
F1=lambda b:0x180+(b//4)*32+(b%4)*2
F2=lambda b:F1(b)+8
class Show:
    def __init__(s): s.ev=[]; s.n=0; s.strs=bytearray(); s.busy=[0]*32; s.tabs=bytearray(); s.t0=0; s.fix=[]
    def f(s,t): return s.t0+int(round(t*FPS))
    def add(s,f,*parts):
        """parts: ints (bytes), or ('w',value) or ('S',offset in strings) or ('T',offset in tables) or ('sym',name)"""
        s.ev.append((f,s.n,parts)); s.n+=1
    def poke(s,t,var,v): s.add(s.f(t),3,engine.V[var],v&255)
    def pokw(s,t,var,v): s.add(s.f(t),4,engine.V[var],('w',v))
    def cmd(s,t,i,a=0,b=0): s.add(s.f(t),6,i,a&255,b&255)
    def cmdw(s,t,i,sym): s.add(s.f(t),6,i,('sym',sym))
    def text(s,t,line,txt,col=0):
        assert len(txt)<=31,txt; o=len(s.strs); s.strs+=bytes(ord(c)-32 for c in txt); x=(32-len(txt))//2; s.add(s.f(t),5,line,('w',0x6B00+line*64+x),('w',0x2000|col<<10),('S',o),('w',len(txt)))
    def clr(s,t): s.add(s.f(t),8)
    def cap(s,t,a,b='',ca=0,cb=0,gap=.0):
        s.clr(t); s.text(t+.02,0,a,ca) if a else 0
        if b: s.text(t+.04+(gap or len(a)/60),1,b,cb)
    def spr(s,t,tile,x,y,pal=0,big=0,life=0,vx=0,vy=0,ay=0,flip=0,ghost=0,bob=0,prio=2,slot=None):
        """life in frames (0 = until scene end)"""
        f=s.f(t); end=f+life if life else 1<<30
        if slot is None:
            for i in s.order:
                if s.busy[i]<=f: slot=i; break
            else: raise Exception('no sprite slot')
        s.busy[slot]=end+1; s.add(f,2,slot,('w',life),('w',int(x*16)),('w',int(y*16)),('w',int(vx*16)),('w',int(vy*16)),('w',int(ay*16)),('w',tile&255),('w',tile>>8|pal<<1|prio<<4|(0x40 if flip else 0)),('w',1|(2 if ghost else 0)|(4 if bob else 0)|(0x100 if big else 0))); return slot
    order=list(range(8,32))
    def kill(s,t,slot): f=s.f(t); s.busy[slot]=f+1; s.add(f,13,('w',engine.AO['flg']+slot*2),('w',0))
    def killall(s,t):
        f=s.f(t)
        for i in range(32):
            if s.busy[i]>f: s.kill(t,i)
        s.busy=[0]*32
    def burst(s,t,x,y,tile=8,life=9):
        for i in range(4): s.spr(t,F2(tile+[0,1,4,5][i]),x-16+(i%2)*16,y-16+i//2*16,1,life=life)
    def flash(s,t,r,g,b,dec=2): s.poke(t,'fld',dec); s.poke(t,'flr',r); s.poke(t,'flg',g); s.poke(t,'flb',b)
    def shake(s,t,mask,slow=7): s.poke(t,'shd',slow); s.poke(t,'sha',mask)
    def sfx(s,t,n): s.cmdw(t,5,'sfx_'+n)
    def song(s,t,n): s.cmdw(t,4,'song_'+n)
    def say(s,t,n,dur=None):
        r=CUTS[n][3]; w=round(0x1000*r/32000); s.cmd(t,3,w,w>>8); s.cmd(t,6,62); s.add(s.f(t),6,2,('sym8','v_'+n),127); d=dur or CUTS[n][2]-CUTS[n][1]; s.said=getattr(s,'said',[])+[(n,s.f(t)/FPS)]; return t+d
    def rest(s,t): s.cmd(t,6,s.lev)
    def parts(s,t,on,tile=0,pal=1,dx=0,dy=0): s.poke(t,'pti',tile&255); s.poke(t,'pat',tile>>8|pal<<1|0x20); s.poke(t,'pdx',dx); s.poke(t,'pdy',dy); s.poke(t,'pon',on)
    def begin(s,dur,pic,song=None,wave=(0,0,0,0),glow=(0,0),fadein=1,m7=None,keep=0):
        """new scene at the current time: hard cut under one black frame, then bright again"""
        f=s.t0; s.killall(0); s.poke(0,'pon',0); s.clr(0); s.poke(0,'bon',0); s.poke(0,'cgw',0); s.poke(0,'hdm',0x60 if m7 else 0x68); s.poke(0,'sha',0)
        s.poke(0,'wam',wave[0]); s.pokw(0,'wsp',wave[1]); s.poke(0,'wfr',wave[2]); s.pokw(0,'wst',wave[3]); s.poke(0,'glo',glow[0]); s.poke(0,'glr',glow[1])
        if m7 is None: s.add(f,12 if keep else 1,('sym','pal_'+pic))
        else:
            o=len(s.tabs); s.tabs+=b''.join(int(a).to_bytes(2,'little',signed=True)+int(b).to_bytes(2,'little',signed=True) for a,b in m7); s.add(f,11,('sym','pal_'+pic),('T',o),('w',len(m7)-1)); s.poke(0,'wam',0)
        s.poke(0,'brt',0 if fadein else 15); s.poke(0,'btg',15); s.poke(0,'bsp',fadein-1 if fadein else 0)
        s.lev={'heaven':165,'sunset':165,'splash':200,'title':190}.get(pic,215); s.cmd(0,6,s.lev)
        if song: s.song(0,song)
    def fade(s,t,sp=1): s.poke(t,'btg',0); s.poke(t,'bsp',sp)
    def next(s,dur): s.t0+=int(round(dur*FPS))
def m7(sc,ang): a=math.radians(ang); return sc*256*math.cos(a),sc*256*math.sin(a)
def ease(t): return 1-(1-min(1,max(0,t)))**3
def story():
    s=Show()
    # ---- title
    s.begin(4.8,'title','title',glow=(3,1),fadein=0,keep=1); s.flash(0,31,24,16,1); s.shake(0,3); s.parts(0,1,F1(13),1,1,-3&255)
    s.cap(.35,'JOURNEY TO THE WEST','THE LEGEND OF THE MONKEY KING',1,0,gap=1.2); s.fade(4.5,0); s.next(4.8)
    # ---- 1 the egg
    s.begin(12,'egg','egg',glow=(2,1),fadein=3); s.parts(0,1,F1(14),1,1,0)
    s.cap(.7,'FROM A STONE,'); s.say(.7,'L1'); s.text(1.95,1,'A MONKEY WAS BORN.'); s.rest(s.say(1.95,'L2')+.1)
    s.shake(2.5,1,15); s.sfx(2.75,'crack'); s.shake(3.1,1,15); s.sfx(3.2,'crack')
    s.add(s.f(3.64),14,('w',0x3000+(1+3)*32+12),('w',0x0800+0x2C1),8,6); s.flash(3.64,31,28,16,1); s.shake(3.64,7); m=s.spr(3.64,P(0),96,12,0,1,slot=0)
    for i in range(8): a=i/8*6.283; s.spr(3.66,F1(12 if i%2 else 13),120+10*math.cos(a),44+10*math.sin(a),1,life=26,vx=2.2*math.cos(a),vy=2.2*math.sin(a)-1,ay=.07,prio=3)
    s.clr(4.6); s.poke(4.9,'bex',139); s.poke(4.9,'bey',44); s.poke(4.9,'bw',150); s.poke(4.9,'bk',0); s.poke(4.9,'bdk',28); s.poke(4.9,'cgw',16); s.poke(4.9,'bon',1); s.poke(4.95,'hdm',0x78); s.sfx(4.9,'shine')
    s.cap(5.0,'GOLD LIGHT SHOT FROM HIS EYES','AND SHOOK HEAVEN ITSELF.'); s.sfx(6.4,'shine'); s.poke(7.9,'bdk',0); s.poke(8.4,'hdm',0x68); s.poke(8.45,'bon',0); s.poke(8.45,'cgw',0)
    s.cap(8.7,'HE LEARNED MAGIC.','THEY NAMED HIM SUN WUKONG.',0,1,gap=1.1); s.sfx(9.9,'shine')
    for i in range(7): s.spr(9.9+i*.13,F1(12+i%2),92+(i*37)%68,14+(i*23)%46,1,life=16,prio=3)
    s.fade(11.6,1); s.next(12)
    # ---- 2 the pillar
    s.begin(12,'sea','sea',wave=(5,0x0140,6,0),glow=(3,6),fadein=2); s.parts(0,1,F1(14),1,0,-4&255)
    s.add(s.f(.05),7,('sym24','w_G2B'),('sym','n_G2B'),('sym','a_L1'))
    s.cap(.4,'HE ASKED THE DRAGON KING','FOR A WEAPON.'); rider=s.spr(.1,P(4),20,56,0,1,bob=1,slot=0)
    wide=[]
    for y in range(8): wide+=[s.spr(.1,F1((4 if y in(0,7) else 0)+k),104+16*k,8+16*y,1) for k in range(3)]
    s.cap(2.9,'A PILLAR OF MAGIC IRON.','EIGHT TONS.'); 
    s.cap(4.7,'"SMALLER."',ca=1); s.rest(s.say(4.7,'S1')+.05); t=5.45
    for k in wide: s.kill(t,k)
    mid=[]
    for y in range(6): mid+=[s.spr(t+.02,F1((10 if y in(0,5) else 8)+k),112+16*k,40+16*y,1) for k in range(2)]
    s.sfx(t,'shrink'); s.flash(t,14,12,4,1); s.shake(t,3)
    s.cap(6.5,'"SMALLER!"',ca=1); s.rest(s.say(6.5,'S2')+.05); t=7.2
    for k in mid: s.kill(t,k)
    thin=[s.spr(t+.02,F1(7 if y in(0,3) else 3),120,72+16*y,1) for y in range(4)]
    s.sfx(t,'shrink'); s.flash(t,14,12,4,1); s.shake(t,3)
    t=8.35; s.kill(t,rider)
    for k in thin: s.kill(t,k)
    s.burst(t,52,92,10,14); s.spr(t,P(1),96,72,0,1,slot=0); s.flash(t,24,20,8,1); s.sfx(t,'clang')
    for i in range(8): a=i/8*6.283; s.spr(t+.02,F1(12 if i%2 else 13),120+12*math.cos(a),100+12*math.sin(a),1,life=24,vx=2.4*math.cos(a),vy=2.4*math.sin(a),prio=3)
    s.cap(8.7,'"PERFECT."',ca=1); s.rest(s.say(8.7,'S3')+.05); s.text(9.9,1,'THE STAFF THAT OBEYS HIM.'); s.fade(11.65,1); s.next(12)
    # ---- 3 the book of the dead
    s.begin(9.6,'death','death',glow=(3,5),fadein=2); s.parts(0,1,F1(13),1,0,-3&255); s.add(s.f(.05),7,('sym24','w_M1'),('sym','n_M1'),('sym','a_M1')); s.add(s.f(3.0),7,('sym24','w_M2'),('sym','n_M2'),('sym','a_M2'))
    s.cap(.4,'THEN DEATH CAME FOR HIM.')
    for i in range(3): s.spr(2.0+i*.28,F2(i),84,103+15*i,1); s.sfx(2.0+i*.28,'pop')
    s.cap(2.9,'HE FOUND HIS OWN NAME','IN THE BOOK OF THE DEAD.'); s.burst(3.35,136,120,10,12); s.spr(3.35,P(2),104,90,0,1,flip=1,slot=0); s.sfx(3.35,'whoosh')
    t=5.1; s.clr(t); s.sfx(t,'slash'); s.shake(t,7); s.flash(t,24,0,2,1)
    for i in range(4): s.spr(t+i*.04,F2(4+i),84,98+16*i,1,slot=1+i if i<3 else None,prio=3)
    for i in range(5): s.spr(t+.05,F1(13),88,110+i*9,1,life=20,vx=1.5+i*.4,vy=-1.2+i*.3,ay=.12,prio=3)
    s.cap(5.65,'"NOT TODAY."',ca=1); s.rest(s.say(5.65,'N')+.05); s.text(7.4,1,'DEATH HAD TO LET HIM GO.'); s.fade(9.25,1); s.next(9.6)
    # ---- 4 heaven
    s.begin(9.6,'heaven','heaven',wave=(0,0,0,0),glow=(3,3),fadein=0); s.flash(0,31,26,14,1); s.parts(0,1,F1(13),1,1,-2&255)
    s.cap(.3,'SO HEAVEN SENT ITS ARMY:','100,000 SOLDIERS.')
    for j,(t,d) in enumerate([(1.2,1),(2.15,-1),(3.05,1),(3.9,-1),(4.7,1),(5.45,-1),(6.15,1),(6.8,-1),(7.4,1),(7.95,-1),(8.45,1)]):
        v=5.4+.3*j; x0=-60 if d>0 else 252; n=int(316/v); vy=-(2.6+.16*j); ay=round(-2*vy/n*16)/16 or 1/16; y0=[92,88,96,84,92,86,90,80,94,84,90][j]
        for g in range(3)[::-1]: s.spr(t+g*5/60,P(3),x0,y0,0,1,life=n,vx=v*d,vy=vy,ay=ay,flip=d<0,ghost=g>0,slot=g+4*(j%2))
        s.sfx(t,'whoosh')
        for b in range(3 if j<8 else 2):
            tb=t+.2+b*.17; s.burst(tb,40+(j*67+b*71)%180,128+(b*13+j*7)%30,8); 
            if b==1: s.sfx(tb,'hit')
        s.shake(t+.4,3 if j<5 else 7)
    s.cap(4.6,'NOT ONE OF THEM','COULD STOP HIM.'); s.flash(9.45,31,31,24,0); s.next(9.6)
    # ---- 5 the shout
    M=[]
    for i in range(288):
        t=i/FPS; 
        if t<2.1: M.append(m7(1.0-.5*ease(t/.22)-.012*t,-14*(1-ease(t/.3))+1.2*math.sin(t*2.4)))
        else: u=t-2.1; M.append(m7(.62-.22*ease(u/.16)-.012*u,7*(1-ease(u/.25))-1.5*math.sin(u*2.4)))
    s.begin(4.8,'splash','splash',fadein=0,m7=M); s.flash(0,31,31,24,2); s.shake(0,7); s.sfx(0,'hit'); s.cap(.25,'"I AM THE GREAT SAGE,',ca=1); s.say(.25,'G1')
    s.text(2.1,1,'EQUAL OF HEAVEN!"',1); s.rest(s.say(2.1,'G2')+.1); s.flash(2.1,31,24,10,1); s.shake(2.1,7); s.sfx(2.1,'boom'); s.fade(4.5,0); s.next(4.8)
    # ---- 6 the bet
    s.begin(12,'pillars','pillars',wave=(6,0x00C0,3,52),glow=(2,5),fadein=2); s.parts(0,1,F1(13),1,-5&255,0)
    s.cap(.3,'BUDDHA MADE HIM A BET:','LEAVE MY PALM, AND YOU WIN.'); rd=s.spr(.3,P(4),-60,48,0,1,vx=1.0,bob=1,life=150,slot=0); s.sfx(.3,'whoosh')
    for i in range(14): s.spr(.6+i*.17,F1(15),-60+(.3+i*.17)*60-6,94+(i%3)*4,1,life=22,vx=-.5)
    s.spr(.3+151/FPS,P(4),90,48,0,1,bob=1,slot=0); s.parts(2.9,1,F1(13),1,-1&255,0)
    s.cap(4.3,'HE FLEW TO THE END OF THE WORLD.' if 0 else 'HE FLEW TO THE WORLD\'S END,','WHERE FIVE PILLARS STOOD.')
    s.spr(6.6,P(4),90,48,0,1,vx=1.0,bob=1,life=72,slot=0); s.spr(6.6+73/FPS,P(4),162,48,0,1,flip=1,bob=1,slot=0)
    s.cap(8.0,'HE SIGNED ONE, TO PROVE IT.')
    for i in range(3): s.spr(8.5+i*.3,F2(i),130,52+15*i,1,slot=1+i); s.sfx(8.5+i*.3,'pop')
    s.sfx(9.6,'shine'); s.spr(9.6,F1(12),140,50,1,life=20,prio=3); s.text(10.0,1,'"SUN WUKONG WAS HERE."',1); s.fade(11.6,1); s.next(12)
    # ---- 7 Buddha
    s.begin(7.2,'buddha','buddha',glow=(5,3),fadein=4); [s.spr(0,F2(i),110,91+14*i,1) for i in range(3)]; s.parts(0,1,F1(13),1,0,-1&255)
    s.cap(2.0,'"YOU NEVER LEFT MY HAND."',ca=1); s.cmd(2.0,7,0x4D,0xBF); s.rest(s.say(2.0,'B')+.4)
    for i in range(5): s.spr(4.0+i*.32,F1(12+i%2),108+(i%3)*6,98+(i%2)*10,1,life=18,prio=3)
    s.sfx(4.0,'shine'); s.text(4.4,1,'THE PILLARS WERE HIS FINGERS.'); s.fade(6.9,0); s.next(7.2)
    # ---- 8 the hand
    M=[]
    for i in range(216):
        t=i/FPS
        if t<2.12: k=t/2.12; M.append(m7(1/(.10+1.75*k**3.2),-22*(1-k)**1.3+2*math.sin(t*3)))
        else: u=t-2.12; M.append(m7(.54+.05*math.exp(-u*9)*math.cos(u*40),0))
    s.begin(3.6,'hand','hand',fadein=0,m7=M); s.parts(0,1,F1(13),1,0,-6&255); s.cap(.1,'THEN HE TURNED HIS PALM OVER.'); s.spr(0,P(4),96,120,0,1,bob=1,life=126,slot=0); s.shake(1.2,1,63); s.sfx(.2,'whoosh')
    s.flash(2.12,31,31,31,1); s.shake(2.12,15,15); s.sfx(2.12,'boom'); s.poke(2.12,'pon',0); s.clr(2.12); s.fade(3.1,1); s.next(3.6)
    # ---- 9 the mountain
    s.begin(9.6,'mountain','mountain',glow=(2,4),fadein=5); s.parts(0,1,F1(14),1,255,1); s.cmd(0,7,0x4D,0x3F)
    s.cap(1.0,'AND THERE,'); s.say(1.0,'M1'); s.text(2.0,1,'HE WAITED.'); s.rest(s.say(2.0,'M2')+.2)
    s.cap(4.6,'FIVE HUNDRED YEARS.',ca=1); s.fade(9.2,1); s.next(9.6)
    # ---- 10 the road west
    s.begin(17,'sunset','sunset',glow=(3,1),fadein=3); s.parts(0,1,F1(13),1,-2&255,-3&255)
    s.cap(.5,'UNTIL A MONK CAME RIDING BY,','ON HIS WAY TO THE WEST.'); s.cap(5.0,'AND THE JOURNEY BEGAN.',ca=1)
    s.cap(9.6,'EVERY PICTURE, NOTE AND VOICE','WAS TYPED IN BY CONTROLLER.',1,1); s.flash(9.6,12,8,2,1); s.fade(16.0,6); s.poke(17.2,'pon',0); s.add(s.f(17.5),15); s.end=s.f(17.5); return s
def compile_(ev,sym,so,to):
    o=bytearray(); cur=None
    for f,_,ps in sorted(ev,key=lambda e:(e[0],e[1])):
        if cur is not None and f>cur: o+=bytes([0])+(f-cur).to_bytes(2,'little')
        cur=f
        for p in ps:
            if isinstance(p,(int,np.integer)): o.append(p)
            elif p[0]=='w': o+=(p[1]&65535).to_bytes(2,'little')
            elif p[0]=='S': o+=(so+p[1]).to_bytes(2,'little')
            elif p[0]=='T': o+=(to+p[1]).to_bytes(2,'little')
            elif p[0]=='sym': o+=sym[p[1]].to_bytes(2,'little')
            elif p[0]=='sym8': o.append(sym[p[1]])
            elif p[0]=='sym24': o+=sym[p[1]].to_bytes(3,'little')
    return bytes(o)
def pad3(b): return b+bytes(-len(b)%3)
def build(verbose=0):
    Q=cached('pics',pics); V=cached('voices',voices); S=cached('instr',instr.all); songs=music.songs(); sf=music.sfx(); sym={}
    # ---- sound chip memory
    order=['L1','L2','S1','S2','S3','N','G1']; late=[('G2B',['G2','B']),('M1',['M1']),('M2',['M2'])]
    smp=dict(S); code,ptab,dr,body,L,a=driver.build(smp,inst=music.INST,esa=0xE7,edl=3,efb=52,mvol=118)
    p=a+len(body); seq=bytearray()
    for n,trs in songs.items():
        hd=b''; bd=b''; base=p+len(seq); q=base+12
        for i in range(6):
            tr=trs[i] if i<len(trs) else None
            if tr: hd+=(q+len(bd)).to_bytes(2,'little'); bd+=tr
            else: hd+=bytes(2)
        sym['song_'+n]=base; seq+=hd+bd
    for n,b in sf.items(): sym['sfx_'+n]=p+len(seq); seq+=b
    va=p+len(seq); vs=bytearray(); d=bytearray(dr); k=len(dr)//4; at={}
    for n in order: at[n]=va+len(vs); vs+=V[n]
    assert va+len(vs)<=0xE700,(hex(va+len(vs)),'voice area full by',va+len(vs)-0xE700)
    lt={}
    for g,ns in late:
        x=at['L1'] if g=='G2B' else at['S1'] if g=='M1' else (at['M1']+len(lt['M1'])); b=b''
        for n in ns: at[n]=x+len(b); b+=V[n]
        lim=at['S1'] if g=='G2B' else at['N']; assert x+len(b)+2<=lim,(g,len(b),lim-x); lt[g]=pad3(b); sym['n_'+g]=len(lt[g])//3
    for i,n in enumerate(order+[n for _,ns in late for n in ns]): sym['v_'+n]=k+i; d+=at[n].to_bytes(2,'little')*2; sym['a_'+n]=at[n]
    # ---- 65816 side
    st=story(); g=art2.font(); ft=bytearray()
    for half in(0,8):
        for z in g:
            for r in z[half:half+8]: ft+=bytes([int(''.join(str(int(v)&1) for v in r),2),int(''.join(str(int(v)>>1&1) for v in r),2)])
    sine=bytes(int(round(127.5+127.5*math.sin(i/256*2*math.pi))) for i in range(256))
    bp=bytearray(512)
    for i,cs in {0:[(255,240,208),(96,56,48)],1:[(255,208,72),(136,40,24)]}.items(): bp[i*8+2:i*8+6]=pal(cs)
    C,C2=Q['obj'][3]; bp[256+2:256+32]=pal(C)[:30]; bp[288+2:288+32]=pal(C2)[:30]
    PALS=['title','egg','sea','death','heaven','splash','pillars','buddha','hand','mountain','sunset']; pl=b''.join((bytes(2)+pal(Q[n][3])+bytes(32))[:32] for n in PALS)
    # typing screen script (runs while the rest is typed), then the show
    boot=Show(); B=boot; B.strs=st.strs
    for r,v in ((0x6C,0x20),(0x2C,42),(0x3C,42),(0x4D,0x3F),(0x6C,0)): B.cmd(0,7,r,v)
    B.poke(0,'hdm',0x68); B.poke(0,'glo',3); B.poke(0,'glr',1); B.add(0,1,('sym','pal_title')); B.poke(0,'brt',0); B.poke(0,'btg',15); B.poke(0,'bsp',3); B.poke(0,'lon',1); B.parts(0,1,0x80,1,1,0); B.poke(0,'pon',0)
    s1='A CONTROLLER IS TYPING THIS'; B.text(.1,0,s1,0); s2='SHOW INTO EARTHBOUND'; 
    B.text(.7,1,'BYTES TYPED:      ',0); B.poke(1.5,'cshow',1)
    B.t0=B.f(2); B.add(B.t0,9,1); B.add(B.t0,7,('sym24','w_early'),('sym','n_early'),('sym','a_early')); B.t0+=2
    B.add(B.t0,10,1,('w',engine.BUFB),('w',0x4000),('w',0x4000)); B.t0+=2; B.add(B.t0,10,1,('w',engine.BUFB),('w',0x2C10),('w',0x600)); B.t0+=2
    B.add(B.t0,9,('sym8','nseg')); B.t0+=1; B.poke(0,'cshow',0); B.fade(.5,1); B.t0=B.f(1.6); start=B.t0
    ev=B.ev+[(f+start,10000+n,p) for f,n,p in st.ev]
    # layout of bank $7F
    cs=dict(FONTLEN=len(ft)); names=['font','sine','basepal','SCRIPT','SEGS','JOBS','AUDIO']
    c0,L0=engine.build({**cs,**{n:0x1000 for n in names}},b''); pos=len(c0); lay={}
    def put(n,b): nonlocal pos; lay[n]=pos; parts.append(b); pos+=len(b)
    parts=[]; put('font',bytes(ft)); put('sine',sine); put('basepal',bytes(bp)); put('pals',pl); put('strs',bytes(st.strs)); put('tabs',bytes(st.tabs))
    for i,n in enumerate(PALS): sym['pal_'+n]=lay['pals']+32*i
    # ---- second stream: segments
    data={n:Q[n][0] for n in Q}
    # sizes first: script length does not depend on symbol values
    b0=compile_([e for e in ev if e[0]<start],{**{k:0 for k in ('w_early','n_early','a_early','nseg')},**sym},0,0)
    fake={**{k:0 for k in ('w_early','n_early','a_early','nseg','w_G2B','w_M1','w_M2')},**sym}; sc=compile_(ev,fake,0,0); pos_sc=pos; jobsn=['title','obj','patch','egg','splash','sea','death','heaven','pillars','hand','buddha','mountain','sunset']
    nj=len(jobsn)*10+1; ns=8*6+6; after=pos+len(sc)+nj+ns
    title_at=after; aud_at=title_at+len(data['title'])+2
    hdr=lambda blocks:b''.join(len(x).to_bytes(2,'little')+a.to_bytes(2,'little')+x for a,x in blocks)+bytes(2)+(0x400).to_bytes(2,'little')
    main=code+body+bytes(seq); fixed=len(hdr([(0x200,bytes(d)),(0x300,ptab),(0x400,main)])); room=0xFFF0-aud_at-fixed; nv=min(len(vs),room); early=pad3(bytes(vs[nv:])); sym['a_early']=va+nv; sym['n_early']=max(1,len(early)//3); early=early or bytes(3); sym['w_early']=0x7E0000+engine.BUFB; assert len(early)<=0x4000,len(early)
    audio=hdr([(0x200,bytes(d)),(0x300,ptab),(0x400,main+bytes(vs[:nv]))])
    segs=[(sym['w_early'],early)]; src={}
    r1=0x7EB800; b1=bytearray()
    for n in ['obj','patch','egg','splash']: src[n]=(r1+len(b1),2); b1+=data[n]+bytes(2)
    segs.append((r1,pad3(bytes(b1))))
    # big region in bank 7F where the sound data was
    free=[[0x7F0000+title_at,0x7F0000+0xFFF0]]; b2=bytearray(); si=3
    for n in ['sea','death','heaven','pillars','hand','buddha','mountain','sunset']:
        src[n]=(free[0][0]+len(b2),None); b2+=data[n]+bytes(2)
    assert free[0][0]+len(b2)<=free[0][1],'pictures too big'
    # pictures in segments so that decoding can start early
    segs.append((free[0][0],pad3(bytes(b2)))); 
    for n in src:
        if src[n][1] is None: src[n]=(src[n][0],3)
    rest7=free[0][0]+len(segs[-1][1]); sp7=free[0][1]-rest7; 
    # late voices: what fits behind the pictures, else over region 1 (egg, sheet and close-up are used up by then)
    tot=0
    for g_,b in sorted(lt.items(),key=lambda kv:-len(kv[1])):
        if len(b)<=sp7: sym['w_'+g_]=rest7; segs.append((rest7,b)); rest7+=len(b); sp7-=len(b)
        else: sym['w_'+g_]=r1+tot; segs.append((r1+tot,b)); tot+=len(b); assert tot<=0x4800,(tot,sp7,{k:len(v) for k,v in lt.items()},len(vs),nv,len(sc),pos,{n:len(z) for n,z in data.items()},len(seq))
    sym['nseg']=len(segs); assert len(segs)<=8
    src['title']=(0x7F0000+title_at,0)
    sc=compile_(ev,sym,lay['strs'],lay['tabs']); lay['SCRIPT']=pos; parts.append(sc); pos+=len(sc)
    j=b''
    for n in jobsn:
        z,w,h,_,_=Q[n]; a_,sg=src[n]; j+=bytes([sg,1 if n in('obj','patch','splash','hand') else 0,1 if n in('splash','hand') else 0])+a_.to_bytes(3,'little')+w.to_bytes(2,'little')+h.to_bytes(2,'little')
    j+=b'\xFF'; lay['JOBS']=pos; parts.append(j); pos+=len(j)
    sg=b''.join(a_.to_bytes(3,'little')+b'\0'+(len(b)//3).to_bytes(2,'little') for a_,b in segs); sg=(sg+bytes(ns))[:ns]; lay['SEGS']=pos; parts.append(sg); pos+=ns
    assert pos==after; assert not data['title'] is None; parts+= [data['title']+bytes(2),audio]; lay['AUDIO']=aud_at
    c,L=engine.build({**cs,**{n:lay[n] for n in names}},b''); assert len(c)==len(c0)
    prog=c+b''.join(parts); assert len(prog)<=0xFFF0,len(prog); stream=bytes([0xA5,0x5A,0xC3])+b''.join(b for _,b in segs)
    info=dict(code=len(c),font=len(ft),script=len(sc),strs=len(st.strs),tabs=len(st.tabs),audio=len(audio),driver=len(code),samples=len(body),music=len(seq),voice={k:len(v) for k,v in V.items()},voice_total=sum(map(len,V.values())),pics={n:len(z) for n,z in data.items()},segs=[(hex(a_),len(b)) for a_,b in segs],prog=len(prog),stream=len(stream),total=len(prog)+len(stream),frames=st.end,said=st.said,showat=len(b0)+3,start=start,free=sp7,L=L,sym=sym,lay=lay,va=va)
    if verbose: print({k:v for k,v in info.items() if k not in('L','sym','lay')})
    return prog,stream,info
if __name__=='__main__': build(1)
