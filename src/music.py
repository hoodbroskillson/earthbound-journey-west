"""my own score. 100 ticks a second, beat = 60 ticks. Returns songs as track lists and sound effects as single tracks"""
INST=[('pluck',0xFF,0xEF),('flute',0xEB,0xE0),('strings',0xE8,0xE0),('choir',0xA6,0xE0),('bass',0xFF,0xF1),('taiko',0xFF,0xE0),('gong',0xFF,0xEB),('block',0xFF,0xE0),('noise',0xFF,0xF3)]
PL,FL,ST,CH,BA,TA,GO,BL,NO=range(9)
N0=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)
def nn(s):                       # 'D5','F#4','Bb3'
    k=N0[s[0]]+(1 if '#' in s else -1 if 'b' in s[1:] else 0); return k+12*(int(s[-1])+1)-24
class Tr:
    def __init__(s): s.e=[]
    def at(s,t,*b): s.e.append((t,len(s.e),bytes(b))); return s
    def ins(s,t,i,v,pan=0): return s.at(t,0xE0,i,0xE1,min(127,int(v*(1-max(0,pan)))),min(127,int(v*(1+min(0,pan)))))
    def vol(s,t,v,pan=0): return s.at(t,0xE1,min(127,int(v*(1-max(0,pan)))),min(127,int(v*(1+min(0,pan)))))
    def note(s,t,n,off=None):
        s.at(t,0x80+(nn(n) if isinstance(n,str) else n))
        if off: s.at(t+off,0xE2)
        return s
    def slide(s,t,k): return s.at(t,0xE4,k&255,k>>8&255)
    def lead(s,t,n,d,vib=1,grace=0):     # sung note: optional slide in from below, vibrato later on
        p=max(1,round(0x1000*32.703*2**((nn(n))/12)/500)); s.note(t,nn(n)-(2 if grace else 0)); u=t
        if grace: k=round(p*(1-2**(-2/12))/9); s.slide(t,k); s.slide(t+9,0); u=t+9
        if vib and d>55:
            k=max(1,round(p*.0075/6)); u+=28; g=1; s.slide(u,k); u+=4
            while u<t+d-14: g=-g; s.slide(u,g*k); u+=8
            s.slide(min(u,t+d-6),0)
        s.at(t+d-3,0xE2); return s
    def out(s):
        o=bytearray(); t=0
        for u,_,b in sorted(s.e,key=lambda x:(x[0],x[1])):
            u=int(round(u))
            while u>t: w=min(127,u-t); o.append(w); t+=w
            o+=b
        return bytes(o)+b'\1\0'
def song(*t): return [x.out() if x else None for x in t]
B=60
def gliss(tr,t,ns,dt=4,v0=40,v1=95):
    for i,n in enumerate(ns): tr.vol(t+i*dt,v0+(v1-v0)*i/len(ns),-.5+i/len(ns)).note(t+i*dt,n)
