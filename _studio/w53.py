# Week of 28 Dec 2026 reels. Quality upgrades over w2: a new "shot" every ~1.2 s (camera cuts and push-ins),
# word-by-word captions for sound-off viewers, sound effects on every beat, payoff in the first second.
#   python3 w53.py stills A B C D     -> st_w53_X.png contact sheets
#   python3 w53.py render A B C D     -> voiced/<name>.mp4
import sys, math, random, subprocess, os, json, wave, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import *
import drip as D
from drip import drip, bill, LBLUE, GREY, DGREY, BROWN, MONEY
from w2 import verdict, pricecard
HERE=os.path.dirname(os.path.abspath(__file__)); V=os.path.join(HERE,'voice','out')
ORANGE=(1.0,0.55,0.15); HOT=(0.93,0.33,0.18); LEAF=(0.18,0.55,0.22); DLEAF=(0.1,0.38,0.15); SKY=(0.55,0.8,1.0)
def talk(on): D.MUTE = not on
_drip=drip
def drip(c,x,y,s,T,**kw):
    """Keep Drip out of the caption band (y 1385-1505)."""
    if y+90*s>1385 and y-330*s<1505: y=1510+330*s
    _drip(c,x,y,s,T,**kw)
def shades(c,x,y,s):
    c.set_source_rgb(0.05,0.05,0.1)
    for ex in (-55,55): rr(c,x+(ex-48)*s,y-125*s,96*s,52*s,16*s); c.fill()
    c.set_line_width(10*s); c.move_to(x-8*s,y-108*s); c.line_to(x+8*s,y-108*s); c.stroke()

# ---------------- helpers ----------------
def grad(c,top,bot):
    g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,*top); g.add_color_stop_rgb(1,*bot); c.set_source(g); c.paint()
def vignette(c,a=0.35):
    g=cairo.RadialGradient(W/2,H*0.45,300,W/2,H*0.45,1250); g.add_color_stop_rgba(0,0,0,0,0); g.add_color_stop_rgba(1,0,0,0,a); c.set_source(g); c.paint()
def rays(c,x,y,t,col=(1,1,1),a=0.18,n=16):
    c.save(); c.translate(x,y); c.rotate(t*0.35)
    for i in range(n):
        c.new_path(); c.set_source_rgba(*col,a); c.move_to(0,0); c.arc(0,0,1600,i*2*math.pi/n,i*2*math.pi/n+0.11); c.close_path(); c.fill()
    c.restore()
def pop_text(c,s,x,y,size,col,t,t0=0,shadow=NAVY,rot=0):
    k=back((t-t0)/0.3)
    if k<0.01: return
    font(c,size); w=ext(c,s).x_advance
    if w>940: size=size*940/w
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(k,k)
    if shadow: text(c,s,6,7,size,shadow)
    text(c,s,0,0,size,col); c.restore()
def tag(c,s,x,y,t,t0=0,col=YEL,fg=NAVY,size=44):
    k=eo((t-t0)/0.25)
    if k<=0: return
    font(c,size); w=ext(c,s).x_advance+60
    c.save(); c.translate(x,y); c.scale(k,k); c.set_source_rgb(*col); rr(c,-w/2,-size*0.95,w,size*1.45,size*0.7); c.fill(); text(c,s,0,0,size,fg); c.restore()
def strip(c,label,price,t,t0=0,y=1180):
    """The yellow Get Fixed price strip (brand rule: in every video)."""
    k=eo((t-t0)/0.3)
    if k<=0: return
    c.save(); c.translate(-(1-k)*W,0)
    c.set_source_rgb(*YEL); c.rectangle(0,y,W,130); c.fill(); c.set_source_rgb(*NAVY); c.rectangle(0,y,22,130); c.fill()
    text(c,label,60,y+56,34,NAVY,"Archivo Medium","l"); text(c,price,60,y+112,54,NAVY,"Archivo Black","l")
    lg=brand_logo(); s=150/lg.get_width(); c.save(); c.translate(W-190,y+12); c.scale(s,s); c.set_source_surface(lg,0,0)
    c.paint_with_alpha(1); c.restore(); c.restore()
def pricetag(c,x,y,s,t,t0,price,rot=0,col=YEL):
    k=max(0.01,back((t-t0)/0.4)); c.save(); c.translate(x,y); c.rotate(rot+math.sin(t*2.5)*0.04); c.scale(k*s,k*s)
    c.new_path(); c.move_to(-330,-130); c.line_to(250,-130); c.line_to(350,0); c.line_to(250,130); c.line_to(-330,130); c.close_path()
    c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*NAVY); c.set_line_width(10); c.stroke()
    c.new_path(); c.set_source_rgb(*BLUE); c.arc(290,0,20,0,2*math.pi); c.fill()
    font(c,92); fs=min(92,92*520/ext(c,price).x_advance); text(c,price,-40,fs*0.36,fs,NAVY); c.restore()
def sweat(c,x,y,t,n=3):
    for i in range(n):
        ph=(t*1.6+i/n)%1; c.new_path(); c.set_source_rgba(0.75,0.9,1,1-ph)
        xx=x+(i-1)*120; yy=y+ph*160; c.move_to(xx,yy-26); c.curve_to(xx+16,yy,xx+14,yy+18,xx,yy+18); c.curve_to(xx-14,yy+18,xx-16,yy,xx,yy-26); c.fill()
def confetti(c,t,n=50,seed=2):
    rnd=random.Random(seed)
    for i in range(n):
        x=rnd.random()*W; sp=0.5+rnd.random(); y=((t*320*sp+rnd.random()*H)%H)
        c.save(); c.translate(x,y); c.rotate(t*3*sp+i); c.set_source_rgb(*[YEL,WHITE,LBLUE,MONEY][i%4]); c.rectangle(-9,-5,18,10); c.fill(); c.restore()
def flash(c,t,t0,dur=0.18):
    f=1-clamp(abs(t-t0)/dur)
    if f>0: c.set_source_rgba(1,1,1,f*0.9); c.paint()

# ---------------- props ----------------
def aircon(c,x,y,s,t,flap=0.5,cover=0.0,filt_out=0.0,dirty=1.0):
    c.save(); c.translate(x,y); c.scale(s,s)
    c.set_source_rgba(0,0,0,0.18); rr(c,-380,-90,780,230,60); c.fill()
    g=cairo.LinearGradient(0,-120,0,120); g.add_color_stop_rgb(0,1,1,1); g.add_color_stop_rgb(1,0.86,0.88,0.93)
    c.set_source(g); rr(c,-400,-120,800,230,60); c.fill_preserve(); c.set_source_rgb(*NAVY); c.set_line_width(8); c.stroke()
    if filt_out>0:  # filter slides down out of the unit
        fy=-40+filt_out*300; c.set_source_rgb(*(0.55+0.4*(1-dirty),)*3); rr(c,-330,fy,660,120,12); c.fill()
        c.set_source_rgba(0.3,0.3,0.3,0.4); c.set_line_width(3)
        for i in range(-320,330,22): c.new_path(); c.move_to(i,fy+6); c.line_to(i,fy+114); c.stroke()
    # front cover lifts up
    c.save(); c.translate(0,-120-cover*60); c.scale(1,max(0.15,1-cover*0.85))
    c.set_source_rgb(0.97,0.97,1); rr(c,-400,0,800,150,50); c.fill_preserve(); c.set_source_rgb(*NAVY); c.set_line_width(6); c.stroke(); c.restore()
    c.set_source_rgb(*NAVY); rr(c,-360,60,720,40,18); c.fill()
    c.save(); c.translate(0,80); c.rotate(flap*0.5); c.set_source_rgb(0.8,0.82,0.88); rr(c,-340,-8,680,26,12); c.fill(); c.restore()
    c.set_source_rgb(0.2,0.8,0.4); c.arc(330,-60,10,0,2*math.pi); c.fill()
    c.restore()
