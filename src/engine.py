"""The show engine. Runs in bank $7F, DBR=0. Main thread decodes pictures; every vblank `frame` runs the show."""
import asmx,re
V={}; _p=0
def var(n,s=2):
    global _p
    V[n]=_p; _p+=s
for n in 'w nn ne nw ww w7 code r pp xp wid row drow dptr zp zp2 byt_k p01 p23 v fmt gx uf'.split(): var(n)
for n,s in dict(jobp=2,jsrc=4,jh=2,jbuf=2,jflag=2,fr=2,brt=1,btg=1,bsp=1,bct=1,cgw=1,hdm=1,t0=2,t1=2,t2=2,t3=2,t4=2,t5=2,scp=2,scw=2,lp=4,ll=2,lseg=2,ldon=2,lon=2,got=2,sq=1,sx1=1,stp=4,stl=2,flr=1,flg=1,flb=1,fld=1,sha=1,shd=1,shx=2,shy=2,wph=2,wsp=2,wam=1,wfr=1,wst=2,bon=1,bk=1,bw=1,bex=1,bey=1,bdk=1,glo=1,glr=1,m7p=2,m7n=2,m7on=1,pon=1,pdx=1,pdy=1,pti=1,pat=1,flA=2,flB=2,rnd=2,tx0=2,tx1=2,tn0=2,tn1=2,tv0=2,tv1=2,ta0=2,ta1=2,oi=2,hacc=1,hcn=1,hi=2,cntr=2,cshow=1,pad=1,snc=2,rgA=1,rgB=1).items(): var(n,s)
assert _p<=256,_p
P=0x0800; PR=0x1400; CU=0x1510; OAM=0x0200; WT=0x0430; BT=0x0560; NA=32; AC=0x1620; SX=0x1900; SY=0x1940
AF='life x y vx vy ay til atr flg'.split(); AO={n:AC+i*2*NA for i,n in enumerate(AF)}
BUFA=0x2000; BUFB=0x7800
NORM='''    LDA r+1
    BMI nd{0}
nl{0}: DEC byt_k+1
    BPL nh{0}
    LDA [zp]
    STA byt_k
    INC zp
    BNE nz{0}
    INC zp+1
nz{0}: LDA #$07
    STA byt_k+1
nh{0}: ASL byt_k
    ROL code
    ROL code+1
    ASL r
    ROL r+1
    BPL nl{0}
nd{0}:'''
def BIT(k,zero,one):
    """decode one decision, context number in X"""
    return f'''    LDA P,X
    STA $4202
    STA pp
    LDA r+1
    STA $4203
    REP #$20
    LDA code
    CMP $4216
    BCS bo{k}
    LDA $4216
    STA r
    SEP #$21
    LDA #$00
    SBC pp
    LSR A
    LSR A
    LSR A
    LSR A
    BNE ba{k}
    INC A
ba{k}: CLC
    ADC pp
    BCC bb{k}
    LDA #$FF
bb{k}: STA P,X
'''+NORM.format(f'{k}a')+f'''
    {zero}
bo{k}: SBC $4216
    STA code
    LDA r
    SEC
    SBC $4216
    STA r
    SEP #$20
    LDA pp
    LSR A
    LSR A
    LSR A
    LSR A
    BNE bc{k}
    INC A
bc{k}: EOR #$FF
    SEC
    ADC pp
    BNE bd{k}
    INC A
bd{k}: STA P,X
'''+NORM.format(f'{k}b')+f'''
    {one}
'''
SRC='''
    SEI
    SEP #$20
    REP #$10
    LDX #$1FFF
    TXS
    PEA $0000
    PLD
    PEA $0000
    PLB
    PLB
    LDA #$01
    STA $4200
    STZ $420C
    STZ $420B
    LDA #$80
    STA $2100
    LDX #$2101
i1: STZ $0000,X
    INX
    CPX #$2134
    BNE i1
    LDX #$0000
i2: STZ $0000,X
    INX
    CPX #$1E00
    BNE i2
    LDA #$80
    STA $2115
; clear VRAM
    LDX #$0000
    STX $2116
    LDX #$1809
    STX $4370
    LDX #zero
    STX $4372
    LDA #$7F
    STA $4374
    LDX #$0000
    STX $4375
    LDA #$80
    STA $420B
; font tiles
    LDX #$6000
    LDY #font
    LDA #$7F
    STA t0
    REP #$20
    LDA #FONTLEN
    JSR dmav
.a8
; sound: hand over to the chip's own loader, then my driver
    LDX #stub
    STX zp
    LDA #$7F
    STA zp+2
    JSR ipl
    LDX #AUDIO
    STX zp
    LDA #$7F
    STA zp+2
    JSR ipl
    LDY #$0000
i3: DEY
    BNE i3
    LDA #$87
    STA sq
; palettes: everything at once
    STZ $2121
    LDX #$2200
    STX $4370
    LDX #basepal
    STX $4372
    LDA #$7F
    STA $4374
    LDX #$0200
    STX $4375
    LDA #$80
    STA $420B
; fixed registers
    LDA #$02
    STA $2101
    LDA #$82
    STA $2101
    LDA #$30
    STA $2107
    LDA #$68
    STA $2109
    LDA #$00
    STA $210B
    LDA #$06
    STA $210C
    LDA #$C0
    STA $211A
    LDA #$A0
    STA $2125
    LDA #$01
    STA $2131
    LDA #$FF
    STA $210E
    STA $210E
    STA $2112
    STZ $2112
; HDMA: 3 wave, 4 beams, 5 mode, 6 layers
    LDX #$0D02
    STX $4330
    LDX #WT
    STX $4332
    STZ $4334
    LDX #$2604
    STX $4340
    LDX #BT
    STX $4342
    STZ $4344
    LDX #$0500
    STX $4350
    LDX #hm1
    STX $4352
    LDA #$7F
    STA $4354
    LDX #$2C00
    STX $4360
    LDX #hly
    STX $4362
    LDA #$7F
    STA $4364
    LDA #$68
    STA hdm
; map: 22 rows of picture tiles from row 1, blank elsewhere (tile $2C0)
    JSR mapset
    LDX #SCRIPT
    STX scp
    LDX #SEGS
    STX lseg
    LDX #JOBS
    STX jobp
    LDA #$01
    STA cgw
    STZ cgw
    LDX #$5A31
    STX rnd
    LDX #$0009
i4: LDA l:$7F0000+pow_,X
    STA POW,X
    DEX
    BPL i4
    LDX #$01FF
i6: LDA #$F0
    STA OAM,X
    DEX
    BPL i6
    LDX #$0027
i5: LDA t0
    CLC
    ADC #$3B
    STA t0
    STA SY,X
    LDA t1
    CLC
    ADC #$61
    STA t1
    STA SX,X
    DEX
    BPL i5
    JSR nseg
    LDA #$01
    STA bsp
    LDA $4210
; ---------------- main thread: run the picture jobs
jobs: LDX jobp
    LDA l:$7F0000,X
    CMP #$FF
    BNE j1
j0: JSR poll
    BRA j0
j1: JSR poll
    LDX jobp
    LDA ldon
    CMP l:$7F0000,X
    BCC j1
    LDA l:$7F0001,X
    BNE j2
    LDA flA
    BNE j1
    LDX #BUFA
    BRA j3
j2: LDA flB
    BNE j1
    LDX #BUFB
j3: STX jbuf
    LDX jobp
    LDA l:$7F0002,X
    STA fmt
    REP #$20
    LDA l:$7F0003,X
    STA zp
    LDA l:$7F0005,X
    AND #$00FF
    STA zp+2
    LDA l:$7F0006,X
    STA wid
    LDA l:$7F0008,X
    STA jh
    SEP #$20
    JSR decode
    LDX jobp
    LDA l:$7F0001,X
    BNE j4
    INC flA
    BRA j5
j4: INC flB
j5: REP #$20
    LDA jobp
    CLC
    ADC #$000A
    STA jobp
    SEP #$20
    BRA jobs
poll: LDA $4210
    BPL po1
    PHX
    PHY
    JSR frame
    PLY
    PLX
po1: RTS
; ---------------- picture decoder (context model + range coder)
decode: LDX #$0BFF
    LDA #$80
d1: STA P,X
    DEX
    BPL d1
    LDX #$010F
d2: STZ PR,X
    STZ CU,X
    DEX
    BPL d2
    LDY #$0001
    LDA [zp]
    STA code+1
    LDA [zp],Y
    STA code
    LDX #$FFFF
    STX r
    STZ byt_k
    STZ byt_k+1
    STZ nn+1
    STZ ne+1
    STZ row
    LDX #$001F
d3: STZ GU,X
    DEX
    BPL d3
    REP #$20
    INC zp
    INC zp
    LDA jbuf
    STA drow
    SEP #$20
drw: LDX drow
    STX dptr
    STZ w
    STZ ww
    LDX #$0000
    STX w7
    LDA PR+1
    STA nn
    LDA PR+2
    STA ne
    LDY #$0000
; a group of 8 pixels: one decision can say 'all like the pixel before'
grp: LDA $4210
    BPL gr1
    PHY
    JSR frame
    PLY
gr1: STY t0
    LSR t0
    LSR t0
    LSR t0
    LDX t0
    STX gx
    LDA w
    CMP GU,X
    BNE gr2
    ASL A
    ASL A
    ASL A
    ASL A
    ORA w
    STA t0
    LDA #$08
    STA t0+1
    LDX t0
@B5
skip8: XBA
    LDA w
    XBA
    LDA w
    STA nn
    STA ww
    REP #$20
    STA CU+2,Y
    STA CU+4,Y
    STA CU+6,Y
    STA CU+8,Y
    AND #$000F
    ASL A
    TAX
    LDA fmt
    BNE sk2
    LDA l:$7F0000+pl01,X
    STA p01
    LDA l:$7F0000+pl23,X
    LDX dptr
    STA l:$7E0010,X
    LDA p01
    STA l:$7E0000,X
    TXA
    CLC
    ADC #$0020
    BRA sk3
sk2: SEP #$20
    LDA w
    BEQ sk4
    CLC
    ADC #$20
sk4: XBA
    LDA w
    BEQ sk5
    CLC
    ADC #$20
sk5: LDX dptr
    REP #$20
    STA l:$7E0000,X
    STA l:$7E0002,X
    STA l:$7E0004,X
    STA l:$7E0006,X
    TXA
    CLC
    ADC #$0040
sk3: STA dptr
    SEP #$20
    LDA PR+10,Y
    STA ne
    REP #$20
    TYA
    CLC
    ADC #$0008
    TAY
    SEP #$20
    CPY wid
    BNE grp
    JMP rowe
gr2: STZ uf
px: LDA $4210
    BPL px1
    PHY
    JSR frame
    PLY
px1: LDA nn
    STA nw
    LDA ne
    STA nn
    LDA PR+3,Y
    STA ne
    LDA nn
    ASL A
    ASL A
    ASL A
    ORA w7
    TAX
    LDA nw
    CMP w
    BNE pa
    TXA
    ORA #$04
    TAX
pa: LDA ne
    CMP nn
    BNE pb
    TXA
    ORA #$02
    TAX
pb: LDA ww
    CMP w
    BNE pc
    TXA
    ORA #$01
    TAX
pc: STX t0
    LDA w7+1
    STA t0+1
    LDX t0
@B1
gotw: LDA w
    JMP put
notw: LDA nn
    CMP w
    BEQ tryne
    ASL A
    ASL A
    ASL A
    ASL A
    ORA w
    STA t0
    LDA #$08
    STA t0+1
    LDA ne
    CMP nn
    BNE pd
    INC t0+1
pd: LDX t0
@B2
gotn: LDA nn
    JMP put
tryne: LDA ne
    CMP nn
    BEQ lit
    CMP w
    BEQ lit
    ASL A
    ASL A
    ASL A
    ASL A
    ORA nn
    STA t0
    LDA #$0A
    STA t0+1
    LDX t0
@B3
gotne: LDA ne
    JMP put
lit: LDA w
    ASL A
    ASL A
    ASL A
    ASL A
    STA t1
    LDA #$0B
    STA t0+1
    LDA #$01
    STA v
li1: LDA v
    ORA t1
    STA t0
    LDX t0
@B4
li0b: ASL v
    BRA li2
li1b: SEC
    ROL v
li2: LDA v
    CMP #$10
    BCC li1
    AND #$0F
put: STA CU+2,Y
    CMP w
    BEQ pt1
    STZ w7
    LSR A
    STA w7+1
    ROR w7
    TYA
    AND #$07
    BEQ pt0
    INC uf
pt0: LDA CU+2,Y
    XBA
    LDA w
    STA ww
    XBA
    STA w
    BRA pt2
pt1: STA ww
pt2: LDX fmt
    BNE m7f
    LSR A
    ROL p01
    LSR A
    ROL p01+1
    LSR A
    ROL p23
    LSR A
    ROL p23+1
    INY
    TYA
    AND #$07
    BNE px
    LDX dptr
    REP #$20
    LDA p01
    STA l:$7E0000,X
    LDA p23
    STA l:$7E0010,X
    TXA
    CLC
    ADC #$0020
    STA dptr
    SEP #$20
    BRA nxp
m7f: CMP #$00
    BEQ m71
    CLC
    ADC #$20
m71: LDX dptr
    STA l:$7E0000,X
    INX
    STX dptr
    INY
    TYA
    AND #$07
    BNE px
    REP #$20
    TXA
    CLC
    ADC #$0038
    STA dptr
    SEP #$20
nxp: LDX gx
    LDA uf
    BNE nx1
    LDA w
    BRA nx2
nx1: LDA #$FF
nx2: STA GU,X
    CPY wid
    BEQ rowe
    JMP grp
rowe: REP #$20
    LDX #$010A
rc: LDA CU,X
    STA PR,X
    DEX
    DEX
    BPL rc
    SEP #$20
    LDX wid
    LDA PR+1,X
    STA PR+2,X
    INC row
    LDA fmt
    BNE rm7
    REP #$20
    INC drow
    INC drow
    LDA row
    AND #$0007
    BNE rdn
    LDA wid
    ASL A
    ASL A
    CLC
    ADC drow
    SEC
    SBC #$0010
    STA drow
    BRA rdn
rm7: REP #$20
    LDA drow
    CLC
    ADC #$0008
    STA drow
    LDA row
    AND #$0007
    BNE rdn
    LDA wid
    ASL A
    ASL A
    ASL A
    CLC
    ADC drow
    SEC
    SBC #$0040
    STA drow
rdn: SEP #$20
    LDA row
    CMP jh
    BEQ dfin
    JMP drw
dfin: RTS
; ---------------- helpers
; DMA to VRAM: X = VRAM word address, Y = source offset, t0 = source bank, A16 = length
.a16
dmav: STX $2116
    STY $4372
    STA $4375
    LDA #$1801
    STA $4370
    SEP #$20
    LDA t0
    STA $4374
    LDA #$80
    STA $420B
    RTS
mapset: LDX #$3000
    STX $2116
    REP #$20
    LDA #$0AC0
    LDY #$0020
ms1: STA $2118
    DEY
    BNE ms1
    LDA #$0800
    LDY #$02C0
ms2: STA $2118
    INC A
    DEY
    BNE ms2
    LDA #$0AC0
    LDY #$0120
ms3: STA $2118
    DEY
    BNE ms3
    SEP #$20
    RTS
; sound command: A = id, X = arguments
cmd: STA $2141
    STX $2142
    LDA sq
    INC A
    ORA #$80
    STA sq
    STA $2140
cm1: CMP $2140
    BNE cm1
    RTS
; send blocks to the sound chip's boot program: list of (count, address, bytes), a count of 0 starts it
ipl: LDY #$0000
    STY $2142
    STY $2140
ia: LDX #$00FF
    STX $2140
    LDX $2140
    CPX #$BBAA
    BNE ia
    LDA #$CC
    STA t0
ib: REP #$20
    LDA [zp],Y
    STA t2
    INY
    INY
    LDA [zp],Y
    STA $2142
    INY
    INY
    SEP #$20
    LDA t2
    ORA t2+1
    STA $2141
    LDX t2
    LDA t0
    STA $2140
ic: CMP $2140
    BNE ic
    CPX #$0000
    BEQ ih
    STZ t1
ie: LDA [zp],Y
    STA $2141
    INY
    LDA t1
    STA $2140
ig: CMP $2140
    BNE ig
    INC t1
    DEX
    BNE ie
    LDA t1
    CLC
    ADC #$05
    BNE ij
    INC A
ij: STA t0
    BRA ib
ih: RTS
    db 0,0,0,0,0,0,0,0
stub: dw 8,$F000
    db $20,$C0,$8F,$80,$F1,$5F,$C0,$FF
    dw 3,$0F27
    db $5F,$00,$F0
    dw 0,$F000
zero: dw 0
; ---------------- once per vblank
frame: LDX #$0000
    STX $2102
    LDX #$0400
    STX $4370
    LDX #OAM
    STX $4372
    STZ $4374
    LDX #$0220
    STX $4375
    LDA #$80
    STA $420B
    LDA brt
    STA $2100
    LDA hdm
    STA $420C
    LDA cgw
    STA $2130
; vertical scroll and mode 7
    LDA shy
    STA $210E
    LDA shy+1
    STA $210E
    LDA m7on
    BEQ fr1
    JSR m7up
fr1: JSR texts
    JSR script
; the controllers: three bytes a frame
    LDA lon
    BEQ fr2
    JSR load3
fr2: JSR colour
    JSR stream
    JSR wave
    LDA bon
    BEQ fr3
    JSR beams
fr3: JSR shake
    JSR bright
    JSR actors
    REP #$20
    INC fr
    SEP #$20
    RTS
load3: LDA $4212
    LSR A
    BCS load3
    LDA $4219
    STA t0
    LDA $421B
    STA t0+1
    LDA $421A
    LSR A
    LSR A
    LSR A
    LSR A
    ORA $4218
    STA t1
    LDA snc
    BNE lo1
; wait for the start mark
    LDX t0
    CPX #$5AA5
    BNE lo9
    INC snc
    RTS
lo1: LDY #$0000
    LDA t0
    STA [lp],Y
    INY
    LDA t0+1
    STA [lp],Y
    INY
    LDA t1
    STA [lp],Y
    REP #$20
    INC lp
    INC lp
    INC lp
    LDA got
    CLC
    ADC #$0001
    STA got
    DEC ll
    BNE lo8
    SEP #$20
    INC ldon
nseg: REP #$20
    LDX lseg
    LDA l:$7F0000,X
    STA lp
    LDA l:$7F0002,X
    STA lp+2
    LDA l:$7F0004,X
    STA ll
    BNE ns1
    STZ lon
ns1: TXA
    CLC
    ADC #$0006
    STA lseg
lo8: SEP #$20
lo9: RTS
; voice data to the sound chip, 3 bytes per exchange
stream: LDX stl
    BNE st0
    RTS
st0: LDY #$0000
st1: LDA [stp],Y
    STA $2141
    INY
    LDA [stp],Y
    STA $2142
    INY
    LDA [stp],Y
    STA $2143
    INY
    LDA sq
    INC A
    AND #$7F
    STA sq
    STA $2140
st2: CMP $2140
    BNE st2
    LDX stl
    DEX
    STX stl
    BEQ st3
    CPY #$0024
    BNE st1
st3: REP #$20
    TYA
    CLC
    ADC stp
    STA stp
    SEP #$20
    RTS
; ---------------- script: [wait] [op] ...
script: LDX scw
    BEQ sc1
    DEX
    STX scw
    BEQ sc1
    RTS
sc1: LDX scp
    REP #$20
    LDA l:$7F0000,X
    AND #$00FF
    ASL A
    TAX
    SEP #$20
    JSR (optab,X)
    BCC sc1
    RTS
optab: dw op_wait,op_scene,op_spawn,op_poke,op_pokw,op_text,op_cmd,op_strm,op_clr,op_wseg,op_vram,op_m7,op_pal,op_copy,op_map,op_stop
; every op: advance scp by A, carry clear = continue
adv: REP #$21
    AND #$00FF
    ADC scp
    STA scp
    SEP #$20
    CLC
    RTS
op_stop: SEC
    RTS
op_wait: LDX scp
    REP #$20
    LDA l:$7F0001,X
    STA scw
    SEP #$20
    LDA #$03
    JSR adv
    SEC
    RTS
op_wseg: LDX scp
    LDA ldon
    CMP l:$7F0001,X
    BCS ow1
    SEC
    RTS
ow1: LDA #$02
    BRA adv
; scene: palette ptr ; picture from buffer A, waits until it is ready
op_scene: LDA flA
    BNE os1
    INC cntr
    SEC
    RTS
os1: LDA #$80
    STA $2100
    STZ $420C
    LDA #$7E
    STA t0
    REP #$20
    LDX #$0000
    LDY #BUFA
    LDA #$5800
    JSR dmav
.a8
    STZ flA
    LDA m7on
    BEQ os2
    STZ m7on
    LDX #hm1
    STX $4352
os2: JSR mapset
    LDA #$01
    STA $2131
    JSR pal32
    LDA #$03
    JMP adv
pal32: LDX scp
    REP #$20
    LDA l:$7F0001,X
    STA $4372
    LDA #$2200
    STA $4370
    LDA #$0020
    STA $4375
    SEP #$20
    LDA #$7F
    STA $4374
    LDA #$20
    STA $2121
    LDA #$80
    STA $420B
    RTS
op_pal: JSR pal32
    LDA #$03
    JMP adv
; mode 7 picture from buffer B: palette ptr, matrix table ptr, count
op_m7: LDA flB
    BNE om1
    INC cntr
    SEC
    RTS
om1: LDA #$80
    STA $2100
    STZ $420C
; tile map low bytes: all 0, then 16x16
    STZ $2115
    LDX #$0000
    STX t1
    STX $2116
    LDX #$1808
    STX $4370
    LDX #zero
    STX $4372
    LDA #$7F
    STA $4374
    LDX #$4000
    STX $4375
    LDA #$80
    STA $420B
    REP #$20
    LDA #$0000
    STA t0
om2: LDA t0
    STA $2116
    SEP #$20
    LDY #$0010
    LDA t1
om3: STA $2118
    INC A
    DEY
    BNE om3
    STA t1
    REP #$20
    LDA t0
    CLC
    ADC #$0080
    STA t0
    CMP #$0800
    BNE om2
    SEP #$20
    STZ t1
    LDA #$80
    STA $2115
    LDX #$0000
    STX $2116
    LDX #$1900
    STX $4370
    LDX #BUFB
    STX $4372
    LDA #$7E
    STA $4374
    LDX #$4000
    STX $4375
    LDA #$80
    STA $420B
    STZ flB
    JSR pal32
    REP #$20
    LDX scp
    LDA l:$7F0003,X
    STA m7p
    LDA l:$7F0005,X
    STA m7n
    SEP #$20
    LDX #hm7
    STX $4352
    LDA #$01
    STA m7on
    LDA #$21
    STA $2131
    LDA #$07
    JMP adv
m7up: LDX m7p
    LDA l:$7F0000,X
    STA $211B
    LDA l:$7F0001,X
    STA $211B
    LDA l:$7F0002,X
    STA $211C
    LDA l:$7F0003,X
    STA $211C
    REP #$20
    LDA #$0000
    SEC
    SBC l:$7F0002,X
    STA t0
    SEP #$20
    LDA t0
    STA $211D
    LDA t0+1
    STA $211D
    LDA l:$7F0000,X
    STA $211E
    LDA l:$7F0001,X
    STA $211E
    LDA #$40
    STA $211F
    STZ $211F
    STA $2120
    STZ $2120
    REP #$20
    LDA #$FFC0
    CLC
    ADC shx
    STA t0
    LDA #$FFE0
    CLC
    ADC shy
    STA t1
    LDA m7n
    BEQ mu1
    DEC m7n
    TXA
    CLC
    ADC #$0004
    STA m7p
mu1: SEP #$20
    LDA t0
    STA $210D
    LDA t0+1
    STA $210D
    LDA t1
    STA $210E
    LDA t1+1
    STA $210E
    RTS
; copy a buffer to VRAM: buffer(0/1), offset, vram, length
op_vram: LDX scp
    LDA l:$7F0001,X
    BNE ov1
    LDA flA
    BRA ov2
ov1: LDA flB
ov2: BNE ov3
    SEC
    RTS
ov3: LDA #$80
    STA $2100
    LDA l:$7F0001,X
    BNE ov4
    STZ flA
    BRA ov5
ov4: STZ flB
ov5: LDA #$7E
    STA t0
    REP #$20
    LDA l:$7F0002,X
    TAY
    LDA l:$7F0006,X
    PHA
    LDA l:$7F0004,X
    TAX
    PLA
    JSR dmav
.a8
    LDA #$08
    JMP adv
; map patch: vram address, first tile, width, height
op_map: LDX scp
    REP #$20
    LDA l:$7F0001,X
    STA t0
    LDA l:$7F0003,X
    STA t1
    LDA l:$7F0005,X
    AND #$00FF
    STA t2
    LDA l:$7F0006,X
    AND #$00FF
    STA t3
mp1: LDA t0
    STA $2116
    LDY t2
    LDA t1
mp2: STA $2118
    INC A
    DEY
    BNE mp2
    STA t1
    LDA t0
    CLC
    ADC #$0020
    STA t0
    DEC t3
    BNE mp1
    SEP #$20
    LDA #$07
    JMP adv
op_poke: LDX scp
    LDA l:$7F0001,X
    STA t0
    STZ t0+1
    LDA l:$7F0002,X
    LDX t0
    STA d:$00,X
    LDA #$03
    JMP adv
op_pokw: LDX scp
    LDA l:$7F0001,X
    STA t0
    STZ t0+1
    REP #$20
    LDA l:$7F0002,X
    LDX t0
    STA d:$00,X
    SEP #$20
    LDA #$04
    JMP adv
op_copy: LDX scp
    REP #$20
    LDA l:$7F0001,X
    STA t0
    LDA l:$7F0003,X
    STA (t0)
    SEP #$20
    LDA #$05
    JMP adv
op_cmd: LDX scp
    LDA l:$7F0001,X
    PHA
    REP #$20
    LDA l:$7F0002,X
    TAX
    SEP #$20
    PLA
    JSR cmd
    LDA #$04
    JMP adv
; stream: source long, triples, sound address
op_strm: LDX stl
    BEQ or1
    SEC
    RTS
or1: LDX scp
    REP #$20
    LDA l:$7F0001,X
    STA stp
    LDA l:$7F0002,X
    STA stp+1
    LDA l:$7F0004,X
    STA stl
    LDA l:$7F0006,X
    TAX
    SEP #$20
    LDA #$01
    JSR cmd
    LDA #$08
    JMP adv
; spawn: slot, then 9 words
op_spawn: LDX scp
    REP #$20
    LDA l:$7F0001,X
    AND #$00FF
    ASL A
    TAY
@SPAWN
    SEP #$20
    LDA #$14
    JMP adv
; text: line, column|attr, string ptr, length
op_text: LDX scp
    LDA l:$7F0001,X
    REP #$20
    BNE ox1
    LDA l:$7F0002,X
    STA tv0
    LDA l:$7F0004,X
    STA ta0
    LDA l:$7F0006,X
    STA tx0
    LDA l:$7F0008,X
    STA tn0
    BRA ox2
ox1: LDA l:$7F0002,X
    STA tv1
    LDA l:$7F0004,X
    STA ta1
    LDA l:$7F0006,X
    STA tx1
    LDA l:$7F0008,X
    STA tn1
ox2: SEP #$20
    LDA #$0A
    JMP adv
op_clr: LDX #$6AE0
    STX $2116
    LDX #$1809
    STX $4370
    LDX #zero
    STX $4372
    LDA #$7F
    STA $4374
    LDX #$0240
    STX $4375
    LDA #$80
    STA $420B
    LDX #$0000
    STX tn0
    STX tn1
    LDA #$01
    JMP adv
; typewriter: one letter per line and frame
texts: LDX tn0
    BEQ tt1
    DEX
    STX tn0
    LDX tx0
    INX
    STX tx0
    LDY tv0
    REP #$20
    LDA l:$7EFFFF,X
    AND #$00FF
    ORA ta0
    JSR putc
    STY tv0
tt1: LDX tn1
    BEQ tt2
    DEX
    STX tn1
    LDX tx1
    INX
    STX tx1
    LDY tv1
    REP #$20
    LDA l:$7EFFFF,X
    AND #$00FF
    ORA ta1
    JSR putc
    STY tv1
tt2: LDA cshow
    BNE cn0
    RTS
; byte counter on the loading screen: got*3 in decimal
cn0: REP #$20
    LDA got
    ASL A
    CLC
    ADC got
    STA t0
    LDA #$0000
    ADC #$0000
    STA t2
    LDX #$6B54
    STX $2116
    LDY #$0000
cn1: LDX #$0000
cn2: LDA t2
    BNE cn3
    LDA t0
    CMP pow,Y
    BCC cn4
cn3: LDA t0
    SEC
    SBC pow,Y
    STA t0
    LDA t2
    SBC #$0000
    STA t2
    INX
    BRA cn2
cn4: TXA
    CLC
    ADC #$2410
    STA DIG,Y
    STA $2118
    INY
    INY
    CPY #$000A
    BNE cn1
    LDX #$6B74
    STX $2116
    LDY #$0000
cn5: LDA DIG,Y
    CLC
    ADC #$0060
    STA $2118
    INY
    INY
    CPY #$000A
    BNE cn5
    SEP #$20
    RTS
.a16
putc: STY $2116
    STA $2118
    PHA
    TYA
    CLC
    ADC #$0020
    STA $2116
    PLA
    CLC
    ADC #$0060
    STA $2118
    INY
    SEP #$20
    RTS
.a8
; ---------------- fixed colour: flash + glow
colour: LDA bon
    BEQ co0
; beams: gold light inside the windows, flickering
    LDA fr
    AND #$03
    CLC
    ADC bk
    JSR lim
    STA t0
    ORA #$20
    STA $2132
    LDA t0
    LSR A
    LSR A
    STA t1
    LDA t0
    SEC
    SBC t1
    ORA #$40
    STA $2132
    LDA t1
    ORA #$80
    STA $2132
    LDA bk
    CMP bdk
    BEQ co9
    BCC cb1
    DEC bk
    BRA co9
cb1: INC bk
    INC bk
co9: RTS
co0: LDA glo
    BEQ co1
    LDA fr
    REP #$20
    AND #$00FF
    TAX
    SEP #$20
    LDA l:$7F0000+sine,X
    STA $4202
    LDA glo
    STA $4203
    NOP
    NOP
    NOP
    LDA $4217
co1: STA t0
    LDA glr
    AND #$01
    BEQ c1a
    LDA t0
c1a: CLC
    ADC flr
    JSR lim
    ORA #$20
    STA $2132
    LDA glr
    AND #$02
    BEQ c1b
    LDA t0
c1b: CLC
    ADC flg
    JSR lim
    ORA #$40
    STA $2132
    LDA glr
    AND #$04
    BEQ c1c
    LDA t0
c1c: CLC
    ADC flb
    JSR lim
    ORA #$80
    STA $2132
    LDX #$0002
co2: LDA flr,X
    SEC
    SBC fld
    BCS co3
    LDA #$00
co3: STA flr,X
    DEX
    BPL co2
    RTS
lim: CMP #$20
    BCC li9
    LDA #$1F
li9: RTS
; brightness walks to its target
bright: DEC bct
    BPL br9
    LDA bsp
    STA bct
    LDA brt
    AND #$0F
    CMP btg
    BEQ br8
    BCC br1
    DEC A
    BRA br8
br1: INC A
br8: STA brt
br9: RTS
; ---------------- shake
shake: REP #$20
    LDA rnd
    ASL A
    BCC sh1
    EOR #$1D87
sh1: STA rnd
    SEP #$20
    LDX #$0000
    STX t2
    LDA sha
    BEQ sh3
    LDA rnd
    AND sha
    STA t2
    LDA rnd+1
    AND sha
    STA t2+1
    LDA fr
    AND shd
    BNE sh3
    LSR sha
sh3: REP #$20
    LDA t2
    AND #$00FF
    STA shx
    LDA t2+1
    AND #$00FF
    CLC
    ADC #$FFFF
    STA shy
    SEP #$20
    RTS
; ---------------- wave: per 2 lines horizontal offset
wave: LDA wam
    BNE wv0
    LDA #$7F
    STA WT
    STA WT+3
    LDA shx
    STA WT+1
    STA WT+4
    STZ WT+2
    STZ WT+5
    STZ WT+6
    RTS
wv0: LDX #$0000
    LDA #$08
    STA WT
    LDA shx
    STA WT+1
    STZ WT+2
    LDX #$0003
    LDY #$0000
    STZ t1+1
    LDA wph+1
    STA t1
    LDA wam
    LSR A
    STA t3
wv1: LDA #$02
    STA WT,X
    CPY wst
    BCS wv2
    LDA shx
    BRA wv3
wv2: PHX
    LDX t1
    LDA l:$7F0000+sine,X
    STA $4202
    LDA wam
    STA $4203
    LDA t1
    CLC
    ADC wfr
    STA t1
    PLX
    LDA $4217
    SEC
    SBC t3
    CLC
    ADC shx
wv3: STA WT+1,X
    ASL A
    LDA #$00
    BCC wv4
    LDA #$FF
wv4: STA WT+2,X
    INX
    INX
    INX
    INY
    CPY #$0058
    BNE wv1
    LDA #$01
    STA WT,X
    STZ WT+1,X
    STZ WT+2,X
    STZ WT+3,X
    REP #$20
    LDA wph
    CLC
    ADC wsp
    STA wph
    SEP #$20
    RTS
; ---------------- two beams of light from (bex,bey) up to the top of the picture
beams: LDA cgw
    CMP #$10
    BEQ bm0
    RTS
bm0: LDX #$0000
; lines above the picture: closed windows
    LDA #$08
    JSR bclo
; row pairs from the top down: distance d = bey-line
    LDA bey
    SEC
    SBC #$08
    LSR A
    STA t3
bm1: LDA #$02
    STA BT,X
    LDA t3
    STA $4202
    LDA bw
    STA $4203
    NOP
    NOP
    LDA t3
    LSR A
    LSR A
    INC A
    INC A
    STA t2
; offset of the centre = d*2*bw/128
    LDA $4216
    ASL A
    LDA $4217
    ROL A
    STA t2+1
    LDA bex
    SEC
    SBC t2+1
    BCS bma
    LDA #$00
bma: PHA
    SEC
    SBC t2
    BCS bmb
    LDA #$00
bmb: STA BT+1,X
    PLA
    CLC
    ADC t2
    STA BT+2,X
    LDA bex
    CLC
    ADC #$08
    BCS bmc
    CLC
    ADC t2+1
    BCC bmd
bmc: LDA #$FF
bmd: PHA
    SEC
    SBC t2
    STA BT+3,X
    PLA
    CLC
    ADC t2
    BCC bme
    LDA #$FF
bme: STA BT+4,X
    INX
    INX
    INX
    INX
    INX
    DEC t3
    BNE bm1
    LDA #$01
    JSR bclo
    STZ BT,X
    RTS
bclo: STA BT,X
    LDA #$FF
    STA BT+1,X
    STZ BT+2,X
    STA BT+3,X
    STZ BT+4,X
    INX
    INX
    INX
    INX
    INX
    RTS
; ---------------- sprites
actors: LDX #$0000
    STX oi
    STX hi
    LDA #$04
    STA hcn
    LDX #$0000
ac1: REP #$20
    LDA FLG,X
    BIT #$0001
    BNE ac2
acno: LDY oi
    LDA #$F080
    STA OAM,Y
    SEP #$20
    SEC
    ROR hacc
    CLC
    ROR hacc
    JMP acn
ac2:
.a16
    LDA X_,X
    CLC
    ADC VX,X
    STA X_,X
    LDA VY,X
    CLC
    ADC AY,X
    STA VY,X
    CLC
    ADC Y_,X
    STA Y_,X
    LDA LIFE,X
    BEQ ac3
    DEC A
    STA LIFE,X
    BNE ac3
    STZ FLG,X
ac3: LDA FLG,X
    BIT #$0002
    BEQ ac4
; ghost: every other frame
    LDA fr
    AND #$0001
    BNE acno
ac4: LDY oi
    LDA FLG,X
    BIT #$0004
    BEQ ac5
; bobbing
    LDA fr
    ASL A
    ASL A
    AND #$00FF
    PHX
    TAX
    LDA l:$7F0000+sine,X
    PLX
    AND #$00FF
    LSR A
    LSR A
    LSR A
    LSR A
    LSR A
    BRA ac6
ac5: LDA #$0000
ac6: STA t1
    LDA Y_,X
    LSR A
    LSR A
    LSR A
    LSR A
    CLC
    ADC t1
    SEC
    SBC shy
    SEP #$20
    STA OAM+1,Y
    REP #$20
    LDA X_,X
    LSR A
    LSR A
    LSR A
    LSR A
    SEC
    SBC shx
    SEP #$20
    STA OAM,Y
    XBA
    LSR A
    ROR hacc
    LDA FLG+1,X
    LSR A
    ROR hacc
    LDA TIL,X
    STA OAM+2,Y
    LDA ATR,X
    STA OAM+3,Y
acn: JSR oadv
    INX
    INX
    CPX #NA2
    BNE ac1
; particles: OAM 32-63
    LDY #$0000
    LDX #$0000
    LDA pon
    BNE pa2
pa1: LDA #$F0
    STA OAM+129,Y
    INY
    INY
    INY
    INY
    INX
    CPX #$0020
    BNE pa1
    RTS
pa2: LDA fr
    LSR A
    BCC pa3
    INX
pa3: LDA SX,X
    CLC
    ADC pdx
    STA SX,X
    TXA
    LSR A
    AND #$03
    CLC
    ADC pdy
    CLC
    ADC SY,X
    STA SY,X
    INX
    INX
    CPX #$0020
    BCC pa3
    LDX #$0000
pa4: LDA SX,X
    STA OAM+128,Y
    LDA SY,X
    CMP #$F0
    BCC pa5
    LDA #$F0
pa5: STA OAM+129,Y
    LDA pti
    STA OAM+130,Y
    LDA pat
    STA OAM+131,Y
    INY
    INY
    INY
    INY
    INX
    CPX #$0020
    BNE pa4
    RTS
oadv: REP #$20
    LDA oi
    CLC
    ADC #$0004
    STA oi
    SEP #$20
    DEC hcn
    BNE oa1
    LDA #$04
    STA hcn
    LDY hi
    LDA hacc
    STA OAMH,Y
    INY
    STY hi
oa1: RTS
hm1: db 127,9,97,9,1,9,0
hm7: db 127,7,57,7,1,9,0
hly: db 8,$00,127,$15,49,$15,1,$04,0
pl01: dw $0000,$00FF,$FF00,$FFFF,$0000,$00FF,$FF00,$FFFF,$0000,$00FF,$FF00,$FFFF,$0000,$00FF,$FF00,$FFFF
pl23: dw $0000,$0000,$0000,$0000,$00FF,$00FF,$00FF,$00FF,$FF00,$FF00,$FF00,$FF00,$FFFF,$FFFF,$FFFF,$FFFF
pow_: dw 10000,1000,100,10,1
'''
def build(consts,data):
    """consts: symbol values; data: bytes placed after the code"""
    s=SRC
    s=s.replace('@B1',BIT(1,'BRA gotw','BRA notw')).replace('@B2',BIT(2,'BRA gotn','BRA tryne')).replace('@B3',BIT(3,'BRA gotne','BRA lit')).replace('@B5',BIT(5,'BRA skip8','BRA gr2')).replace('@B4',BIT(4,'BRA li0b','BRA li1b'))
    s=s.replace('@SPAWN','\n'.join(f'    LDA l:${0x7F0002+i*2:06X},X\n    STA {AO[n]},Y' for i,n in enumerate(AF)))
    s=s.replace('CMP pow,Y','CMP POW,Y').replace('SBC pow,Y','SBC POW,Y')
    names=dict(LIFE='life',X_='x',Y_='y',VX='vx',VY='vy',AY='ay',TIL='til',ATR='atr',FLG='flg')
    sy=dict(P=P,PR=PR,CU=CU,OAM=OAM,OAMH=OAM+0x200,WT=WT,BT=BT,SX=SX,SY=SY,BUFA=BUFA,BUFB=BUFB,NA2=NA*2,POW=0x1980,DIG=0x1990,GU=0x19A0,**{k:AO[v] for k,v in names.items()},**consts)
    code,L=asmx.build(s+'\nENDCODE: db 0\n',0,sy,V); return code,L
