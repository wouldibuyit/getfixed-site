import json, subprocess, sys, os
# usage: python3 assemble.py <episode-id> "<NAME LABEL, e.g. THE SHOWER GROUT, 34>" "<next character, e.g. The Switchboard>" <out.mp4> clip_a=8.0 clip_b=9.6
EP, LABEL, NEXT, OUT = sys.argv[1:5]
CUTS=[(a.split('=')[0], float(a.split('=')[1])) for a in sys.argv[5:]] or [('clip_a',8.0),('clip_b',9.6)]
os.makedirs('/tmp/hc_'+EP, exist_ok=True); os.chdir('/tmp/hc_'+EP)
from PIL import Image, ImageDraw, ImageFont

D=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','veo','out',EP))+'/'
FD=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','fonts'))+'/'
F=lambda w,s: ImageFont.truetype(FD+f'Archivo-{w}.ttf',s)
W,H=720,1280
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
def lower(path):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rectangle((0,120,470,176),fill=YEL); d.text((24,148),'HOUSE CONFESSIONS',font=F(900,32),fill=NAVY,anchor='lm')
    lw=int(d.textlength(LABEL,font=F(700,24)))+48; d.rectangle((0,176,max(400,lw),220),fill=(0,0,0,200)); d.text((24,198),LABEL,font=F(700,24),fill='white',anchor='lm')
    im.save(path)
def end(path):
    im=Image.new('RGB',(W,H),NAVY); d=ImageDraw.Draw(im)
    d.text((W/2,440),'NEXT WEEK',font=F(900,40),fill=YEL,anchor='mm')
    sz=64
    while d.textlength(NEXT,font=F(900,sz))>660: sz-=4
    d.text((W/2,530),NEXT,font=F(900,sz),fill='white',anchor='mm')
    d.text((W/2,605),'has something to say…',font=F(700,40),fill='white',anchor='mm')
    d.text((W/2,1080),'GET FIXED',font=F(900,40),fill='white',anchor='mm')
    d.text((W/2,1130),'Follow for more house drama',font=F(500,26),fill=(197,202,245),anchor='mm')
    im.save(path)
lower('lower.png'); end('end.png')
segs=[]
for c,cut in CUTS:
    words=json.load(open(D+c+'_words.json')); ov=[]
    for i,w in enumerate(words):
        p=f'{c}_{i}.png'; cap(w['text'],p)
        s=ts(w['start']); e=ts(w['end'])
        if i+1<len(words): e=max(e,ts(words[i+1]['start']))
        else: e=min(e+0.6,cut)
        ov.append((p,s,e))
    if c==CUTS[0][0]: ov.insert(0,('lower.png',0,3.2))
    inputs=['-i',D+c+'.mp4']; fc=''; last='[0:v]'
    for k,(p,s,e) in enumerate(ov):
        inputs+=['-i',p]; nxt=f'[v{k}]'; fc+=f"{last}[{k+1}:v]overlay=0:0:enable='between(t,{s:.2f},{e-0.05:.2f})'{nxt};"; last=nxt
    fc=fc.rstrip(';')
    out=f'seg_{c}.mp4'
    subprocess.run(['ffmpeg','-v','error','-y',*inputs,'-filter_complex',fc,'-map',last,'-map','0:a','-t',str(cut),'-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-r','24','-c:a','aac','-ar','48000','-ac','2',out],check=True)
    segs.append(out)
subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-t','2.8','-i','end.png','-f','lavfi','-t','2.8','-i','anullsrc=r=48000:cl=stereo','-vf','fade=in:0:8','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-r','24','-c:a','aac','seg_end.mp4'],check=True)
segs.append('seg_end.mp4')
open('list.txt','w').write(''.join(f"file '{s}'\n" for s in segs))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','list.txt','-c','copy',OUT],check=True)
print('ok')
