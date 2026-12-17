import cairocffi as cairo, math, subprocess, numpy as np, wave, os
from collections import namedtuple
W,H,FPS=1080,1920,30
BLUE=(0x1F/255,0x2F/255,0xC9/255); NAVY=(0x0E/255,0x16/255,0x60/255); YEL=(1,0xD2/255,0x3F/255)
WHITE=(1,1,1); GREEN=(0x1C/255,0x6B/255,0x33/255); SOFT=(0xEE/255,0xF0/255,0xFD/255); RED=(0xD9/255,0x2D/255,0x20/255)
TE=namedtuple('TE','x_bearing y_bearing width height x_advance y_advance')
def clamp(x,a=0,b=1): return max(a,min(b,x))
def eo(x): x=clamp(x); return 1-(1-x)**3
def back(x,s=1.9): x=clamp(x); x-=1; return x*x*((s+1)*x+s)+1
def font(c,size,face="Archivo Black"): c.select_font_face(face); c.set_font_size(size)
def ext(c,s): return TE(*c.text_extents(s))
def rr(c,x,y,w,h,r):
    c.new_sub_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def wrap(c,s,size,face,maxw):
    font(c,size,face); out=[]; cur=''
    for w in s.split(' '):
        t=(cur+' '+w).strip()
        if ext(c,t).x_advance>maxw and cur: out.append(cur); cur=w
        else: cur=t
    out.append(cur); return out
def text(c,s,x,y,size,col,face="Archivo Black",anchor="c",alpha=1):
    font(c,size,face); e=ext(c,s)
    xx = x-e.x_advance/2 if anchor=="c" else (x if anchor=="l" else x-e.x_advance)
    c.set_source_rgba(*col,alpha); c.move_to(xx,y); c.show_text(s); return e.x_advance
def logo(c,y=150,dark=False):
    font(c,56); a=ext(c,"GET "); b=ext(c,"FIXED"); x0=W/2-(a.x_advance+b.x_advance)/2
    c.set_source_rgb(*(NAVY if dark else WHITE)); c.move_to(x0,y); c.show_text("GET ")
    c.set_source_rgb(*(BLUE if dark else YEL)); c.move_to(x0+a.x_advance,y); c.show_text("FIXED")
def headline(c,lines,y,size,t,t0=0,cols=None,shadow=None,lh=0.98):
    """lines: list of str; cols: list of colours. Each line pops in with a stagger."""
    cols=cols or [WHITE]*len(lines)
    font(c,size); mw=max(ext(c,l).x_advance for l in lines)
    if mw>920: size=size*920/mw
    for i,l in enumerate(lines):
        k=back((t-t0-i*0.09)/0.35)
        if k<0.01: continue
        c.save(); c.translate(W/2,y+i*size*lh); c.scale(k,k)
        if shadow: text(c,l,7,8,size,shadow)
        text(c,l,0,0,size,cols[i]); c.restore()
def para(c,s,y,size,col,t,t0=0,face="Archivo Medium",maxw=860,lh=1.3,anchor="c",x=None):
    ls=wrap(c,s,size,face,maxw); a=eo((t-t0)/0.35)
    for i,l in enumerate(ls):
        text(c,l,(x if x is not None else W/2),y+i*size*lh+(1-a)*30,size,col,face,anchor,alpha=a)
    return y+len(ls)*size*lh
def card(c,x,y,w,h,col,t,t0,r=30):
    k=eo((t-t0)/0.3)
    if k<=0: return 0
    c.save(); c.translate(0,(1-k)*80); c.push_group(); c.set_source_rgb(*col); rr(c,x,y,w,h,r); c.fill(); return k
def card_end(c,k): c.pop_group_to_source(); c.paint_with_alpha(k); c.restore()
def tick(c,x,y,s,col):
    c.set_source_rgb(*col); c.set_line_width(s*0.22); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(x-s*0.4,y); c.line_to(x-s*0.1,y+s*0.3); c.line_to(x+s*0.45,y-s*0.35); c.stroke()
def cross(c,x,y,s,col):
    c.set_source_rgb(*col); c.set_line_width(s*0.22); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x-s*0.35,y-s*0.35); c.line_to(x+s*0.35,y+s*0.35); c.move_to(x+s*0.35,y-s*0.35); c.line_to(x-s*0.35,y+s*0.35); c.stroke()
_LOGO=None
def brand_logo():
    global _LOGO
    if _LOGO is None: _LOGO=cairo.ImageSurface.create_from_png(os.path.join(os.path.dirname(os.path.abspath(__file__)),'brand','getfixed-logo.png'))
    return _LOGO