def puffs(c,x,y,t,col=(0.5,0.48,0.45),n=10,spread=1.0,a=0.75):
    rnd=random.Random(4)
    for i in range(n):
        ph=(t*0.8+rnd.random())%1; xx=x+(rnd.random()-0.5)*600*spread; yy=y+ph*620
        c.new_path(); c.set_source_rgba(*col,a*(1-ph)); c.arc(xx,yy,30+ph*70,0,2*math.pi); c.fill()
def coldair(c,x,y,t,n=12):
    rnd=random.Random(9)
    for i in range(n):
        ph=(t*0.9+rnd.random())%1; xx=x+(rnd.random()-0.5)*620; yy=y+ph*560
        c.save(); c.translate(xx,yy); c.rotate(t+i); c.set_source_rgba(1,1,1,0.9*(1-ph)); c.set_line_width(6)
        for k in range(3): c.new_path(); c.move_to(-22,0); c.line_to(22,0); c.stroke(); c.rotate(math.pi/3)
        c.restore()
def wallswitch(c,x,y,s,on):
    c.save(); c.translate(x,y); c.scale(s,s)
    c.set_source_rgba(0,0,0,0.2); rr(c,-190,-260,400,540,40); c.fill()
    c.set_source_rgb(1,1,1); rr(c,-200,-270,400,540,40); c.fill_preserve(); c.set_source_rgb(*NAVY); c.set_line_width(8); c.stroke()
    c.set_source_rgb(0.93,0.94,0.97); rr(c,-80,-170,160,340,24); c.fill_preserve(); c.set_source_rgb(*NAVY); c.set_line_width(6); c.stroke()
    c.set_source_rgb(*((0.85,0.2,0.2) if on else (0.75,0.77,0.82))); rr(c,-60,(-150 if on else 10),120,140,18); c.fill()
    text(c,"ON" if on else "OFF",0,240,40,NAVY); c.restore()
def filter_panel(c,x,y,s,t,clean=0.0,cat=0.0):
    c.save(); c.translate(x,y); c.scale(s,s)
    c.set_source_rgb(0.85,0.87,0.9); rr(c,-420,-260,840,520,30); c.fill_preserve(); c.set_source_rgb(*NAVY); c.set_line_width(8); c.stroke()
    c.save(); rr(c,-400,-240,800,480,20); c.clip()
    c.set_source_rgb(0.97,0.98,1); c.paint()
    c.set_source_rgba(0.3,0.4,0.55,0.35); c.set_line_width(3)
    for i in range(-400,401,18): c.new_path(); c.move_to(i,-240); c.line_to(i,240); c.stroke()
    for j in range(-240,241,18): c.new_path(); c.move_to(-400,j); c.line_to(400,j); c.stroke()
    # fluff (dirty part is right of the clean line)
    cx=-400+clean*800; rnd=random.Random(3)
    c.rectangle(cx,-240,800,480); c.clip()
    c.set_source_rgb(0.52,0.5,0.48); c.paint()
    for i in range(260):
        xx=-420+rnd.random()*840; yy=-260+rnd.random()*520; r=10+rnd.random()*34
        c.new_path(); g=0.42+rnd.random()*0.25; c.set_source_rgba(g,g*0.97,g*0.93,0.8); c.arc(xx,yy,r,0,2*math.pi); c.fill()
    c.restore()
    if cat>0:  # the dust bunny that looks like a cat
        k=back(cat); c.save(); c.translate(60,20); c.scale(k,k)
        c.set_source_rgb(0.4,0.38,0.36)
        for sx in (-1,1):
            c.new_path(); c.move_to(sx*70,-80); c.line_to(sx*130,-200); c.line_to(sx*150,-60); c.close_path(); c.fill()
        c.arc(0,0,170,0,2*math.pi); c.fill()
        blink=(t%2.0)<0.12
        for ex in (-60,60):
            if blink: c.set_source_rgb(*NAVY); c.set_line_width(8); c.move_to(ex-25,-10); c.line_to(ex+25,-10); c.stroke(); continue
            c.set_source_rgb(1,0.9,0.3); c.save(); c.translate(ex,-10); c.scale(1,1.3); c.arc(0,0,30,0,2*math.pi); c.restore(); c.fill()
            c.set_source_rgb(0,0,0); c.save(); c.translate(ex,-10); c.scale(0.35,1.2); c.arc(0,0,22,0,2*math.pi); c.restore(); c.fill()
        c.set_source_rgb(0.95,0.55,0.6); c.move_to(-14,40); c.line_to(14,40); c.line_to(0,56); c.close_path(); c.fill()
        c.set_source_rgb(0.2,0.2,0.2); c.set_line_width(4)
        for sx in (-1,1):
            for dy in (-6,10): c.new_path(); c.move_to(sx*40,50+dy); c.line_to(sx*150,40+dy*2); c.stroke()
        c.restore()
    c.restore()
def vacuum(c,x,y,s):
    c.save(); c.translate(x,y); c.scale(s,s)
    c.set_source_rgb(*RED); rr(c,-90,-30,180,70,20); c.fill(); c.set_source_rgb(*NAVY); c.set_line_width(26); c.move_to(0,-30); c.line_to(60,-520); c.stroke()
    c.set_source_rgb(0.2,0.2,0.25); rr(c,-100,30,200,24,10); c.fill(); c.restore()
def tapwater(c,x,y,t):
    c.set_source_rgb(*DGREY); rr(c,x-30,y-260,60,200,20); c.fill(); rr(c,x-30,y-260,200,55,26); c.fill()
    for i in range(14):
        ph=(t*2.2+i/14)%1; c.new_path(); c.set_source_rgba(*LBLUE,0.9); c.arc(x+140+math.sin(i)*8,y-200+ph*520,12,0,2*math.pi); c.fill()
def bankcard(c,x,y,s,rot):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s)
    c.set_source_rgba(0,0,0,0.25); rr(c,-190,-110,400,250,26); c.fill()
    g=cairo.LinearGradient(-200,-125,200,125); g.add_color_stop_rgb(0,*YEL); g.add_color_stop_rgb(1,*ORANGE)
    c.set_source(g); rr(c,-200,-125,400,250,26); c.fill()
    c.set_source_rgb(0.85,0.75,0.4); rr(c,-150,-55,70,52,8); c.fill()
    text(c,"•••• 2026",-140,70,34,NAVY,"Archivo Medium","l"); c.restore()
def oven(c,x,y,s,t,smoke=True):
    c.save(); c.translate(x,y); c.scale(s,s)
    c.set_source_rgb(0.9,0.91,0.95); rr(c,-260,-300,520,600,30); c.fill_preserve(); c.set_source_rgb(*NAVY); c.set_line_width(8); c.stroke()
    for i in range(4): c.set_source_rgb(*NAVY); c.arc(-180+i*120,-240,22,0,2*math.pi); c.fill()
    c.set_source_rgb(0.15,0.15,0.2); rr(c,-210,-160,420,380,24); c.fill()
    c.set_source_rgba(1,0.5,0.1,0.35+0.15*math.sin(t*8)); rr(c,-180,-130,360,320,18); c.fill()
    c.set_source_rgb(*DGREY); rr(c,-160,-200,320,22,10); c.fill()
    c.restore()
    if smoke: puffs(c,x,y-380*s,-t,col=(0.3,0.3,0.32),n=8,spread=0.6,a=0.5)
