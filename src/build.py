"""Rebuilds the typed-in program from the paintings, voices, music and code here, and compares it with payload/.

    python src/build.py        (needs numpy, Pillow and the Windows fonts Consolas Bold, SimSun and Microsoft YaHei Bold)
"""
import hashlib,os,sys
import showj
prog,stream,info=showj.build(); P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','payload'); ok=True
for name,b in (('program.bin',prog),('stream.bin',stream)):
    same=b==open(os.path.join(P,name),'rb').read(); ok&=same; print(name,len(b),'bytes,',hashlib.sha1(b).hexdigest(),'SAME' if same else 'DIFFERENT')
sys.exit(0 if ok else 1)
