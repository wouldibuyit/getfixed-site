import json, subprocess, sys, os
# usage: python3 assemble.py <episode-id> "<NAME LABEL, e.g. THE SHOWER GROUT, 34>" "<next character, e.g. The Switchboard>" <out.mp4> clip_a=8.0 clip_b=9.6 ["clip_c=9.8@THE SHOWER GROUT, 34" ...]
# Any number of clips, in order. "=<cut seconds>", optionally "@<name label>" to show a name strip when another housemate appears.
# The first clip always gets the HOUSE CONFESSIONS + main LABEL strip. Ends with the "Need it fixed? Get Fixed" card + next-week tease.
EP, LABEL, NEXT, OUT = sys.argv[1:5]
HERE=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.abspath(OUT)
def parse(a):
    # clip=<end> or clip=<start>-<end>, optionally @LABEL
    c,rest=a.split('=',1); rng,_,lab=rest.partition('@')
    st,_,cut=rng.rpartition('-'); return (c,float(cut),lab,float(st or 0))
CUTS=[parse(a) for a in sys.argv[5:]] or [('clip_a',8.0,'',0.0),('clip_b',9.6,'',0.0)]
INTRO=os.environ.get('INTRO')
OPEN=os.environ.get('OPEN'); OPEN_S=2.0  # 2 s neon opener (intro.py --open) at the very start, with clip A's first words under it
T=0.3  # transition length  # path to the title-sequence mp4 (intro.py); goes right after the cold open
os.makedirs('/tmp/hc_'+EP, exist_ok=True); os.chdir('/tmp/hc_'+EP)
from PIL import Image, ImageDraw, ImageFont

D=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','veo','out',EP))+'/'
FD=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','fonts'))+'/'
F=lambda w,s: ImageFont.truetype(FD+f'Archivo-{w}.ttf',s)
W,H=720,1280
SERIES=os.environ.get('SERIES','THE REAL HOUSE BREAKS OF SYDNEY')
YEL=(255,210,63); NAVY=(14,22,96); BLUE=(31,47,201)
def ts(v):
    v=str(v); p=v.split(':')
    return float(p[0])*60+float(p[1]) if len(p)>1 else float(p[0])
def cap(text,path,hi=None):
    # karaoke captions: the word being said sits in a yellow pill (like the big storytelling accounts)
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); f=F(900,46)
    words=text.upper().split(); lines=[];ln=[]
    for k,w in enumerate(words):
        t=' '.join(x for _,x in ln+[(k,w)])
        if d.textlength(t,font=f)<=600 or not ln: ln.append((k,w))
        else: lines.append(ln); ln=[(k,w)]
    lines.append(ln); y=860; sp=d.textlength(' ',font=f)
    for l in lines:
        tw=sum(d.textlength(w,font=f) for _,w in l)+sp*(len(l)-1); x=W/2-tw/2
        for k,w in l:
            ww=d.textlength(w,font=f)
            if k==hi:
                d.rounded_rectangle((x-10,y-4,x+ww+10,y+54),radius=12,fill=YEL)
                d.text((x,y),w,font=f,fill=NAVY)
            else:
                d.text((x,y),w,font=f,fill='white',stroke_width=6,stroke_fill='black')
            x+=ww+sp
        y+=62
    im.save(path)
def question(text,path):
    # step 2 of the loop: the big question, on screen in the first seconds
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((W/2-170,262,W/2+170,300),radius=8,fill=(0,0,0,210))
    d.text((W/2,281),"TONIGHT'S BIG QUESTION",font=F(900,22),fill=YEL,anchor='mm')
    f=F(900,52); words=text.upper().split(); lines=[];ln=''
    for w in words:
        t=(ln+' '+w).strip()
        if d.textlength(t,font=f)<=640: ln=t
        else: lines.append(ln); ln=w
    lines.append(ln); y=316
    for l in lines:
        d.text((W/2,y),l,font=f,fill='white',anchor='ma',stroke_width=7,stroke_fill='black'); y+=60
    im.save(path)
def hook(text,path):
    # first-frame hook: big, readable with sound off, top third (never the bottom 200px)
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); f=F(900,60)
    words=text.upper().split(); lines=[];ln=''
    for w in words:
        t=(ln+' '+w).strip()
        if d.textlength(t,font=f)<=620: ln=t
        else: lines.append(ln); ln=w
    lines.append(ln); y0=170; lh=72
    bw=max(d.textlength(l,font=f) for l in lines)+56
    d.rounded_rectangle((W/2-bw/2,y0-18,W/2+bw/2,y0+lh*len(lines)+4),radius=22,fill=YEL)
    y=y0
    for l in lines:
        d.text((W/2,y),l,font=f,fill=NAVY,anchor='ma'); y+=lh
    im.save(path)
def lower(path,label=None):
    # one small tag, top-left: "BARRY · THE SWITCHBOARD" (from "BARRY THE SWITCHBOARD, 58")
    label=(label or LABEL).split(',')[0]; name,_,role=label.partition(' THE ')
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); f1=F(900,30); f2=F(700,24)
    w1=d.textlength(name,font=f1); w2=d.textlength('THE '+role,font=f2) if role else 0
    d.rounded_rectangle((32,150,32+w1+(w2+22 if role else 0)+36,204),radius=27,fill=(0,0,0,190))
    d.text((50,177),name,font=f1,fill=YEL,anchor='lm')
    if role: d.text((50+w1+16,178),'THE '+role,font=f2,fill='white',anchor='lm')
    im.save(path)