def endcard(c,t,line1="FIND IT. SNAP IT.",line2="GET FIXED.",sub="getfixed.com.au"):
    c.set_source_rgb(*NAVY); c.paint()
    # official logo (Jayden, 17 Dec 2026): _studio/brand/getfixed-logo.png, stacked GET / FIXED. with a drop
    k=max(0.01,back(t/0.4)); logo=brand_logo(); lw=680/logo.get_width()
    c.save(); c.translate(W/2,600); c.scale(k*lw,k*lw); c.set_source_surface(logo,-logo.get_width()/2,-logo.get_height()/2); c.paint(); c.restore()
    font(c,64); fs=min(64,64*900/max(ext(c,line1).x_advance,ext(c,line2).x_advance))
    if t>0.3: text(c,line1,W/2,920,fs,WHITE)
    if t>0.45: text(c,line2,W/2,1000,fs,YEL)
    if t>0.7:
        c.set_source_rgb(*YEL); rr(c,W/2-330,1120,660,120,60); c.fill(); text(c,sub,W/2,1200,58,NAVY)
    if t>0.9: text(c,"Free. No sign-up.",W/2,1330,46,SOFT,"Archivo Medium")
def render(scenes,out,wipes=True,voice=None):
    """scenes: list of (duration, fn, bgcolour). fn(c,t) draws the whole frame."""
    starts=[]; T=0
    for d,f,bg in scenes: starts.append(T); T+=d
    tmp=out.replace('.mp4','_v.tmp.mp4')
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p",tmp],stdin=subprocess.PIPE)
    n=int(round(T*FPS))
    for i in range(n): p.stdin.write(bytes(frame(scenes,starts,i/FPS,wipes).get_data()))
    p.stdin.close(); p.wait(); assert p.returncode==0
    snd=out.replace('.mp4','.wav'); sound(T,starts,snd,voice)
    fin=out.replace('.mp4','.tmp.mp4')
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",tmp,"-i",snd,"-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","160k","-shortest",fin],check=True)
    os.replace(fin,out); os.remove(tmp); os.remove(snd); return T
def frame(scenes,starts,t,wipes=True):
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); c=cairo.Context(s)
    for i,(d,f,bg) in enumerate(scenes):
        if starts[i]<=t<starts[i]+d or i==len(scenes)-1:
            c.set_source_rgb(*bg); c.paint(); f(c,t-starts[i]); break
    if wipes:
        for i in range(1,len(scenes)):
            dd=t-starts[i]
            if -0.12<dd<0:
                p=(dd+0.12)/0.12; c.set_source_rgb(*scenes[i][2]); c.rectangle(0,H*(1-p),W,H*p); c.fill()
    return s
def still(scenes,t,path):
    starts=[]; T=0
    for d,f,bg in scenes: starts.append(T); T+=d
    frame(scenes,starts,t).write_to_png(path)
def load_audio(p,SR=44100):
    r=subprocess.run(["ffmpeg","-loglevel","error","-i",p,"-f","s16le","-ac","1","-ar",str(SR),"-"],capture_output=True,check=True)
    return np.frombuffer(r.stdout,dtype=np.int16).astype(np.float64)/32768
def fit(scenes,vdurs,pad=0.7):
    # stretch each scene so its voice line fits
    return [(max(d,(vdurs.get(i,0)+pad) if vdurs.get(i) else d),f,bg) for i,(d,f,bg) in enumerate(scenes)]
def sound(D,starts,path,voice=None):
    SR=44100; n=int(SR*D)+1; out=np.zeros(n); rng=np.random.default_rng(3)
    def add(sig,at,v):
        i=int(at*SR); j=min(n,i+len(sig)); 
        if i<n: out[i:j]+=sig[:j-i]*v
    def env(L,att,dec): t=np.arange(int(L*SR))/SR; return np.minimum(1,t/att)*np.exp(-t*dec),t
    e,t=env(0.35,0.002,9); kick=np.sin(2*np.pi*np.cumsum(50+90*np.exp(-t*30))/SR)*e
    e,t=env(0.18,0.002,22); pop=np.sin(2*np.pi*np.cumsum(900*np.exp(-t*12)+250)/SR)*e
    for k in np.arange(0,D-0.3,0.5): add(kick,k,0.5)
    for k in np.arange(0.25,D-0.3,0.5):
        e,t=env(0.04,0.001,90); add(rng.normal(0,1,len(t))*e,k,0.07)
    for s in starts: add(pop,s+0.05,0.7)
    e,t=env(0.9,0.004,4)
    for j,f in enumerate((523.25,659.25,783.99)): add((np.sin(2*np.pi*f*t)+0.4*np.sin(4*np.pi*f*t))*e,starts[-1]+0.3+j*0.18,0.22)
    out[-int(0.3*SR):]*=np.linspace(1,0,int(0.3*SR)); out=out/np.max(np.abs(out))*0.85
    if voice:
        vt=np.zeros(n)
        for i,p in voice.items():
            v=load_audio(p); a=int((starts[i]+0.15)*SR); b=min(n,a+len(v)); vt[a:b]+=v[:b-a]
        vt=vt/(np.max(np.abs(vt))+1e-9)*0.95
        env=np.convolve((np.abs(vt)>0.02).astype(float),np.ones(int(0.25*SR))/(0.25*SR),'same')
        duck=1-0.7*np.clip(env*3,0,1)
        out=out*0.55*duck+vt; out=out/np.max(np.abs(out))*0.95
    w=wave.open(path,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
