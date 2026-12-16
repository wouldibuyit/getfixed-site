import json, subprocess, sys, os
# usage: python3 assemble.py <episode-id> "<NAME LABEL, e.g. THE SHOWER GROUT, 34>" "<next character, e.g. The Switchboard>" <out.mp4> clip_a=8.0 clip_b=9.6 ["clip_c=9.8@THE SHOWER GROUT, 34" ...]
# Any number of clips, in order. "=<cut seconds>", optionally "@<name label>" to show a name strip when another housemate appears.
# The first clip always gets the HOUSE CONFESSIONS + main LABEL strip. Ends with the "Need it fixed? Get Fixed" card + next-week tease.
EP, LABEL, NEXT, OUT = sys.argv[1:5]
def parse(a):
    # clip=<end> or clip=<start>-<end>, optionally @LABEL
    c,rest=a.split('=',1); rng,_,lab=rest.partition('@')
    st,_,cut=rng.rpartition('-'); return (c,float(cut),lab,float(st or 0))
CUTS=[parse(a) for a in sys.argv[5:]] or [('clip_a',8.0,'',0.0),('clip_b',9.6,'',0.0)]
INTRO=os.environ.get('INTRO')  # path to the title-sequence mp4 (intro.py); goes right after the cold open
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
def cap(text,path):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); f=F(900,46)
    words=text.upper().split(); lines=[];ln=''
    for w in words:
        t=(ln+' '+w).strip()
        if d.textlength(t,font=f)<=600: ln=t
        else: lines.append(ln); ln=w
    lines.append(ln); y=860
    for l in lines:
        d.text((W/2,y),l,font=f,fill='white',anchor='ma',stroke_width=6,stroke_fill='black'); y+=56
    im.save(path)
def lower(path,label=None):
    label=label or LABEL
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    sw=int(d.textlength(SERIES,font=F(900,30)))+48
    d.rectangle((0,120,sw,176),fill=YEL); d.text((24,148),SERIES,font=F(900,30),fill=NAVY,anchor='lm')
    lw=int(d.textlength(label,font=F(700,24)))+48; d.rectangle((0,176,max(400,lw),220),fill=(0,0,0,200)); d.text((24,198),label,font=F(700,24),fill='white',anchor='lm')
    im.save(path)
def end(path):
    im=Image.new('RGB',(W,H),NAVY); d=ImageDraw.Draw(im)
    d.text((W/2,420),'Need it fixed?',font=F(900,64),fill='white',anchor='mm')
    d.rectangle((W/2-230,480,W/2+230,580),fill=YEL)
    d.text((W/2,530),'GET FIXED',font=F(900,64),fill=NAVY,anchor='mm')
    d.text((W/2,630),'getfixed.com.au',font=F(700,36),fill='white',anchor='mm')
    d.text((W/2,980),'NEXT WEEK',font=F(900,30),fill=YEL,anchor='mm')
    sz=48
    while d.textlength(NEXT,font=F(900,sz))>660: sz-=4
    d.text((W/2,1040),NEXT,font=F(900,sz),fill='white',anchor='mm')
    d.text((W/2,1095),'has something to say…',font=F(500,28),fill=(197,202,245),anchor='mm')
    im.save(path)
lower('lower.png'); end('end.png')
segs=[]
for c,cut,lab,st in CUTS:
    words=json.load(open(D+c+'_words.json')); ov=[]
    for i,w in enumerate(words):
        p=f'{c}_{i}.png'; cap(w['text'],p)
        s=ts(w['start']); e=ts(w['end'])
        if i+1<len(words): e=max(e,ts(words[i+1]['start']))
        else: e=min(e+0.6,cut)
        ov.append((p,s,e))
    if c==CUTS[0][0]: ov.insert(0,('lower.png',0,3.2))
    elif lab: lower(f'lower_{c}.png',lab); ov.insert(0,(f'lower_{c}.png',0,2.6))
    inputs=['-i',D+c+'.mp4']; fc=''; last='[0:v]'
    for k,(p,s,e) in enumerate(ov):
        inputs+=['-i',p]; nxt=f'[v{k}]'; fc+=f"{last}[{k+1}:v]overlay=0:0:enable='between(t,{s:.2f},{e-0.05:.2f})'{nxt};"; last=nxt
    fc=fc.rstrip(';')
    out=f'seg_{c}.mp4'
    subprocess.run(['ffmpeg','-v','error','-y',*inputs,'-filter_complex',fc,'-map',last,'-map','0:a','-ss',str(st),'-t',str(cut-st),'-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-r','24','-c:a','aac','-ar','48000','-ac','2',out],check=True)
    segs.append(out)
    if INTRO and c==CUTS[0][0]: segs.append(os.path.abspath(INTRO))
subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-t',os.environ.get('END_S','2.8'),'-i','end.png','-f','lavfi','-t',os.environ.get('END_S','2.8'),'-i','anullsrc=r=48000:cl=stereo','-vf','fade=in:0:8','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-r','24','-c:a','aac','seg_end.mp4'],check=True)
segs.append('seg_end.mp4')
open('list.txt','w').write(''.join(f"file '{s}'\n" for s in segs))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','list.txt','-c','copy',OUT],check=True)
print('ok')