PEN=['D','F','G','A','C']; MAJ=['D','E','F#','A','B']
def run(p,o0,n): return [p[i%5]+str(o0+(i//5)+(1 if p is PEN and p[i%5]=='C' else 0)) for i in range(n)]
def drums(tr,t0,pat,v=110,low='D3'):
    for i,c in enumerate(pat):
        if c in 'xXo': tr.vol(t0+i*15,{'x':v*.55,'X':v,'o':v*.4}[c]).note(t0+i*15,low if c!='o' else 'A3')
def theme(fl,t,o=5,major=1,v=62):
    a=[('A',1.5),('B',.5),('D+',1),('B',1),('A',1.5),('F#',.5),('E',2),('D',1),('E',1),('F#',1),('A',1),('B',1.5),('A',.5),('D+',2)]
    u=t
    for n,d in a:
        k=n.replace('+',''); oc=o+(1 if '+' in n else 0); fl.lead(u,k+str(oc),d*B,grace=(n in('D+','E'))); u+=d*B
    return u
def songs():
    S={}; T=Tr
    # title: gong, glissando, first call of the theme
    g=T().ins(0,GO,105); g.note(0,'D3'); d=T().ins(0,TA,120); drums(d,0,'X.......X...x.x.X...xxxxXxXxXXXX'); p=T().ins(0,PL,80); gliss(p,24,run(PEN,3,15)); gliss(p,360,run(PEN,3,16)[::-1],4,70,30)
    s=T().ins(0,ST,34).note(0,'D3',470); s2=T().ins(0,CH,46,.4).note(6,'A3',464); f=T().ins(0,FL,62); f.lead(120,'A5',50,0); f.lead(170,'C6',30,0); f.lead(200,'D6',200,1,1)
    S['title']=song(f,p,s,s2,d,g)
    # egg: dawn, major, soft
    p=T().ins(0,PL,58)
    for b in range(5):
        for i,n in enumerate(['D3','A3','D4','F#4','A4','F#4','D4','A3'] if b%2==0 else ['B2','F#3','B3','D4','F#4','D4','B3','F#3']): p.vol(b*240+i*30,40+18*(i%4==0),(i%3-1)*.4).note(b*240+i*30,n)
    c=T().ins(0,CH,40,-.4); c2=T().ins(0,CH,36,.4)
    for b,(x,y) in enumerate([('D4','A4'),('B3','F#4'),('D4','A4'),('D4','F#4'),('E4','A4')]): c.note(b*240,x,236); c2.note(b*240,y,236)
    f=T().ins(0,FL,54); f.lead(720,'A5',100,1,1); f.lead(820,'B5',30,0); f.lead(850,'D6',110); f.lead(960,'E6',60,0,1); f.lead(1020,'D6',60,0); f.lead(1080,'B5',50,0); f.lead(1130,'A5',66,0)
    d=T().ins(0,TA,100); d.note(340,'D3').note(352,'A3').vol(364,115).note(364,'C3'); d.vol(1140,60).note(1140,'D3').note(1155,'D3').vol(1170,100).note(1170,'D3').note(1185,'D3')
    g=T().ins(0,GO,46).note(364,'A3'); b=T().ins(0,BA,52)
    for k in range(5): b.note(k*240,['D2','B1','D2','D2','A1'][k])
    S['egg']=song(f,p,c,c2,d,b) ; S['egg'][5]=b.out()
    # sea: sneaky, minor
    b=T().ins(0,BA,84); bl=T().ins(0,BL,38,.5); p=T().ins(0,PL,60,-.3); c=T().ins(0,CH,34)
    for k in range(5):
        for i,n in ((0,'D2'),(3,'D2'),(6,'F2'),(8,'G2'),(11,'G2'),(14,'A2')): b.note(k*240+i*15,n)
        for i in range(2,16,4): bl.note(k*240+i*15,'A5' if i%8==2 else 'D5')
        c.note(k*240,['D3','F3','D3','C3','D3'][k],234)
        for i,n in zip((4,6,7,12,14),(['A4','C5','A4','G4','F4'],['G4','A4','G4','F4','D4'])[k%2]): p.note(k*240+i*15,n)
    d=T().ins(0,TA,96); f=T().ins(0,FL,52); f.lead(960,'D6',50,0,1); f.lead(1010,'C6',25,0); f.lead(1035,'A5',25,0); f.lead(1060,'G5',25,0); f.lead(1085,'A5',110,1,1)
    for k in range(5): d.vol(k*240,80).note(k*240,'D3').vol(k*240+135,48).note(k*240+135,'D3')
    S['sea']=song(f,p,b,c,d,bl)
    # death: drone, heartbeat, cold plucks
    c=T().ins(0,CH,52,-.5).note(0,'D2',955); c2=T().ins(0,CH,40,.5).note(0,'Ab2',470).note(480,'A2',470); d=T().ins(0,TA,100); s=T().ins(0,ST,26); p=T().ins(0,PL,60)
    for k in range(4): d.vol(k*240,88).note(k*240,'C3').vol(k*240+20,55).note(k*240+20,'C3')
    s.lead(240,'D4',220,1,1); s.lead(720,'F4',110,1,1); s.lead(830,'D4',120)
    for t,n in ((60,'D5'),(90,'Eb5'),(120,'A4'),(300,'Ab4'),(330,'D5'),(540,'Eb5'),(570,'D5'),(600,'A4'),(840,'D5'),(870,'Eb5'),(900,'D4')): p.note(t,n)
    g=T().ins(0,GO,78).note(0,'A2').note(480,'D3')
    S['death']=song(p,c,c2,s,d,g)
    # heaven: war
    d=T().ins(0,TA,122); no=T().ins(0,NO,48); st=T().ins(0,ST,46,-.3); b=T().ins(0,BA,96); f=T().ins(0,FL,72); p=T().ins(0,PL,66,.4)
    for k in range(4):
        drums(d,k*240,'X.xxX.x.XoxxX.xx' if k<3 else 'X.xxX.x.XXXXXXXX')
        for i in range(0,16,4): no.vol(k*240+i*15,60 if i==0 else 26).note(k*240+i*15,'D6' if i==0 else 'D7')
        r=['D3','F3','C3','G3'][k]
        for i in range(8): st.note(k*240+i*30,[r,r[0]+'4',r,r[0]+'4',r,'A3',r,'A3'][i],24)
        for i in (0,3,6,8,11,14): b.note(k*240+i*15,r[0]+'2')
        for i in range(16):
            if i%4: p.vol(k*240+i*15,46).note(k*240+i*15,[['D4','F4','A4','D5'],['F4','A4','C5','F5'],['C4','G4','C5','E5'],['G4','A4','D5','G5']][k][i%4])
    for t,n,l in ((0,'D6',45),(45,'C6',15),(60,'A5',30),(90,'C6',30),(120,'D6',60),(180,'F6',60),(240,'G6',45),(285,'F6',15),(300,'D6',30),(330,'C6',30),(360,'A5',115),(480,'C6',45),(525,'D6',15),(540,'F6',30),(570,'D6',30),(600,'C6',60),(660,'A5',60),(720,'G5',30),(750,'A5',30),(780,'C6',30),(810,'D6',30),(840,'F6',30),(870,'G6',30),(900,'A6',58)): f.lead(t,n,l,1,l>=58)
    S['heaven']=song(f,p,st,b,d,no)
    # splash: big unison hit, hold, second hit on EQUAL
    d=T().ins(0,TA,127); g=T().ins(0,GO,90); no=T().ins(0,NO,80); s=T().ins(0,ST,44,-.4); s2=T().ins(0,ST,44,.4); b=T().ins(0,BA,100)
    d.note(0,'C3').note(210,'C3').vol(420,80).note(420,'D3').note(435,'D3').vol(450,110).note(450,'D3').note(465,'D3'); g.note(0,'D3'); no.note(0,'C6').note(210,'D6'); s.note(0,'D3',200).note(210,'D4',240); s2.note(0,'A3',200).note(210,'A4',240); b.note(0,'D2').note(210,'D2')
    S['splash']=song(d,g,no,s,s2,b)
    # pillars: flight, theme in major
    p=T().ins(0,PL,62); f=T().ins(0,FL,66); b=T().ins(0,BA,76); c=T().ins(0,CH,34,.4); d=T().ins(0,TA,84); s=T().ins(0,ST,30,-.4)
    ch=[('D','F#','A'),('B','D','F#'),('G','B','D'),('A','D','E'),('D','A','D')]
    for k in range(5):
        x=ch[k]; ar=[x[0]+'3',x[1]+'4',x[2]+'4',x[0]+'4',x[1]+'5',x[2]+'4',x[1]+'4',x[2]+'4']
        for i in range(16):
            if k<3 or i%2==0: p.vol(k*240+i*15,54 if i%4==0 else 36,.5-(i%5)*.25).note(k*240+i*15,ar[i%8])
        b.note(k*240,x[0]+'2'); b.note(k*240+150,x[0]+'2'); c.note(k*240,x[1]+'4',234); s.note(k*240,x[0]+'4',234)
        if k<3: drums(d,k*240,'X...x...X..xx.x.',84)
    theme(f,0); f.lead(1000,'A5',180,1,1); d.vol(960,110).note(960,'C3')
    S['pillars']=song(f,p,b,c,d,s)
    # buddha: still, huge
    g=T().ins(0,GO,90).note(0,'D2').note(360,'A2'); c=T().ins(0,CH,60,-.6); c2=T().ins(0,CH,56,.6); s=T().ins(0,ST,26); p=T().ins(0,PL,46); c3=T().ins(0,CH,50)
    c.note(0,'D3',350).note(360,'G3',350); c2.note(0,'A3',350).note(360,'D4',350); c3.note(0,'F#4',350).note(360,'G4',170).note(540,'F#4',175); s.lead(120,'D5',220); s.lead(480,'E5',110,1,1); s.lead(590,'D5',120)
    for i,n in enumerate(['D5','A5','B5','A5','D6','A5','F#5','E5']): p.note(30+i*80,n)
    S['buddha']=song(c,c2,c3,s,p,g)
    # hand: roll speeds up, 2.2 s to the impact, then only the gong
    d=T().ins(0,TA,60); t=0; dt=30.
    while t<205: d.vol(t,50+70*t/205).note(t,'D3' if t<150 else 'E3'); t+=dt; dt=max(6,dt*.86)
    d.vol(212,127).note(212,'G2'); g=T().ins(0,GO,110).note(212,'D2'); no=T().ins(0,NO,10); no.note(0,'C5').slide(0,14)
    for i in range(20): no.vol(10+i*10,10+i*3)
    no.slide(210,0).vol(212,110).note(212,'G5'); s=T().ins(0,ST,20); s.note(0,'D3').slide(0,5)
    for i in range(20): s.vol(10+i*10,20+i*1.8)
    s.slide(208,0).at(209,0xE2); b=T().ins(0,BA,115).note(212,'C2'); d2=T().ins(0,TA,120).note(214,'C3')
    S['hand']=song(d,g,no,s,b,d2)
    # mountain: alone in the snow (erhu)
    s=T().ins(0,ST,60); p=T().ins(0,PL,52,.4); no=T().ins(0,NO,7); c=T().ins(0,CH,30,-.4); b=T().ins(0,BA,50); f=T().ins(0,FL,30,.5)
    for t,n,l in ((30,'D5',110),(140,'F5',40),(180,'G5',58),(240,'A5',170),(420,'G5',30),(450,'F5',28),(480,'D5',120),(600,'C5',58),(660,'A4',58),(720,'D5',215)): s.lead(t,n,l,1,l>50)
    for t,n in ((0,'D3'),(120,'A3'),(240,'F3'),(360,'C4'),(480,'G3'),(600,'D4'),(720,'D3'),(750,'A3'),(780,'D4'),(810,'F4')): p.note(t,n)
    for k in range(4): c.note(k*240,['D3','F3','G3','D3'][k],236); b.note(k*240,['D2','F2','G2','D2'][k])
    f.lead(850,'A6',90,1,1); S['mountain']=song(s,p,c,b,f,None)
    # sunset: everybody
    d=T().ins(0,TA,104); b=T().ins(0,BA,88); p=T().ins(0,PL,64); f=T().ins(0,FL,72); s=T().ins(0,ST,42,-.3); c=T().ins(0,CH,42,.4)
    ch=[('D','F#','A'),('B','D','F#'),('G','B','D'),('A','E','A'),('D','F#','A')]
    for k in range(4):
        x=ch[k]; drums(d,k*240,'X..xx.x.X..xx.xx' if k<3 else 'X..xx.x.X.X.XXXX',104)
        for i in (0,3,6,8,11,14): b.note(k*240+i*15,x[0]+'2')
        ar=[x[0]+'3',x[1]+'4',x[2]+'4',x[0]+'4',x[1]+'5',x[2]+'4',x[1]+'4',x[2]+'4']
        for i in range(0,16): p.vol(k*240+i*15,56 if i%4==0 else 38,.5-(i%5)*.25).note(k*240+i*15,ar[i%8])
        s.note(k*240,x[0]+'4',234); c.note(k*240,x[1]+'4',234)
    theme(f,0); d.vol(960,120).note(960,'C3'); b.note(960,'D2'); s.note(960,'D4',700); c.note(960,'F#4',700); gliss(p,960,run(MAJ,3,16),5,50,90); f.ins(966,GO,96).note(966,'D3')
    S['sunset']=song(f,p,b,s,c,d)
    return S
def sfx():
    X={}; T=Tr
    X['whoosh']=T().ins(0,NO,20).note(0,'C5').slide(0,60).vol(6,46).vol(12,70).slide(14,-50).vol(20,46).vol(28,20).at(36,0xE2)
    X['slash']=T().ins(0,NO,110).note(0,'C7').slide(0,-260).vol(10,60).vol(18,24).at(26,0xE2)
    X['boom']=T().ins(0,TA,127).note(0,'G2')
    X['crack']=T().ins(0,BL,110).note(0,'C5').note(4,'F4').note(11,'A4').note(15,'D4')
    X['shine']=T().ins(0,PL,60).note(0,'D6').note(5,'F#6').note(10,'A6').note(15,'D7').note(20,'F#7').note(25,'A7').note(32,'D7')
    X['shrink']=T().ins(0,PL,90).note(0,'D6').slide(0,-90).note(12,'A5').slide(12,-70).note(24,'D5').slide(24,-40).at(50,0xE2)
    X['clang']=T().ins(0,GO,90).note(0,'D5')
    X['pop']=T().ins(0,BL,90).note(0,'D5').note(6,'A5')
    X['hit']=T().ins(0,NO,100).note(0,'C6').vol(5,50).vol(12,20).at(20,0xE2)
    return {k:v.out() for k,v in X.items()}
if __name__=='__main__':
    s=songs(); print({k:sum(len(t) for t in v if t) for k,v in s.items()},sum(len(t) for v in s.values() for t in v if t),{k:len(v) for k,v in sfx().items()})