def phone(c,x,y,s,t,draw_screen):
    pw,ph=520,940
    c.save(); c.translate(x,y); c.scale(s,s)
    c.set_source_rgba(0,0,0,0.3); rr(c,-pw/2+14,-ph/2+20,pw,ph,70); c.fill()
    c.set_source_rgb(0.05,0.07,0.2); rr(c,-pw/2,-ph/2,pw,ph,70); c.fill()
    c.save(); rr(c,-pw/2+20,-ph/2+20,pw-40,ph-40,52); c.clip(); draw_screen(c,pw-40,ph-40); c.restore()
    c.set_source_rgb(0.05,0.07,0.2); rr(c,-70,-ph/2+30,140,30,15); c.fill(); c.restore()
def house_front(c,y0,t,num="42"):
    c.set_source_rgb(0.78,0.4,0.3); c.rectangle(100,y0-520,W-200,620); c.fill()
    c.set_source_rgba(0,0,0,0.12); c.set_line_width(3)
    for yy in range(int(y0-520),int(y0+100),40): c.new_path(); c.move_to(100,yy); c.line_to(W-100,yy); c.stroke()
    c.set_source_rgb(0.25,0.25,0.35); c.move_to(60,y0-520); c.line_to(W/2,y0-820); c.line_to(W-60,y0-520); c.close_path(); c.fill()
    for wx in (250,W-250):
        c.set_source_rgb(1,1,1); rr(c,wx-90,y0-420,180,200,10); c.fill(); c.set_source_rgb(*SKY); rr(c,wx-75,y0-405,150,170,6); c.fill()
    c.set_source_rgb(*NAVY); rr(c,W/2-80,y0-300,160,400,12); c.fill(); c.set_source_rgb(*YEL); c.arc(W/2+50,y0-100,10,0,2*math.pi); c.fill()
def street(c):
    grad(c,(0.45,0.72,1.0),(0.8,0.92,1.0)); c.set_source_rgb(1,0.95,0.6); c.arc(880,260,90,0,2*math.pi); c.fill()
    c.set_source_rgb(0.62,0.62,0.66); c.rectangle(0,1380,W,H); c.fill(); c.set_source_rgb(0.75,0.75,0.78); c.rectangle(0,1360,W,40); c.fill()
def letterbox(c,x,y,num="42"):
    c.set_source_rgb(0.35,0.25,0.15); c.rectangle(x-12,y,24,200); c.fill()
    c.set_source_rgb(*RED); rr(c,x-90,y-120,180,130,20); c.fill(); text(c,num,x,y-35,60,WHITE)
def hedge_blob(c,t,eat=1.0,eyes=True,burp=0.0):
    rnd=random.Random(11)
    c.save(); c.translate(W/2,960); s=1+0.02*math.sin(t*3)+burp*0.08; c.scale(s,1/s)
    for i in range(140):
        a=rnd.random()*2*math.pi; r=rnd.random()**0.5*560*eat
        x=math.cos(a)*r; y=math.sin(a)*r*0.9
        c.new_path(); c.set_source_rgb(*(LEAF if i%3 else DLEAF)); c.arc(x,y,90+rnd.random()*60,0,2*math.pi); c.fill()
    if eyes:
        for ex in (-150,150):
            c.set_source_rgb(1,1,1); c.arc(ex,-120,70,0,2*math.pi); c.fill(); c.set_source_rgb(*NAVY); c.arc(ex+15*math.sin(t*2),-110,28,0,2*math.pi); c.fill()
        m=0.3+0.7*burp; c.set_source_rgb(0.05,0.2,0.05); c.save(); c.translate(0,90); c.scale(160,30+110*m); c.arc(0,0,1,0,math.pi); c.restore(); c.fill()
    c.restore()
def neat_hedge(c,x0,x1,y,h):
    c.set_source_rgb(*LEAF); rr(c,x0,y-h,x1-x0,h,30); c.fill()
    c.set_source_rgba(0,0,0,0.12)
    rnd=random.Random(1)
    for i in range(int((x1-x0)/14)):
        c.new_path(); c.arc(x0+rnd.random()*(x1-x0),y-rnd.random()*h,8,0,2*math.pi); c.fill()
    c.set_source_rgba(1,1,1,0.18); rr(c,x0,y-h,x1-x0,24,12); c.fill()
def cricketball(c,x,y,s,rot):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s); c.set_source_rgb(0.75,0.1,0.12); c.arc(0,0,60,0,2*math.pi); c.fill()
    c.set_source_rgb(1,1,1); c.set_line_width(5)
    for dx in (-8,8): c.new_path(); c.move_to(dx,-58); c.curve_to(dx+20,-20,dx+20,20,dx,58); c.stroke()
    c.restore()
def nightyard(c,t):
    grad(c,(0.03,0.05,0.2),(0.12,0.12,0.35)); rnd=random.Random(8)
    for i in range(60):
        tw=0.5+0.5*math.sin(t*3+i); c.set_source_rgba(1,1,1,0.3+0.5*tw); c.arc(rnd.random()*W,rnd.random()*1000,2+rnd.random()*3,0,2*math.pi); c.fill()
    c.set_source_rgb(0.08,0.25,0.12); c.rectangle(0,1400,W,H); c.fill()
    c.set_source_rgb(0.3,0.2,0.12)
    for x in range(0,W,60): c.rectangle(x,1180,50,240); c.fill()
def rocket(c,x,y,s,lit):
    c.save(); c.translate(x,y); c.scale(s,s); c.set_source_rgb(*RED); rr(c,-40,-200,80,240,12); c.fill()
    c.set_source_rgb(*YEL); c.move_to(-50,-200); c.line_to(0,-290); c.line_to(50,-200); c.close_path(); c.fill()
    c.set_source_rgb(*WHITE); c.rectangle(-40,-120,80,30); c.fill(); c.set_source_rgb(0.4,0.3,0.2); c.set_line_width(6); c.move_to(0,40); c.curve_to(20,80,-20,100,10,140); c.stroke()
    if lit>0:
        for i in range(8):
            a=i/8*2*math.pi; c.set_source_rgba(1,0.8,0.2,lit); c.arc(10+math.cos(a)*18*lit,140+math.sin(a)*18*lit,6,0,2*math.pi); c.fill()
    c.restore()
def poolscene(c,t,gate_open=1.0):
    grad(c,(0.5,0.78,1),(0.85,0.95,1)); c.set_source_rgb(0.2,0.7,0.95); rr(c,-50,1150,W+100,500,40); c.fill()
    for i in range(6):
        c.new_path(); c.set_source_rgba(1,1,1,0.35); yy=1220+i*60+math.sin(t*2+i)*8; c.move_to(0,yy)
        for x in range(0,W+60,60): c.line_to(x,yy+math.sin(x*0.02+t*3)*10)
        c.set_line_width(5); c.stroke()
    c.set_source_rgb(0.92,0.92,0.95); c.rectangle(0,1080,W,90); c.fill()
    # glass fence + gate
    c.set_source_rgba(0.85,0.95,1,0.55); c.rectangle(0,620,330,460); c.fill(); c.rectangle(760,620,320,460); c.fill()
    c.set_source_rgb(*DGREY); c.set_line_width(10)
    for x in (0,330,760,W): c.new_path(); c.move_to(x,600); c.line_to(x,1090); c.stroke()
    c.save(); c.translate(330,620); sx=math.cos(gate_open*1.25); c.scale(max(0.08,sx),1)
    c.set_source_rgba(0.8,0.92,1,0.75); c.rectangle(0,0,430,460); c.fill(); c.set_source_rgb(*DGREY); c.set_line_width(10); c.rectangle(0,0,430,460); c.stroke()
    c.set_source_rgb(*NAVY); rr(c,380,190,40,80,10); c.fill(); c.restore()