def end(path):
    # Get Fixed-branded end card (real site wordmark), see endcard.py. NEXT_IMG = next character's sheet, if made.
    import importlib.util
    spec=importlib.util.spec_from_file_location('endcard',os.path.join(HERE,'endcard.py')); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    m.render(os.path.abspath(path),NEXT,os.environ.get('NEXT_IMG'))
lower('lower.png'); end('end.png')
segs=[]
for c,cut,lab,st in CUTS:
    words=json.load(open(D+c+'_words.json')); ov=[]
    for i,w in enumerate(words):
        s=ts(w['start']); e_said=ts(w['end'])
        if i+1<len(words): e=max(e_said,ts(words[i+1]['start']))
        else: e=min(e_said+0.6,cut)
        ws=w['text'].split(); tot=sum(len(x)+1 for x in ws); t0=s
        for k,x in enumerate(ws):
            t1=t0+(e_said-s)*(len(x)+1)/tot
            if k==len(ws)-1: t1=e
            p=f'{c}_{i}_{k}.png'; cap(w['text'],p,k); ov.append((p,t0,t1)); t0=t1
    if c==CUTS[0][0]:
        if OPEN: st=st+OPEN_S  # the opener carries this clip's first seconds of audio
        hs=float(os.environ.get('HOOK_S','2.6')) if os.environ.get('HOOK') else 0
        ov.insert(0,('lower.png',st+hs,st+hs+2.4))
        if os.environ.get('HOOK'): hook(os.environ['HOOK'],'hook.png'); ov.insert(1,('hook.png',st,st+float(os.environ.get('HOOK_S','2.6'))))
        if os.environ.get('QUESTION'): question(os.environ['QUESTION'],'question.png'); ov.insert(1,('question.png',st,st+3.4))
    elif lab: lower(f'lower_{c}.png',lab); ov.insert(0,(f'lower_{c}.png',st,st+2.6))
    inputs=['-i',D+c+'.mp4']; fc=''; last='[0:v]'
    for k,(p,s,e) in enumerate(ov):
        inputs+=['-i',p]; nxt=f'[v{k}]'; fc+=f"{last}[{k+1}:v]overlay=0:0:enable='between(t,{s:.2f},{e-0.02:.2f})'{nxt};"; last=nxt
    fc=fc.rstrip(';')
    out=f'seg_{c}.mp4'
    subprocess.run(['ffmpeg','-v','error','-y',*inputs,'-filter_complex',fc,'-map',last,'-map','0:a','-ss',str(st),'-t',str(cut-st),'-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-r','24','-c:a','aac','-ar','48000','-ac','2',out],check=True)
    segs.append(out)
    if INTRO and c==CUTS[0][0]: segs.append(os.path.abspath(INTRO))
if OPEN:
    c0,_,_,st0=CUTS[0]
    subprocess.run(['ffmpeg','-v','error','-y','-i',os.path.abspath(OPEN),'-i',D+c0+'.mp4','-filter_complex',
        f'[1:a]atrim=start={st0}:end={st0+OPEN_S},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo[v1];[0:a]aresample=48000,aformat=channel_layouts=stereo[o];[o][v1]amix=inputs=2:normalize=0[a]',
        '-map','0:v','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-r','24','-c:a','aac','-ar','48000','-ac','2','-t',str(OPEN_S),'seg_open.mp4'],check=True)
    segs.insert(0,'seg_open.mp4')
subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-t',os.environ.get('END_S','2.8'),'-i','end.png','-f','lavfi','-t',os.environ.get('END_S','2.8'),'-i','anullsrc=r=48000:cl=stereo','-vf','fade=in:0:8','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-r','24','-c:a','aac','seg_end.mp4'],check=True)
segs.append('seg_end.mp4')
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
# smooth joins: whip-slide between scenes (with a whoosh), quick fade into the first scene and the end card
n=len(segs); ds=[dur(x) for x in segs]
kinds=['fade' if (k==0 and OPEN) or k==n-2 else ('slideleft' if k%2==0 else 'slideright') for k in range(n-1)]
inp=[]; [inp.extend(['-i',x]) for x in segs]
fc=''; lv='[0:v]'; la='[0:a]'; off=0; whoosh=[]
for k in range(1,n):
    off+=ds[k-1]-T
    fc+=f"{lv}[{k}:v]xfade=transition={kinds[k-1]}:duration={T}:offset={off:.3f}[v{k}];{la}[{k}:a]acrossfade=d={T}[a{k}];"
    lv=f'[v{k}]'; la=f'[a{k}]'
    if kinds[k-1].startswith('slide'): whoosh.append(off)
for m,o in enumerate(whoosh):
    fc+=f"anoisesrc=d=0.4:c=pink:a=0.5,highpass=f=500,lowpass=f=5000,afade=t=in:d=0.18,afade=t=out:st=0.18:d=0.22,volume=0.5,aformat=channel_layouts=stereo,adelay={int((o-0.05)*1000)}|{int((o-0.05)*1000)}[w{m}];"
if whoosh: fc+=la+''.join(f'[w{m}]' for m in range(len(whoosh)))+f'amix=inputs={len(whoosh)+1}:normalize=0[aout];'; la='[aout]'
subprocess.run(['ffmpeg','-v','error','-y',*inp,'-filter_complex',fc.rstrip(';'),'-map',lv,'-map',la,'-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-r','24','-c:a','aac','-ar','48000','-ac','2',OUT],check=True)
print('ok')
