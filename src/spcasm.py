"""small SPC700 assembler (only what the driver uses). dest,src order like the manual"""
import re
T={}
def a(p,o): T[p]=o
for l in '''mov a,#i=E8|mov a,d=E4|mov a,d+x=F4|mov a,!w=E5|mov a,!w+x=F5|mov a,!w+y=F6|mov a,[d]+y=F7|mov a,(x)=E6|mov a,x=7D|mov a,y=DD|mov x,a=5D|mov y,a=FD|mov x,#i=CD|mov y,#i=8D|mov x,d=F8|mov y,d=EB|mov d,a=C4|mov d,x=D8|mov d,y=CB|mov d+x,a=D4|mov !w,a=C5|mov !w+x,a=D5|mov !w+y,a=D6|mov [d]+y,a=D7|mov d,#i=8F|mov d,d=FA|mov sp,x=BD
movw ya,d=BA|movw d,ya=DA|addw ya,d=7A|incw d=3A|mul ya=CF|clrc=60|setc=80|clrp=20|di=C0|adc a,#i=88|adc a,d=84|adc a,!w+x=95|adc a,!w+y=96|sbc a,#i=A8|sbc a,d=A4|cmp a,#i=68|cmp a,d=64|cmp x,#i=C8|cmp y,#i=AD|cmp d,#i=78|cmp a,d+x=74|cmp a,(x)=66|adc a,d+x=94|or a,d+x=14|and a,d+x=34|sbc a,d+x=B4|inc d+x=BB|dec d+x=9B|mov y,d+x=FB|mov d+x,y=DB|and a,#i=28|and a,d=24|or a,#i=08|or a,d=04|eor a,#i=48|eor a,d=44|adc a,!w=85
inc a=BC|dec a=9C|inc x=3D|dec x=1D|inc y=FC|dec y=DC|inc d=AB|dec d=8B|asl a=1C|lsr a=5C|rol a=3C|ror a=7C|lsr d=4B|ror d=6B|asl d=0B|rol d=2B|xcn a=9F
bra r=2F|beq r=F0|bne r=D0|bcc r=90|bcs r=B0|bpl r=10|bmi r=30|jmp !w=5F|call !w=3F|ret=6F|push a=2D|pop a=AE|push x=4D|pop x=CE|push y=6D|pop y=EE|nop=00|dbnz d,r=6E|dbnz y,r=FE|or d,#i=18|and d,#i=38'''.replace('\n','|').split('|'): p,o=l.rsplit('=',1); a(p,int(o,16))
def assemble(src,org,syms=None):
    L=dict(syms or {}); 
    for ps in(0,1):
        out=bytearray()
        def ev(t):
            t=re.sub(r'\$([0-9A-Fa-f]+)',lambda m:str(int(m[1],16)),t.strip()); hl=None
            if t[0] in '<>': hl=t[0]; t=t[1:]
            t=re.sub(r'(?<![\w])([A-Za-z_]\w*)',lambda m:str(L[m[1]] if m[1] in L else (org if ps==0 else L[m[1]])),t); v=eval(t); return v&255 if hl=='<' else v>>8&255 if hl=='>' else v
        for l in src.split('\n'):
            l=l.split(';')[0].rstrip(); m=re.match(r'^(\w+):\s*(.*)$',l)
            if m: L[m[1]]=org+len(out); l=m[2]
            l=l.strip()
            if not l: continue
            op,_,ar=l.partition(' ')
            if op=='db': out+=bytes(ev(x)&255 for x in ar.split(',')); continue
            if op=='dw':
                for x in ar.split(','): out+=(ev(x)&65535).to_bytes(2,'little')
                continue
            P=[];V=[]
            for x in filter(None,ar.replace(' ','').split(',')):
                if x in('a','x','y','ya','sp','(x)'): P.append(x)
                elif x[0]=='#': P.append('#i'); V.append(('i',x[1:]))
                elif x[0]=='!':
                    m=re.match(r'!(.+?)(\+[xy])?$',x); P.append('!w'+(m[2] or '')); V.append(('w',m[1]))
                elif x[0]=='[': m=re.match(r'\[(.+)\]\+y$',x); P.append('[d]+y'); V.append(('d',m[1]))
                elif op in('bra','beq','bne','bcc','bcs','bpl','bmi') or (op=='dbnz' and P): P.append('r'); V.append(('r',x))
                else: m=re.match(r'(.+?)(\+x)?$',x); P.append('d'+(m[2] or '')); V.append(('d',m[1]))
            k=op+(' '+','.join(P) if P else ''); st=len(out); out.append(T[k])
            if [v[0] for v in V] in(['d','i'],['d','d']): V=V[::-1]
            for t,x in V:
                v=ev(x)
                if t=='w': out+=(v&65535).to_bytes(2,'little')
                elif t=='r':
                    d=v-(org+len(out)+1); assert ps==0 or -128<=d<128,l; out.append(d&255)
                else: assert ps==0 or 0<=v<256,l; out.append(v&255)
    return bytes(out),L