def esky(c,x,y,s):
    c.save(); c.translate(x,y); c.scale(s,s); c.set_source_rgb(*BLUE); rr(c,-150,-110,300,200,24); c.fill(); c.set_source_rgb(1,1,1); rr(c,-160,-140,320,50,20); c.fill()
    text(c,"ESKY",0,40,50,WHITE); c.restore()
def gasbottle(c,x,y,s):
    c.save(); c.translate(x,y); c.scale(s,s); c.set_source_rgb(0.35,0.75,0.95); rr(c,-90,-260,180,300,80); c.fill()
    c.set_source_rgb(*DGREY); rr(c,-30,-320,60,70,10); c.fill(); text(c,"R32",0,-90,56,NAVY); c.restore()

# ---------------- Reel A: Fix It in 60, aircon filter ----------------
def a1(c,t):
    grad(c,(1,0.62,0.3),HOT); vignette(c,0.3)
    aircon(c,W/2,520,1.05,t,flap=0.6+0.1*math.sin(t*9))
    puffs(c,W/2,620,t,n=14,a=0.85)
    talk(True); drip(c,W/2,1300,0.8+0.03*math.sin(t*14),t,mood="shock",look=(0,-0.8),squash=0.25*math.sin(t*16))
    sweat(c,W/2,980,t)
    pop_text(c,"40° IN PENRITH",W/2,250,110,WHITE,t,0.0,shadow=NAVY)
    tag(c,"...AND IT'S BLOWING DUST?!",W/2,860,t,0.9,col=NAVY,fg=YEL,size=48)
def a2(c,t):
    grad(c,(0.95,0.96,1),(0.82,0.86,0.97)); on=t<0.55
    wallswitch(c,W/2,800,1.25+0.05*eo((t-0.55)/0.2),on)
    pop_text(c,"STEP 1",W/2,250,90,BLUE,t,0,shadow=None); tag(c,"OFF AT THE WALL",W/2,370,t,0.15)
    talk(True); drip(c,180,1560,0.42,t,mood="talk",look=(0.8,-0.6))
def a3(c,t):
    grad(c,(0.95,0.96,1),(0.82,0.86,0.97))
    aircon(c,W/2,640,1.1,t,flap=0.2,cover=eo(t/0.6),filt_out=eo((t-0.6)/0.7))
    pop_text(c,"STEP 2",W/2,250,90,BLUE,t,0,shadow=None); tag(c,"FILTERS OUT",W/2,370,t,0.15)
    talk(True); drip(c,W-200,1560,0.42,t,mood="talk",look=(-0.8,-0.8))
def a4(c,t):
    grad(c,(0.2,0.22,0.3),(0.08,0.09,0.15)); rays(c,W/2,800,t,a=0.06)
    filter_panel(c,W/2,800,1.12,t,clean=0.0,cat=clamp((t-0.35)/0.35))
    pop_text(c,"WAIT...",W/2,250,90,WHITE,t,0,shadow=None)
    pop_text(c,"IS THAT A CAT?!",W/2,1190,96,YEL,t,0.5,rot=-0.04)
    talk(True); drip(c,180,1600,0.45,t,mood="shock",look=(0.8,-0.8))
def a5(c,t):
    grad(c,(0.95,0.96,1),(0.82,0.86,0.97))
    cl=eo(t/2.2); filter_panel(c,W/2,760,1.0,t,clean=cl)
    vacuum(c,W/2-400+cl*800,1030,0.8)
    pop_text(c,"STEP 3",W/2,250,90,BLUE,t,0,shadow=None); tag(c,"VACUUM OR RINSE",W/2,370,t,0.15)
    if t>1.8: tag(c,"DRY FULLY, IN THE SHADE",W/2,1180,t,1.8,col=NAVY,fg=YEL)
    talk(True); drip(c,W-180,1600,0.42,t,mood="happy",look=(-0.8,-0.6))
def a6(c,t):
    grad(c,(0.55,0.8,1),(0.25,0.45,0.95)); rays(c,W/2,600,t,a=0.12)
    aircon(c,W/2,520,1.05,t,flap=0.6,filt_out=max(0,1-eo(t/0.4)),dirty=0.0); flash(c,t,0.4,0.12)
    coldair(c,W/2,620,t)
    talk(True); drip(c,W/2,1290,0.8,t,mood="happy",look=(0,-0.6),wave=1.0); shades(c,W/2,1290,0.8)
    pop_text(c,"STEP 4",W/2,250,90,WHITE,t,0,shadow=NAVY); tag(c,"CLICK IT BACK IN",W/2,370,t,0.15)
    tag(c,"Daikin: clean monthly in peak summer",W/2,1000,t,1.2,col=WHITE,fg=NAVY,size=34)
def a7(c,t):
    grad(c,BLUE,NAVY); rays(c,W/2,700,t,a=0.08)
    pop_text(c,"STILL BLOWING WARM?",W/2,260,84,WHITE,t,0)
    pricetag(c,W/2,620,1.0,t,0.3,"$150–$800")
    tag(c,"Typical repair: about $350",W/2,860,t,0.8,col=WHITE,fg=NAVY,size=40)
    strip(c,"Aircon repair, fair price in Sydney","$150–$800",t,1.2)
    talk(True); drip(c,W/2,1720,0.5,t,mood="happy",look=(0,-0.5))
def a8(c,t): talk(False); endcard(c,t,"AIRCON PLAYING UP?","SNAP IT."); drip(c,W/2,1700,0.5,t,mood="happy",wave=1.0)
REEL_A=dict(name='Get Fixed - Fix It in 60 aircon filter',
    scenes=[(2.6,a1,HOT,'w53-A/A1'),(1.8,a2,WHITE,'w53-A/A2'),(2.4,a3,WHITE,'w53-A/A3'),(1.8,a4,NAVY,'w53-A/A4'),(3.4,a5,WHITE,'w53-A/A5'),(3.0,a6,BLUE,'w53-A/A6'),(4.2,a7,NAVY,'w53-A/A7'),(2.2,a8,NAVY,None)],
    sfx={0:[(0.05,'whoosh'),(0.3,'cough'),(0.9,'pop')],1:[(0.55,'click')],2:[(0.1,'whoosh'),(0.7,'slide')],3:[(0.4,'boing'),(0.6,'meow')],4:[(0.0,'vacuum')],5:[(0.35,'click'),(0.4,'ding')],6:[(0.3,'pop'),(1.2,'whoosh')],7:[(0.2,'chime')]})

# ---------------- Reel B: Quoted vs Fair, "Where did all your money go?" trend ----------------
def qtop(c,t): pop_text(c,"WHERE DID ALL YOUR MONEY GO?",W/2,230,62,WHITE,t,0,shadow=None)
def tapcard(c,t,tx,ty):
    k=eo(t/0.25); bankcard(c,tx+180-(1-k)*400,ty+120,0.9,-0.25+0.2*k)
def b1(c,t):
    grad(c,(0.12,0.14,0.32),(0.03,0.04,0.12)); qtop(c,t)
    talk(True); drip(c,W/2,1300,0.8,t,mood="shock",look=(0,-0.5),squash=0.2*math.sin(t*12))
    bankcard(c,W/2+260,1000,0.9,-0.3+0.1*math.sin(t*4))
    tag(c,"Viral quotes vs fair Sydney prices",W/2,370,t,0.4,col=YEL,fg=NAVY,size=40)
