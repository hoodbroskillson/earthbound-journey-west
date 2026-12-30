"""width check: follow the code (not the text) and compare the real M flag with what the assembler assumed"""
import re,engine
def lint(src):
    st=None; a16=True; prev_end=False; jumps={}; at={}; cur=True; lab=None; R={}
    lines=[l.split(';')[0].rstrip() for l in src.split('\n')]
    asm=[]; a=True
    for i,l in enumerate(lines):
        m=re.match(r'^(\w+):\s*(.*)$',l); L=None
        if m: L=m[1]; l=m[2]
        l=l.strip(); asm.append((i,L,l,a))
        if l=='.a16': a=True
        elif l=='.a8': a=False
        elif l[:3] in('REP','SEP') and int(l.split('$')[1],16)&0x20: a=l[:3]=='REP'
    pos={L:k for k,(i,L,l,a) in enumerate(asm) if L}; ENT={'dmav':True,'putc':True}; RET={'putc':False,'dmav':False}; bad=set()
    seen=set(); work=[(0,False)]+[(pos[x],False) for x in re.findall(r'\bop_\w+',src) if x in pos]
    while work:
        k,m=work.pop()
        while k<len(asm):
            if (k,m) in seen: break
            seen.add((k,m)); i,L,l,a=asm[k]; op=l.split(' ')[0] if l else ''
            if op in('LDA','CMP','ADC','SBC','AND','ORA','EOR','BIT') and '#' in l and a!=m: bad.add((i,l,'real M16' if m else 'real M8'))
            if op in('REP','SEP') and int(l.split('$')[1],16)&0x20: m=op=='REP'
            if op in('RTS','dw','db'): break
            t=l.split()[-1] if l else ''
            if op=='JSR' and t in pos:
                if m!=ENT.get(t,False): bad.add((i,l,'called with M16' if m else 'called with M8'))
                work.append((pos[t],m)); m=False
            elif op in('BRA','JMP') and t in pos: k=pos[t]; continue
            elif op[:1]=='B' and op!='BIT' and t in pos: work.append((pos[t],m))
            k+=1
    return sorted(bad)
if __name__=='__main__':
    s=engine.SRC
    for i,z,o in((1,'BRA gotw','BRA notw'),(2,'BRA gotn','BRA tryne'),(3,'BRA gotne','BRA lit'),(4,'BRA li0b','BRA li1b'),(5,'BRA skip8','BRA gr2')): s=s.replace(f'@B{i}',engine.BIT(i,z,o))
    s=s.replace('@SPAWN','')
    for b in lint(s): print(b)
