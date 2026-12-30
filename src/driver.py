"""Own sound driver for the SNES sound chip: 7 sequenced channels + 1 speech channel, streaming port protocol."""
import math
from spcasm import assemble
ORG=0x0400; DIR=0x0200; PTAB=0x0300
SRC='''
last=
'''
# direct page
DP=dict(last=0,tmp=1,dst=2,tk=4,ch=5,reg=6,kon=7,kof=8,duck=9,dtgt=10,p=12,spp=14,spv=18,nk=19,
 pl=0x20,ph=0x28,wt=0x30,ins=0x38,vl=0x40,vr=0x48,ptl=0x50,pth=0x58,bl=0x60,bh=0x68,rl=0x70,rh=0x78,bit=0x80)
CODE='''
start: clrp
 di
 mov x,#$EF
 mov sp,x
 mov x,#0
 mov a,#0
z1: mov d0+x,a
 inc x
 cmp x,#$E0
 bne z1
 mov x,#0
 setc
 mov a,#1
z2: mov bit+x,a
 asl a
 inc x
 cmp x,#8
 bne z2
 mov x,#0
z3: mov a,!dspi+x
 bmi z4
 mov $F2,a
 inc x
 mov a,!dspi+x
 mov $F3,a
 inc x
 bra z3
z4: mov $F1,#0
 mov $FA,#80
 mov $F1,#1
 mov duck,#255
 mov dtgt,#255
 mov last,#0
 mov $F4,#0
 mov a,$FD
main: mov a,$F4
 cmp a,last
 beq m1
 call !cmd
m1: mov a,$FD
 beq main
 mov tk,a
m2: call !tick
 dbnz tk,m2
 bra main

cmd: mov a,$F4
 mov tmp,a
 mov a,$F4
 cmp a,tmp
 bne cmd
 mov last,a
 and a,#$80
 bne c0
 mov y,#0
 mov a,$F5
 mov [dst]+y,a
 inc y
 mov a,$F6
 mov [dst]+y,a
 inc y
 mov a,$F7
 mov [dst]+y,a
 mov $F4,last
 mov a,#3
 mov y,#0
 addw ya,dst
 movw dst,ya
 ret
c0: mov a,$F6
 mov y,$F7
 movw p,ya
 mov a,$F5
 mov $F4,last
 cmp a,#1
 bne c1
 movw ya,p
 movw dst,ya
 ret
c1: cmp a,#2
 bne c2
 ; speak: p = sample, p+1 = volume
 mov $F2,#$5C
 mov $F3,#$80
 mov $F2,#$70
 mov $F3,p+1
 mov $F2,#$71
 mov $F3,p+1
 mov $F2,#$74
 mov $F3,p
 mov $F2,#$72
 mov $F3,spp
 mov $F2,#$73
 mov $F3,spp+1
 mov spv,#2
 ret
c2: cmp a,#3
 bne c3
 movw ya,p
 movw spp,ya
 ret
c3: cmp a,#4
 bne c4
 ; song: p -> 6 pointers
 mov x,#0
 mov y,#0
s1: mov a,[p]+y
 mov pl+x,a
 inc y
 mov a,[p]+y
 mov ph+x,a
 inc y
 mov a,#1
 mov wt+x,a
 mov a,#0
 mov bl+x,a
 mov bh+x,a
 inc x
 cmp x,#6
 bne s1
 mov $F2,#$5C
 mov $F3,#$3F
 mov kof,#0
 ret
c4: cmp a,#5
 bne c5
 mov a,p
 mov pl+6,a
 mov a,p+1
 mov ph+6,a
 mov wt+6,#1
 mov bl+6,#0
 mov bh+6,#0
 ret
c5: cmp a,#6
 bne c6
 mov dtgt,p
 ret
c6: cmp a,#7
 bne c7
 mov $F2,p
 mov $F3,p+1
c7: ret

tick: mov $F2,#$5C
 mov $F3,#0
 mov kon,#0
 mov kof,#0
 mov a,spv
 beq t0b
 dec spv
 bne t0b
 mov kon,#$80
t0b:
 ; duck follows its target
 mov a,duck
 cmp a,dtgt
 beq t1a
 bcs t1b
 clrc
 adc a,#5
 bcc t1c
 mov a,#255
t1c: cmp a,dtgt
 bcc t1d
 mov a,dtgt
 bra t1d
t1b: setc
 sbc a,#5
 bcs t1e
 mov a,#0
t1e: cmp a,dtgt
 bcs t1d
 mov a,dtgt
t1d: mov duck,a
t1a: mov x,#0
t2: mov ch,x
 mov a,ph+x
 bne t2a
 jmp !nxt
t2a: dec wt+x
 bne t3
 call !events
t3: ; pitch slide
 mov x,ch
 mov a,ptl+x
 clrc
 adc a,bl+x
 mov ptl+x,a
 mov a,pth+x
 adc a,bh+x
 mov pth+x,a
 mov a,x
 xcn a
 mov reg,a
 or a,#2
 mov $F2,a
 mov a,ptl+x
 mov $F3,a
 inc $F2
 mov a,pth+x
 mov $F3,a
 mov $F2,reg
 mov a,vl+x
 mov y,duck
 cmp x,#6
 bne t4
 mov y,#255
t4: mul ya
 mov a,y
 mov $F3,a
 inc $F2
 mov a,vr+x
 mov y,duck
 cmp x,#6
 bne t5
 mov y,#255
t5: mul ya
 mov a,y
 mov $F3,a
nxt: mov x,ch
 inc x
 cmp x,#7
 beq t6
 jmp !t2
t6: mov a,kof
 beq t7
 mov $F2,#$5C
 mov $F3,a
t7: mov a,kon
 beq t8
 mov $F2,#$4C
 mov $F3,a
t8: ret

events: mov a,pl+x
 mov y,ph+x
 movw p,ya
 mov y,#0
e0: mov a,[p]+y
 incw p
 cmp a,#0
 bne e1
 mov ph+x,a
 mov a,bit+x
 or a,kof
 mov kof,a
 ret
e1: cmp a,#$80
 bcs e2
 mov wt+x,a
 mov a,p
 mov pl+x,a
 mov a,p+1
 mov ph+x,a
 ret
e2: cmp a,#$E0
 bcs e3
 ; note
 and a,#$7F
 asl a
 mov y,a
 mov a,!PTAB+y
 mov ptl+x,a
 mov a,!PTAB1+y
 mov pth+x,a
 mov y,#0
 mov a,#0
 mov bl+x,a
 mov bh+x,a
 mov a,bit+x
 or a,kon
 mov kon,a
 jmp !e0
e3: bne e4
 ; instrument: srcn, adsr1, adsr2, gain
 mov a,x
 xcn a
 or a,#4
 mov $F2,a
 mov a,[p]+y
 incw p
 push x
 mov x,a
 mov a,!itab+x
 mov $F3,a
 inc $F2
 mov a,!itab1+x
 mov $F3,a
 inc $F2
 mov a,!itab2+x
 mov $F3,a
 pop x
 jmp !e0
e4: cmp a,#$E1
 bne e5
 mov a,[p]+y
 incw p
 mov vl+x,a
 mov a,[p]+y
 incw p
 mov vr+x,a
 jmp !e0
e5: cmp a,#$E2
 bne e6
 mov a,bit+x
 or a,kof
 mov kof,a
 jmp !e0
e6: cmp a,#$E3
 bne e7
 mov a,[p]+y
 push a
 incw p
 mov a,[p]+y
 mov p+1,a
 pop a
 mov p,a
 jmp !e0
e7: cmp a,#$E4
 bne e8
 mov a,[p]+y
 incw p
 mov bl+x,a
 mov a,[p]+y
 incw p
 mov bh+x,a
 jmp !e0
e8: cmp a,#$E6
 bne e9
 mov a,[p]+y
 push a
 incw p
 mov a,[p]+y
 push a
 incw p
 mov a,p
 mov rl+x,a
 mov a,p+1
 mov rh+x,a
 pop a
 mov p+1,a
 pop a
 mov p,a
 jmp !e0
e9: mov a,rl+x
 mov p,a
 mov a,rh+x
 mov p+1,a
 jmp !e0
'''
INST=[('pluck',0x8F,0x71),('flute',0xCB,0xE8),('strings',0xA7,0xE4),('taiko',0xFF,0xE0),('gong',0xFF,0xEF),('block',0xFF,0xE0),('bass',0x8F,0x73),('choir',0x95,0xE6)]
def build(samples,songs=b'',esa=0xDF,edl=4,fir=(0x58,0x20,0x0C,0x04,0,0,0,0),evol=36,efb=70,eon=0x3F,mvol=90,inst=INST):
    """samples: dict name->(brr bytes, loop byte offset or None). returns (blob for ORG.., syms, end address)"""
    names=list(samples); idx={n:i for i,n in enumerate(names)}
    dsp=[(0x6C,0x60),(0x5C,0xFF),(0x4C,0),(0x0C,mvol),(0x1C,mvol),(0x2C,0),(0x3C,0),(0x2D,0),(0x3D,0),(0x4D,0),(0x5D,DIR>>8),(0x6D,esa),(0x7D,edl),(0x0D,efb)]
    dsp+=[(16*i+15,fir[i]&255) for i in range(8)]+[(0x75,0),(0x77,0x7F),(0x7C,0)]
    d=CODE+'dspi: db '+','.join(f'{a},{b}' for a,b in dsp)+',255\n'
    d+='itab: db '+','.join(str(idx.get(n,0)) for n,_,_ in inst)+'\nitab1: db '+','.join(str(a) for _,a,_ in inst)+'\nitab2: db '+','.join(str(b) for _,_,b in inst)+'\nendcode: nop\n'
    sy=dict(DP); sy.update(d0=0,PTAB=PTAB,PTAB1=PTAB+1); code,L=assemble(d,ORG,sy)
    tab=b''.join(min(0x3FFF,round(0x1000*32.703*2**(n/12)/500)).to_bytes(2,'little') for n in range(96))
    a=ORG+len(code); dr=bytearray(); body=bytearray()
    for n in names:
        b,lp=samples[n]; dr+=(a+len(body)).to_bytes(2,'little')+(a+len(body)+(lp or 0)).to_bytes(2,'little'); body+=b
    return code,bytes(tab),bytes(dr),bytes(body),L,a