def b2(c,t):
    grad(c,(0.12,0.14,0.32),(0.03,0.04,0.12)); qtop(c,t)
    aircon(c,W/2,720,1.0,t,flap=0.4); tapcard(c,t,W/2+100,720); flash(c,t,0.25,0.1)
    pricetag(c,W/2,1080,0.95,t,0.3,"$15,000",rot=-0.05,col=RED)
    tag(c,"AIRCON REPAIR QUOTE",W/2,470,t,0.1,col=WHITE,fg=NAVY,size=40)
def b3(c,t):
    grad(c,(0.12,0.14,0.32),(0.03,0.04,0.12)); qtop(c,t)
    oven(c,W/2,800,0.85,t); tapcard(c,t,W/2+80,720); flash(c,t,0.25,0.1)
    pricetag(c,W/2,1150,0.95,t,0.3,"$10,000",rot=0.05,col=RED)
    tag(c,"OVEN REPAIR QUOTE",W/2,470,t,0.1,col=WHITE,fg=NAVY,size=40)
def tiktok_screen(c,w,h):
    c.set_source_rgb(0.04,0.04,0.06); c.rectangle(-w/2,-h/2,w,h); c.fill()
    text(c,"@tabithaswatosh",0,-300,40,WHITE,"Archivo Black"); text(c,"on TikTok",0,-250,32,(0.8,0.8,0.85),"Archivo Medium")
    text(c,"\"It's SO annoying.\"",0,-120,40,WHITE,"Archivo Medium")
    text(c,"500K+ views",0,0,54,YEL)
    c.set_source_rgb(0.95,0.2,0.4); c.arc(170,200,34,0,2*math.pi); c.fill()
def b4(c,t):
    grad(c,(0.12,0.14,0.32),(0.03,0.04,0.12)); rays(c,W/2,800,t,a=0.05)
    k=eo(t/0.35); phone(c,W/2,860+(1-k)*900,0.95,t,tiktok_screen)
    pop_text(c,"HER QUOTES, HER STORY",W/2,250,70,WHITE,t,0,shadow=None)
    if t>1.6:
        tag(c,"Then her dad got involved...",W/2,1330,t,1.6,col=YEL,fg=NAVY,size=46)
def b5(c,t):
    grad(c,YEL,ORANGE); rays(c,W/2,800,t,a=0.25)
    sh=8*math.sin(t*60)*max(0,1-t*3)
    c.save(); c.translate(sh,0)
    pop_text(c,"$10,000",W/2,600,170,NAVY,t,0,shadow=None)
    if t>0.45:
        c.set_source_rgb(*RED); c.set_line_width(26); k=eo((t-0.45)/0.15); c.move_to(160,520); c.line_to(160+760*k,620); c.stroke()
    pop_text(c,"$800",W/2,900,260,WHITE,t,0.7,shadow=NAVY,rot=-0.06)
    c.restore()
    pop_text(c,"WAIT, WHAT?!",W/2,250,100,RED,t,0.9,shadow=NAVY)
    talk(True); drip(c,W/2,1650,0.6,t,mood="shock",look=(0,-0.8),squash=0.3*math.sin(t*14))
def b6(c,t):
    grad(c,BLUE,NAVY); confetti(c,t,40)
    pop_text(c,"FAIR PRICE IN SYDNEY",W/2,250,70,YEL,t,0,shadow=None)
    aircon(c,300,470,0.33,t); pricetag(c,W/2+120,470,0.62,t,0.2,"$150–$800")
    oven(c,260,830,0.32,t,smoke=False); pricetag(c,W/2+120,830,0.62,t,0.9,"$120–$450")
    tag(c,"Aircon repair",W/2+80,610,t,0.4,col=WHITE,fg=NAVY,size=34); tag(c,"Oven repair",W/2+80,970,t,1.1,col=WHITE,fg=NAVY,size=34)
    strip(c,"Get Fixed fair price data, Eastern Suburbs","Know it before they quote",t,1.6,y=1100)
    talk(True); drip(c,W/2,1720,0.5,t,mood="happy",look=(0,-0.6))
def b7(c,t):
    grad(c,(0.12,0.14,0.32),(0.03,0.04,0.12))
    def scr(c,w,h):
        c.set_source_rgb(1,1,1); c.rectangle(-w/2,-h/2,w,h); c.fill(); c.set_source_rgb(*NAVY); c.rectangle(-w/2,-h/2,w,240); c.fill()
        lg=brand_logo(); s=300/lg.get_width(); c.save(); c.translate(-150,-h/2+40); c.scale(s,s); c.set_source_surface(lg,0,0); c.paint(); c.restore()
        for i in range(3):
            kk=eo((t-0.5-i*0.2)/0.3)
            if kk>0:
                yy=-150+i*150; c.set_source_rgba(*SOFT,kk); rr(c,-200,yy,400,120,20); c.fill(); c.set_source_rgba(*YEL,kk); c.arc(-140,yy+60,32,0,2*math.pi); c.fill()
                text(c,"Checked tradie",-90,yy+55,28,NAVY,"Archivo Black","l",alpha=kk); text(c,"Fair price",-90,yy+92,24,DGREY,"Archivo Medium","l",alpha=kk)
    k=eo(t/0.35); phone(c,W/2,880+(1-k)*900,0.95,t,scr)
    pop_text(c,"SNAP IT.",W/2,260,130,YEL,t,0.1)
    talk(True); drip(c,180,1650,0.5,t,mood="happy",wave=1.0)
def b8(c,t): talk(False); endcard(c,t,"GOT A QUOTE?","SNAP IT.")
REEL_B=dict(name='Get Fixed - Quoted vs Fair Where did all your money go',
    scenes=[(1.6,b1,NAVY,'w53-B/B1'),(1.6,b2,NAVY,'w53-B-george/B2'),(1.6,b3,NAVY,'w53-B-george/B3'),(4.0,b4,NAVY,'w53-B/B4'),(2.4,b5,YEL,'w53-B/B5'),(4.6,b6,NAVY,'w53-B/B6'),(3.0,b7,NAVY,'w53-B/B7'),(2.2,b8,NAVY,None)],
    sfx={0:[(0.05,'chime')],1:[(0.25,'chime'),(0.3,'tap')],2:[(0.25,'chime'),(0.3,'tap')],3:[(0.1,'whoosh'),(1.6,'ring')],4:[(0.0,'scratch'),(0.45,'swish'),(0.7,'ding')],5:[(0.2,'pop'),(0.9,'pop')],6:[(0.1,'whoosh'),(0.5,'pop')],7:[(0.2,'chime')]})

# ---------------- Reel C: Snap It. Fixed. hedge ----------------
def c1(c,t):
    street(c); house_front(c,1380,t); hedge_blob(c,t,eat=1.0,eyes=False)
    letterbox(c,W/2+330,1220); neat=None
    k=eo((t-0.2)/0.4); c.save(); c.translate(W/2-280,600-k*80); c.rotate(math.sin(t*3)*0.2)
    c.set_source_rgb(1,1,1); rr(c,-90,-60,180,120,10); c.fill(); c.set_source_rgb(*NAVY); c.set_line_width(5); c.move_to(-90,-60); c.line_to(0,10); c.line_to(90,-60); c.stroke(); c.restore()
    pop_text(c,"?",W/2-120,520,150,NAVY,t,0.6,shadow=None)
    tag(c,"RANDWICK",W/2,250,t,0,col=NAVY,fg=YEL)
    talk(True); drip(c,180,1640,0.55,t,mood="shock",look=(0.8,-0.6))
