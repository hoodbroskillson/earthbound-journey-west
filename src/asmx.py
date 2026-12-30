"""Tiny 65816 assembler: enough for the loader and the angel show. Labels, .a16/.a8/.x16/.x8, db/dw."""
import re
T={}
def add(m,**k):
    for a,o in k.items(): T[(m,a)]=o
ALU=dict(ORA=0x00,AND=0x20,EOR=0x40,ADC=0x60,STA=0x80,LDA=0xA0,CMP=0xC0,SBC=0xE0)
for m,b in ALU.items():
    add(m,imm=b+9,dp=b+5,dpx=b+0x15,ab=b+0xD,abx=b+0x1D,aby=b+0x19,lo=b+0xF,lox=b+0x1F,ind=b+0x12,indy=b+0x11,il=b+7,ily=b+0x17,sr=b+3)
del T[('STA','imm')]
add('LDX',imm=0xA2,dp=0xA6,ab=0xAE,aby=0xBE); add('LDY',imm=0xA0,dp=0xA4,ab=0xAC,abx=0xBC,dpx=0xB4)
add('STX',dp=0x86,ab=0x8E); add('STY',dp=0x84,ab=0x8C); add('STZ',dp=0x64,ab=0x9C,abx=0x9E,dpx=0x74)
add('CPX',imm=0xE0,dp=0xE4,ab=0xEC); add('CPY',imm=0xC0,dp=0xC4,ab=0xCC)
add('INC',dp=0xE6,ab=0xEE,abx=0xFE,imp=0x1A); add('DEC',dp=0xC6,ab=0xCE,abx=0xDE,imp=0x3A)
add('ASL',imp=0x0A,dp=6,ab=0xE); add('LSR',imp=0x4A,dp=0x46,ab=0x4E); add('ROL',imp=0x2A); add('ROR',imp=0x6A)
add('BIT',imm=0x89,dp=0x24,ab=0x2C); add('JMP',ab=0x4C,lo=0x5C,ind=0x6C); add('JML',lo=0x5C); add('JSR',ab=0x20); add('JSL',lo=0x22)
add('ROL',dp=0x26,ab=0x2E); add('ROR',dp=0x66,ab=0x6E); add('INC',dpx=0xF6); add('DEC',dpx=0xD6); add('STY',dpx=0x94); add('LDY',aby=0xB9) if 0 else None; add('JMP',xi=0x7C); add('JSR',xi=0xFC); add('REP',i8=0xC2); add('SEP',i8=0xE2); add('PEA',ab=0xF4)
for m,o in dict(TXY=0x9B,TYX=0xBB,TAX=0xAA,TAY=0xA8,TXA=0x8A,TYA=0x98,TXS=0x9A,TCS=0x1B,TCD=0x5B,XBA=0xEB,INX=0xE8,INY=0xC8,DEX=0xCA,DEY=0x88,PHA=0x48,PLA=0x68,PHX=0xDA,PLX=0xFA,PHY=0x5A,PLY=0x7A,PHB=0x8B,PLB=0xAB,PHD=0x0B,PLD=0x2B,PHP=8,PLP=0x28,PHK=0x4B,RTS=0x60,RTL=0x6B,RTI=0x40,SEI=0x78,CLI=0x58,CLC=0x18,SEC=0x38,NOP=0xEA,WAI=0xCB,XCE=0xFB,CLD=0xD8).items(): add(m,imp=o)
BR=dict(BPL=0x10,BMI=0x30,BVC=0x50,BVS=0x70,BCC=0x90,BCS=0xB0,BNE=0xD0,BEQ=0xF0,BRA=0x80)
class Range(Exception): pass
def assemble(src,org,syms=None,dpn=()):
    L=dict(syms or {}); L.update({k:v for k,v in dict(dpn).items()}); isdp=re.compile(r'(\$[0-9A-Fa-f]{2}|(%s)(\+\d+)?)$'%('|'.join(sorted(dpn,key=len,reverse=True)) or '~~')); lines=[l.split(';')[0].rstrip() for l in src.split('\n')]
    for ps in (0,1,2):
        pc=org; out=bytearray(); a16=x16=True
        def ev(t):
            t=t.strip(); f=lambda s:re.sub(r'\$([0-9A-Fa-f]+)',lambda m:str(int(m[1],16)),s)
            if t[0]=='<': return ev(t[1:])&255
            if t[0]=='>': return ev(t[1:])>>8&255
            if t[0]=='^': return ev(t[1:])>>16&255
            t=re.sub(r'(?<![\w$])([A-Za-z_]\w*)',lambda m:str(L.get(m[1],org if ps==0 else None)),f(t))
            return eval(t)
        for l in lines:
            m=re.match(r'^(\w+):\s*(.*)$',l)
            if m: L[m[1]]=pc; l=m[2]
            l=l.strip()
            if not l: continue
            w=l.split(None,1); op=w[0]; arg=w[1] if len(w)>1 else ''; st=len(out)
            if op=='.a16': a16=True
            elif op=='.a8': a16=False
            elif op=='.x16': x16=True
            elif op=='.x8': x16=False
            elif op=='db': out+=bytes(ev(x)&255 for x in arg.split(','))
            elif op=='dw': 
                for x in arg.split(','): out+=(ev(x)&0xFFFF).to_bytes(2,'little')
            elif op in BR:
                o=ev(arg)-(pc+2)
                if ps==2 and not -128<=o<128: raise Range(l)
                out+=bytes([BR[op],o&255])
            elif op in('BRL','PER'): out+=bytes([0x82 if op=='BRL' else 0x62])+((ev(arg)-(pc+3))&0xFFFF).to_bytes(2,'little')
            elif op in('MVN','MVP'): s,d=arg.split(','); out+=bytes([0x54 if op=='MVN' else 0x44,ev(d)&255,ev(s)&255])
            elif op in('REP','SEP'):
                v=ev(arg[1:]); out+=bytes([T[(op,'i8')],v])
                if v&0x20: a16=op=='REP'
                if v&0x10: x16=op=='REP'
            elif not arg or arg=='A': out.append(T[(op,'imp')])
            elif arg[0]=='#':
                wide=x16 if op in('LDX','LDY','CPX','CPY') else a16; v=ev(arg[1:]); out.append(T[(op,'imm')]); out+=(v&(0xFFFF if wide else 255)).to_bytes(2 if wide else 1,'little')
            else:
                a=arg.replace(' ',''); mode=None
                for pat,md in ((r'^\[(.+)\],Y$','ily'),(r'^\[(.+)\]$','il'),(r'^\((.+),X\)$','xi'),(r'^\((.+)\),Y$','indy'),(r'^\((.+)\)$','ind'),(r'^(.+),S$','sr'),(r'^(.+),X$','X'),(r'^(.+),Y$','aby'),(r'^(.+)$','n')):
                    m=re.match(pat,a)
                    if m: mode=md; a=m[1]; break
                sz=None
                if a[:2] in('l:','d:','a:'): sz=a[0]; a=a[2:]
                v=ev(a)
                if mode in('ily','il','indy','sr') or (mode=='ind' and op!='JMP'): out+=bytes([T[(op,mode)],v&255])
                elif mode=='xi': out+=bytes([T[(op,'xi')]])+(v&0xFFFF).to_bytes(2,'little')
                elif mode=='ind': out+=bytes([0x6C])+(v&0xFFFF).to_bytes(2,'little')
                else:
                    if sz is None and mode in('n','X') and isdp.match(a) and (op,'dp' if mode=='n' else 'dpx') in T: sz='d'
                    if sz is None: sz='l' if op in('JSL','JML') or v>0xFFFF else 'a'
                    if sz=='l' and mode=='n' and (op,'lo') not in T: sz='a'; v&=0xFFFF
                    md={'l':'lo','d':'dp','a':'ab'}[sz] if mode=='n' else ({'l':'lox','d':'dpx','a':'abx'}[sz] if mode=='X' else 'aby')
                    out.append(T[(op,md)]); out+=(v).to_bytes({'l':3,'d':1,'a':2}[sz],'little')
            pc+=len(out)-st
    return bytes(out),L

INV=dict(BEQ='BNE',BNE='BEQ',BCC='BCS',BCS='BCC',BMI='BPL',BPL='BMI')
def build(src,org,syms=None,dpn=()):
    """assemble, turning out-of-range branches into inverted branch + JMP"""
    n=0
    while 1:
        try: return assemble(src,org,syms,dpn)
        except Range as e:
            l=e.args[0]; o,t=l.split(); n+=1; L=src.split('\n')
            for i,x in enumerate(L):
                m=re.match(r'^(\w+:)?\s*(.*?)\s*(;.*)?$',x)
                if m and m[2]==l:
                    L[i]=(m[1] or '')+(f'\n JMP {t}' if o=='BRA' else f'\n {INV[o]} zz{n}\n JMP {t}\nzz{n}:'); n+=1
            src='\n'.join(L)
