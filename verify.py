"""Journey to the West inside EarthBound: check it yourself. Plain Python 3.8+, nothing to install.

    python verify.py                                              the button list really contains the show (no ROM needed)
    python verify.py --rom EarthBound.sfc --snesbreaker PATH      plays every button from power-on, checks picture and sound

The second one leaves screenshots, show.wav and, if ffmpeg is installed, show.mp4 in out/.
"""
import argparse,hashlib,os,shutil,subprocess,sys
ROM='d67a8ef36ef616bc39306aa1b486e1bd3047815a'
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,'out'); SHOW=6411          # frames filmed after the last typed byte
SHOTS={300:'title',700:'gold light',1080:'magic',1700:'dragon king',2150:'book of the dead',2720:'war on heaven',3200:'great sage',3950:'five pillars',4350:'buddha',4590:'the palm',5000:'mountain',5700:'sunset',6100:'last words'}
WANT={300: '63b9c4e3f150211ba7059e5663ff952cf274b5a4',700: '63296bf53e801721c053ef921d4f6bc1374dbe86',1080: '504f1dfa98cbab23f53b58ed415353d1937e0f58',1700: '9e5bbfb78216493dde8c91566c8225908642f1e0',2150: '505cff663a8a0cabf1bc0320066c3530d52eae05',2720: '39bcddaaaa4f60654baa956e6bfb31f5f6752c5e',3200: '7a20456c386f19868050c04ef77bdfaed35ee778',3950: '297a405bf05f7f253e0cc8cb4c9534b8acbdc49c',4350: '9d9adb69b9a8a0b8383381b030f11cab475afbb6',4590: '37250740a7b9f1a766ecf7067d2d0d34b3bb460d',5000: '6093539e09966d57a4a167e02a6ce6467455b271',5700: '00d0cc13629fd104da0cb9f356f22341ce7740bb',6100: 'a8ce3688441a242d5377d59d2fba1a4926284de9','wav': 'c52f82a59017c2ea747f9cc668678658ef6080c7'}   # frame -> SHA-1 of the screenshot, 'wav' -> SHA-1 of the sound
sha=lambda p:hashlib.sha1(open(p,'rb').read()).hexdigest()
path=lambda *a:os.path.join(HERE,*a)
def pads():
    out=[]
    for l in open(path('inputs','journey.txt')):
        a,b,n=l.split(); out+=[(int(a,16),int(b,16))]*int(n)
    return out
def check_inputs(P):
    """The typed bytes: 3 per frame. Pad 1 high byte, pad 2 high byte, then half a byte from each low byte."""
    b=b''.join(bytes((a>>8,c>>8,(a&0xF0)|(c&0xF0)>>4)) for a,c in P)
    prog=open(path('payload','program.bin'),'rb').read(); stream=open(path('payload','stream.bin'),'rb').read(); ok=True
    i=b.find(prog)
    while i>=0 and i%3: i=b.find(prog,i+1)
    if i<0: print('program.bin NOT FOUND in the button list'); return False
    print(f'program.bin: {len(prog):,} bytes, typed in frames {i//3:,} to {(i+len(prog))//3:,}')
    f=(i+len(prog))//3; mark=bytes((0xA5,0x5A,0xC0|0x3))
    while f<len(P) and b[f*3:f*3+3]!=mark: f+=1
    start=f; twice=0
    for k in range(0,len(stream),3):                      # the game misses a frame now and then; that one is sent again
        if b[f*3:f*3+3]!=stream[k:k+3]: print('stream.bin differs at byte',k); return False
        f+=1
        while b[f*3:f*3+3]==stream[k:k+3] and stream[k+3:k+6]!=stream[k:k+3] and f<len(P): f+=1; twice+=1
    print(f'stream.bin: {len(stream):,} bytes, typed in frames {start:,} to {f:,} ({twice} frame sent twice)')
    if f!=len(P): print('there are buttons after the last byte'); return False
    print(f'INPUTS OK: all {len(prog)+len(stream):,} bytes of the show are button presses. Nothing is pressed after the last one.'); return ok
def run(exe,*a):
    r=subprocess.run([exe,'run',*map(str,a)])
    if r.returncode: sys.exit('SNESBreaker stopped with an error')
def play(P,rom,exe,show_only=False):
    if sha(rom)!=ROM: sys.exit(f'Wrong ROM. It must be the US version without a header, SHA-1 {ROM}')
    rom,exe=os.path.abspath(rom),os.path.abspath(exe); os.makedirs(OUT,exist_ok=True); o=lambda n:os.path.join(OUT,n); typed=o('typed.state')
    if not show_only:
        with open(o('journey.sbm'),'w',newline='\n') as f: f.write('snesbreaker movie 1\n'); f.writelines(f'{a:04X} {b:04X}\n' for a,b in P)
        if os.path.exists(typed): os.remove(typed)
        print(f'Playing {len(P):,} frames from power-on (89 minutes of game). Nothing is printed until it ends.',flush=True)
        run(exe,rom,'--movie',o('journey.sbm'),'--frames',len(P),'--save-state',typed)
    print('Everything is typed. Now the show, with no buttons pressed.',flush=True)
    ff=shutil.which('ffmpeg'); a=[rom,'--load-state',typed,'--frames',SHOW,'--png',o('shot.png'),'--wav',o('show.wav')]
    for n in SHOTS: a+=['--shot',n]
    if ff: a+=['--raw',o('show.rgb')]
    run(exe,*a); ok=True; got={}
    for n,name in SHOTS.items():
        p=o(f'{name}.png'); os.replace(o(f'shot.png.{n}.png'),p); got[n]=sha(p); good=got[n]==WANT.get(n); ok&=good; print(f'  picture {name:18} {"same" if good else "DIFFERENT"}')
    os.remove(o('shot.png')); got['wav']=sha(o('show.wav')); good=got['wav']==WANT.get('wav'); ok&=good; print(f'  sound {"":20} {"same" if good else "DIFFERENT"}')
    if ff:
        subprocess.run([ff,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','256x224','-r','39375000/655171','-i',o('show.rgb'),'-i',o('show.wav'),'-vf','scale=1024:896:flags=neighbor','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-shortest',o('show.mp4')]); os.remove(o('show.rgb')); print('  watch it: out/show.mp4')
    print('SHOW OK: the same pictures and sound as our run, from power-on with buttons only.' if ok else 'FAILED: it does not match our run. See Limits in the README.'); return ok,got
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('--rom'); ap.add_argument('--snesbreaker',help='the snesbreaker program'); A=ap.parse_args()
    if bool(A.rom)!=bool(A.snesbreaker): ap.error('--rom and --snesbreaker go together')
    P=pads(); ok=check_inputs(P)
    if ok and A.rom: ok=play(P,A.rom,A.snesbreaker)[0]
    sys.exit(0 if ok else 1)