def c2(c,t):
    street(c); b=clamp((t-0.9)/0.3)*(1-clamp((t-1.4)/0.3))
    hedge_blob(c,t,eat=1.0,eyes=True,burp=b)
    if t>1.0:
        k=eo((t-1.0)/0.6); c.save(); c.translate(W/2+k*300,1000-k*700); c.rotate(k*6)
        c.set_source_rgb(1,1,1); rr(c,-80,-50,160,100,10); c.fill(); c.restore()
        pop_text(c,"BURP!",W/2+220,560,110,YEL,t,1.0,shadow=NAVY,rot=0.15)
    pop_text(c,"THE HEDGE ATE IT",W/2,250,90,WHITE,t,0,shadow=NAVY)
def c3(c,t):
    street(c); hedge_blob(c,t,eat=1.0,eyes=True)
    def scr(cc,w,h):
        cc.set_source_rgba(0,0,0,0.0); cc.paint()
        cc.set_source_rgb(1,1,1); cc.set_line_width(4)
        for gx in (-w/6,w/6): cc.new_path(); cc.move_to(gx,-h/2); cc.line_to(gx,h/2); cc.stroke()
        for gy in (-h/6,h/6): cc.new_path(); cc.move_to(-w/2,gy); cc.line_to(w/2,gy); cc.stroke()
        cc.set_source_rgb(1,1,1); cc.arc(0,h/2-90,46,0,2*math.pi); cc.fill()
    c.save(); c.set_source_rgba(0,0,0,0.35); c.paint(); c.restore()
    c.save(); c.translate(W/2,900); c.scale(1.0,1.0)
    c.set_source_rgb(0.05,0.07,0.2); c.set_line_width(40); rr(c,-300,-540,600,1080,70); c.stroke(); c.restore()
    c.save(); rr(c,W/2-280,900-520,560,1040,52); c.clip(); street(c); hedge_blob(c,t,eat=1.0,eyes=True); c.translate(W/2,900); scr(c,560,1040); c.restore()
    flash(c,t,0.6,0.15)
    pop_text(c,"SNAP IT.",W/2,250,130,YEL,t,0.1)
def c4(c,t):
    street(c); house_front(c,1380,t)
    p=eo(t/1.4); x=-60+p*(W+120)
    neat_hedge(c,60,W-60,1390,300); letterbox(c,W/2+330,1220)
    c.save(); c.rectangle(x,0,W,H); c.clip(); hedge_blob(c,t,eat=1.0,eyes=False); c.restore()
    if p<1:
        rnd=random.Random(int(t*30))
        for i in range(18):
            c.set_source_rgb(*(LEAF if i%2 else DLEAF)); c.save(); c.translate(x+rnd.random()*80,500+rnd.random()*900); c.rotate(rnd.random()*6); c.scale(1,0.5); c.arc(0,0,22,0,2*math.pi); c.restore(); c.fill()
        c.set_source_rgb(*YEL); c.set_line_width(10); c.move_to(x,300); c.line_to(x,1500); c.stroke()
    if t>1.4: verdict(c,"FIXED.",GREEN,W/2,330,t,1.4,size=130)
    else: pop_text(c,"WAIT FOR IT...",W/2,300,80,WHITE,t,0,shadow=NAVY)
def c5(c,t):
    street(c); house_front(c,1380,t); neat_hedge(c,60,W-60,1390,300); letterbox(c,W/2+330,1220)
    k=eo(t/0.8); bx=W/2-300+k*360; by=1310-abs(math.sin(k*math.pi*2))*200*(1-k)
    cricketball(c,bx,by,1.0,k*8)
    pop_text(c,"2019?!",W/2,330,170,YEL,t,0.6,shadow=NAVY,rot=-0.05)
    talk(True); drip(c,W/2+220,1640,0.55,t,mood="shock",look=(-0.6,-0.4))
def c6(c,t):
    grad(c,BLUE,NAVY); confetti(c,t,40)
    pop_text(c,"HEDGE TRIM, SYDNEY",W/2,260,80,YEL,t,0,shadow=None)
    pricetag(c,W/2,600,1.0,t,0.25,"$100–$450")
    tag(c,"Most jobs: about $220",W/2,850,t,0.9,col=WHITE,fg=NAVY,size=44)
    strip(c,"Overgrown hedge, fair price in Sydney","Most jobs about $220",t,1.4)
    talk(True); drip(c,W/2,1720,0.5,t,mood="happy",wave=1.0)
def c7(c,t): talk(False); endcard(c,t,"OVERGROWN?","SNAP IT."); drip(c,W/2,1700,0.5,t,mood="happy",wave=1.0)
REEL_C=dict(name='Get Fixed - Snap It Fixed hedge',
    scenes=[(2.4,c1,SKY,'w53-C/C1'),(2.2,c2,SKY,'w53-C/C2'),(1.4,c3,SKY,'w53-C/C3'),(2.2,c4,SKY,'w53-C/C4'),(2.6,c5,SKY,'w53-C/C5'),(4.6,c6,NAVY,'w53-C/C6'),(2.2,c7,NAVY,None)],
    sfx={0:[(0.05,'whoosh'),(0.6,'boing')],1:[(0.95,'burp')],2:[(0.6,'shutter')],3:[(0.0,'trim'),(1.4,'ding')],4:[(0.0,'bounce'),(0.6,'scratch')],5:[(0.25,'pop'),(0.9,'pop')],6:[(0.2,'chime')]})

# ---------------- Reel D: Legal or Not? summer in NSW ----------------
def board(c,t,q,draw,bg=None):
    if bg: bg(c,t)
    else: grad(c,(0.95,0.96,1),(0.82,0.86,0.97))
    draw(c,t)
    k=card(c,70,200,W-140,190,NAVY,t,0.0)
    if k:
        ls=wrap(c,q,62,"Archivo Black",W-220); y=280 if len(ls)==1 else 255
        for i,l in enumerate(ls[:2]): text(c,l,W/2,y+i*70+(30 if len(ls)==1 else 0),62,WHITE)
        card_end(c,k)
def d1(c,t):
    grad(c,(1,0.8,0.3),ORANGE); rays(c,W/2,800,t,a=0.25); vignette(c,0.2)
    pop_text(c,"LEGAL",W/2,420,170,WHITE,t,0.0); pop_text(c,"OR NOT?",W/2,600,170,NAVY,t,0.15,shadow=WHITE)
    tag(c,"SUMMER AT HOME, NSW",W/2,760,t,0.4,col=NAVY,fg=YEL)
    talk(True); drip(c,W/2,1290,0.8,t,mood="happy",look=(0,-0.6),wave=1.0); shades(c,W/2,1290,0.8)
def d2(c,t):
    def dr(c,t):
        lit=clamp(t/0.5)*(1-clamp((t-1.1)/0.2))
        rocket(c,W/2+150,1150,1.1,lit)
        talk(True); drip(c,W/2-200,1330,0.55,t,mood="happy" if t<1.1 else "shock",look=(0.7,-0.3))
        if t>1.15:
            puffs(c,W/2+160,1130,-t*0.5,col=(0.9,0.9,0.95),n=6,spread=0.3,a=0.7); pop_text(c,"pssst...",W/2+180,820,70,WHITE,t,1.15,shadow=None)
    board(c,t,"BACKYARD FIREWORKS FOR NYE?",dr,bg=nightyard)
def d3(c,t):
    nightyard(c,t); verdict(c,"ILLEGAL",RED,W/2,620,t,0.1,size=150)
    tag(c,"Up to $27,500 + 12 months jail",W/2,860,t,0.6,col=YEL,fg=NAVY,size=46)
    tag(c,"Without a licence (SafeWork NSW)",W/2,960,t,0.9,col=WHITE,fg=NAVY,size=34)
    talk(True); drip(c,W/2,1650,0.7,t,mood="shock",look=(0,-0.7))
def d4(c,t):
    def dr(c,t):
        esky(c,560,1040,0.7); talk(True); drip(c,W-200,1600,0.55,t,mood="talk",look=(-0.8,-0.4))
    board(c,t,"POOL GATE PROPPED OPEN FOR THE PARTY?",dr,bg=lambda c,t: poolscene(c,t,1.0))
def d5(c,t):
    g=1.0-eo((t-0.4)/0.4); poolscene(c,t,g)
    if t>0.8: verdict(c,"ILLEGAL",RED,W/2,330,t,0.8,size=140)
    tag(c,"It must self-close and latch",W/2,1450,t,1.0,col=NAVY,fg=YEL,size=46)
def d6(c,t):
    def dr(c,t):
        aircon(c,W/2,620,0.75,t,flap=0.3); gasbottle(c,W/2-220,1300,1.0)
        talk(True); drip(c,W/2+180,1600,0.65,t,mood="happy",look=(-0.6,-0.6))
    board(c,t,"REGASSING YOUR OWN AIRCON?",dr)
def d7(c,t):
    grad(c,(0.95,0.96,1),(0.82,0.86,0.97)); aircon(c,W/2,640,0.75,t,flap=0.3); gasbottle(c,W/2-220,1300,1.0)
    verdict(c,"ILLEGAL",RED,W/2,330,t,0.1,size=140)
    tag(c,"Needs a refrigerant licence",W/2,940,t,0.5,col=NAVY,fg=YEL,size=46)
    tag(c,"Fines up to $19,800 (ARC)",W/2,1050,t,0.8,col=WHITE,fg=NAVY,size=40)
    talk(True); drip(c,W/2+180,1620,0.6,t,mood="shock",look=(-0.6,-0.6))
def d8(c,t):
    def dr(c,t):
        filter_panel(c,W/2,800,0.85,t,clean=0.0)
        talk(True); drip(c,W/2,1650,0.6,t,mood="talk",look=(0,-0.8))
    board(c,t,"CLEANING YOUR OWN AIRCON FILTERS?",dr)
def d9(c,t):
    grad(c,(0.85,1,0.9),(0.6,0.9,0.7)); filter_panel(c,W/2,800,0.85,t,clean=1.0)
    verdict(c,"LEGAL",GREEN,W/2,330,t,0.1,size=150); tick(c,W/2+330,320,120,WHITE) if t>0.4 else None
    tag(c,"Monthly in peak summer (Daikin)",W/2,1180,t,0.6,col=NAVY,fg=YEL,size=42)
    talk(True); drip(c,W/2,1650,0.6,t,mood="happy",wave=1.0)
def d10(c,t): talk(True); endcard(c,t,"NOT SURE?","SNAP IT."); drip(c,W/2,1700,0.5,t,mood="happy",wave=1.0)
REEL_D=dict(name='Get Fixed - Legal or Not summer in NSW',
    scenes=[(2.4,d1,ORANGE,'w53-D/D1'),(1.8,d2,NAVY,'w53-D/D2'),(3.6,d3,NAVY,'w53-D/D3'),(2.0,d4,SKY,'w53-D/D4'),(2.4,d5,SKY,'w53-D/D5'),(1.6,d6,WHITE,'w53-D/D6'),(3.2,d7,WHITE,'w53-D/D7'),(1.8,d8,WHITE,'w53-D/D8'),(2.4,d9,GREEN,'w53-D/D9'),(2.4,d10,NAVY,'w53-D/D10')],
    sfx={0:[(0.05,'whoosh'),(0.3,'pop')],1:[(0.1,'fuse'),(1.15,'fizzle')],2:[(0.1,'stamp'),(0.6,'pop')],3:[(0.1,'whoosh')],4:[(0.4,'creak'),(0.78,'click'),(0.8,'stamp')],5:[(0.1,'whoosh')],6:[(0.1,'stamp'),(0.5,'pop')],7:[(0.1,'whoosh')],8:[(0.1,'ding'),(0.4,'pop')],9:[(0.2,'chime')]})
REELS={'A':REEL_A,'B':REEL_B,'C':REEL_C,'D':REEL_D}

# ---------------- camera, captions, sound ----------------
SHOT=1.2
def camera(i,f,d):
    rnd=random.Random(100+i)
    plan=[(1.0,0)]+[(rnd.choice([1.05,1.09,1.12,1.0]),rnd.uniform(-160,160)) for _ in range(12)]
    def g(c,t):
        k=min(int(t/SHOT),len(plan)-1); z,fy=plan[k]; tt=t-k*SHOT
        z=z*(1+0.025*tt)                      # slow push-in within every shot
        if tt<0.08 and k>0: z*=1.03           # punch on each cut
        c.save(); c.translate(W/2,900+fy); c.scale(z,z); c.translate(-W/2,-(900+fy)); f(c,t); c.restore()
    return g
def caption_words(line):
    return [w for w in line.replace('...',' ').replace('…',' ').split() if w.strip('.,!?')]
def captions(c,T,events):
    act=[e for e in events if e[0]<=T<e[0]+e[1]+0.15]
    for st,dur,words in act[-1:]:
        L=sum(len(w)+2 for w in words); acc=0; times=[]
        for w in words: times.append(st+dur*acc/L); acc+=len(w)+2
        idx=max(0,max(i for i,tt in enumerate(times) if tt<=T) if T>=times[0] else 0)
        g0=(idx//3)*3; grp=words[g0:g0+3]
        font(c,66); tw=[ext(c,w.upper()).x_advance for w in grp]; sp=22; total=sum(tw)+sp*(len(grp)-1)
        s=min(1,960/total); x=W/2-total*s/2; y=1470
        c.save(); c.translate(x,y); c.scale(s,s); xx=0
        for j,w in enumerate(grp):
            col=YEL if g0+j==idx else WHITE
            c.new_path(); c.move_to(xx,0); c.text_path(w.upper()); c.set_source_rgb(*NAVY); c.set_line_width(14); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve(); c.set_source_rgb(*col); c.fill()
            xx+=tw[j]+sp
        c.restore()
def dur(p): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p],capture_output=True,text=True).stdout)
SR=44100
def env(L,att,dec): t=np.arange(int(L*SR))/SR; return np.minimum(1,t/att)*np.exp(-t*dec),t
def sfx_sig(name,rng):
    if name in('chime','ding'):
        e,t=env(0.8,0.002,5); f=[1318.5,1760] if name=='chime' else [1046.5]
        return sum(np.sin(2*np.pi*x*t) for x in f)*e*0.5
    if name in('whoosh','swish','slide'):
        L={'whoosh':0.45,'swish':0.25,'slide':0.4}[name]; e,t=env(L,L*0.6,3); n=rng.normal(0,1,len(t)); n=np.convolve(n,np.ones(8)/8,'same'); return n*np.sin(np.pi*t/L)*0.6
    if name in('pop','tap','click'):
        e,t=env(0.12,0.001,40); f={'pop':700,'tap':1600,'click':2500}[name]; return np.sin(2*np.pi*np.cumsum(f*np.exp(-t*15)+200)/SR)*e
    if name=='stamp':
        e,t=env(0.35,0.001,12); return (np.sin(2*np.pi*np.cumsum(60+80*np.exp(-t*25))/SR)+0.3*rng.normal(0,1,len(t))*np.exp(-t*40))*e
    if name in('boing','bounce'):
        e,t=env(0.5,0.002,6); return np.sin(2*np.pi*np.cumsum(300+120*np.sin(t*40))/SR)*e*0.7
    if name=='scratch':
        e,t=env(0.35,0.002,6); return np.sign(np.sin(2*np.pi*np.cumsum(900-2000*t)/SR))*e*0.25
    if name in('vacuum','trim','fuse','spray'):
        L={'vacuum':1.6,'trim':1.4,'fuse':1.0,'spray':1.4}[name]; t=np.arange(int(L*SR))/SR; n=rng.normal(0,1,len(t))
        base=np.sin(2*np.pi*{'vacuum':180,'trim':95,'fuse':0,'spray':0}[name]*t)*0.4
        return (np.convolve(n,np.ones(4)/4,'same')*0.35+base)*np.minimum(1,t/0.05)*np.minimum(1,(L-t)/0.1)*(0.5 if name!='fuse' else 0.3)
    if name=='fizzle':
        e,t=env(0.7,0.01,4); return rng.normal(0,1,len(t))*e*0.4
    if name=='shutter':
        e,t=env(0.08,0.001,60); a=rng.normal(0,1,len(t))*e; return np.concatenate([a,np.zeros(int(0.06*SR)),a])*0.8
    if name in('burp','cough'):
        e,t=env(0.4,0.01,6); return np.sin(2*np.pi*np.cumsum(90+30*np.sin(t*50))/SR)*e*(1+0.5*rng.normal(0,1,len(t)))*0.5
    if name=='meow':
        e,t=env(0.6,0.05,3); f=600+300*np.sin(np.pi*t/0.6); return (np.sin(2*np.pi*np.cumsum(f)/SR)+0.3*np.sin(4*np.pi*np.cumsum(f)/SR))*e*0.5
    if name=='ring':
        t=np.arange(int(0.9*SR))/SR; return np.sin(2*np.pi*1200*t)*np.sin(2*np.pi*20*t)*(np.sin(2*np.pi*2*t)>0)*0.35
    if name=='creak':
        e,t=env(0.5,0.05,2); return np.sign(np.sin(2*np.pi*np.cumsum(140+40*np.sin(t*9))/SR))*e*0.15
    raise KeyError(name)
def mix(Dur,starts,voice,sfx,path):
    n=int(SR*Dur)+1; out=np.zeros(n); rng=np.random.default_rng(3)
    def add(sig,at,v):
        i=int(at*SR); j=min(n,i+len(sig))
        if 0<=i<n: out[i:j]+=sig[:j-i]*v
    e,t=env(0.35,0.002,9); kick=np.sin(2*np.pi*np.cumsum(50+90*np.exp(-t*30))/SR)*e
    for k in np.arange(0,Dur-0.3,0.5): add(kick,k,0.45)
    for k in np.arange(0.25,Dur-0.3,0.5):
        e,t=env(0.04,0.001,90); add(rng.normal(0,1,len(t))*e,k,0.06)
    # bass line under the beat (A minor-ish bounce)
    for j,k in enumerate(np.arange(0,Dur-0.3,0.5)):
        e,t=env(0.45,0.005,5); f=[55,55,65.4,49][(j//2)%4]; add(np.sin(2*np.pi*f*t)*e,k,0.35)
    bed=out/np.max(np.abs(out))*0.5; fx=np.zeros(n); out=fx
    for i,evs in sfx.items():
        for at,name in evs:
            sig=sfx_sig(name,rng); i0=int((starts[i]+at)*SR); j=min(n,i0+len(sig))
            if i0<n: fx[i0:j]+=sig[:j-i0]
    fx=fx/(np.max(np.abs(fx))+1e-9)*0.6
    vt=np.zeros(n)
    for i,p in voice.items():
        v=load_audio(p); a=int((starts[i]+0.15)*SR); b=min(n,a+len(v)); vt[a:b]+=v[:b-a]
    if voice:
        vt=vt/(np.max(np.abs(vt))+1e-9)*0.95
        en=np.convolve((np.abs(vt)>0.02).astype(float),np.ones(int(0.25*SR))/(0.25*SR),'same'); bed=bed*(1-0.65*np.clip(en*3,0,1))
    out=bed+fx*0.8+vt; out[-int(0.3*SR):]*=np.linspace(1,0,int(0.3*SR)); out=out/np.max(np.abs(out))*0.95
    w=wave.open(path,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()

def build(key,mode):
    R=REELS[key]; sc=R['scenes']; lines={}
    for _,_,_,v in sc:
        if v:
            req=json.load(open(os.path.join(HERE,'voice','requests',v.split('/')[0]+'.json'))); lines[v]=req['lines'][v.split('/')[1]]
    paths={i:os.path.join(V,v+'.mp3') for i,(_,_,_,v) in enumerate(sc) if v and os.path.exists(os.path.join(V,v+'.mp3'))}
    vd={i:dur(p) for i,p in paths.items()}
    base=[(d,f,b) for d,f,b,_ in sc]
    if mode=='render': base=fit(base,vd,pad=0.45)
    starts=[];T=0
    for d,_,_ in base: starts.append(T); T+=d
    # captions: real voice durations when we have them, else spread over the scene
    evs=[(starts[i]+0.15,vd.get(i,base[i][0]*0.8),caption_words(lines[v])) for i,(_,_,_,v) in enumerate(sc) if v]
    n=int(T*FPS)+2; envl=np.zeros(n)
    if mode=='render' and paths:
        for i,p in paths.items():
            a=load_audio(p); hop=SR//FPS
            for j in range(len(a)//hop):
                k=int((starts[i]+0.15)*FPS)+j
                if k<n: envl[k]=max(envl[k],np.sqrt(np.mean(a[j*hop:(j+1)*hop]**2)))
        envl=np.clip(envl/(np.percentile(envl[envl>0],95)+1e-9),0,1); envl=np.convolve(envl,[0.25,0.5,0.25],'same')
    else: envl[:]=0.6
    D.ENV=envl; D.FPS_=FPS
    def wrapf(i,f,d):
        cam=camera(i,f,d)
        def g(c,t):
            D.OFF=starts[i]; cam(c,t); captions(c,starts[i]+t,evs)
        return g
    scenes=[(d,wrapf(i,f,d),b) for i,(d,f,b) in enumerate(base)]
    os.makedirs('voiced',exist_ok=True)
    if mode=='stills':
        from PIL import Image
        ims=[]
        for i,(d,_,_) in enumerate(scenes):
            for frac in (0.3,0.85):
                still(scenes,starts[i]+d*frac,'/tmp/s.png'); ims.append(Image.open('/tmp/s.png').resize((216,384)).copy())
        cols=8; rows=(len(ims)+cols-1)//cols; o=Image.new('RGB',(224*cols,392*rows),'white')
        for i,im in enumerate(ims): o.paste(im,((i%cols)*224,(i//cols)*392))
        o.save(f'st_w53_{key}.png'); print(key,'stills',round(T,1),'s'); return
    out=f"voiced/{R['name']}.mp4"; tmp=out.replace('.mp4','_v.tmp.mp4')
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p",tmp],stdin=subprocess.PIPE)
    for k in range(int(round(T*FPS))): p.stdin.write(bytes(frame(scenes,starts,k/FPS,True).get_data()))
    p.stdin.close(); p.wait()
    wav=out.replace('.mp4','.wav'); mix(T,starts,paths,R['sfx'],wav)
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",tmp,"-i",wav,"-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",out],check=True)
    os.remove(tmp); os.remove(wav); print(key,out,round(T,1),'s, voice clips:',len(paths))
if __name__=="__main__":
    for k in sys.argv[2:]: build(k,sys.argv[1])
