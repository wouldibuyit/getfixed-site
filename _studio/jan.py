# Week of 4 Jan 2027 reels (cartoon engine; the 3D Drip clips in veo/requests/drip-w1.json were blocked by Gemini credits).
# Quality upgrades over w53: a second cartoon character with his own lip-sync (Kev the boss), grain + vignette grade on
# every frame, soft contact shadows, a "wait, what?" beat around second 5, the question on screen at the end.
#   python3 jan.py stills A B C D    -> reels/jan/st_jan_X.png contact sheets
#   python3 jan.py render A B C D    -> reels/jan/<name>.mp4
import sys, os, math, random, json, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w53
from w53 import *
import drip as D
HERE=os.path.dirname(os.path.abspath(__file__)); V=os.path.join(HERE,'voice','out'); OUTD=os.path.join(HERE,'reels','jan')
TILE=(0.96,0.97,0.98); SAND=(0.93,0.82,0.6); TIMBER=(0.85,0.62,0.33); OLDWOOD=(0.55,0.53,0.5); SKIN=(0.98,0.78,0.62); HIVIS=(1.0,0.5,0.1)
KENV=None
def kmouth(T):
    i=int(T*FPS)
    return float(KENV[i]) if KENV is not None and 0<=i<len(KENV) else 0.0
GT=[0.0]  # absolute time of the frame being drawn (for Kev's lip-sync)

# ---------------- grade ----------------
_GS=[]
for sd in range(4):
    g=np.random.default_rng(sd).normal(0,1,(H//3,W//3))
    a=np.zeros((H//3,W//3,4),np.uint8); al=np.clip(np.abs(g)*7,0,16).astype(np.uint8)
    lite=g>0; a[...,3]=al; a[...,0]=a[...,1]=a[...,2]=np.where(lite,al,0)
    _GS.append((cairo.ImageSurface.create_for_data(memoryview(a).cast('B'),cairo.FORMAT_ARGB32,W//3,H//3),a))
def grade(c,T):
    vignette(c,0.22)
    s,_=_GS[int(T*12)%4]; c.save(); c.scale(3,3); c.set_source_surface(s,0,0); c.paint(); c.restore()
def shadow(c,x,y,w,a=0.25):
    c.save(); c.translate(x,y); c.scale(w,w*0.18); g=cairo.RadialGradient(0,0,0,0,0,1); g.add_color_stop_rgba(0,0,0,0,a); g.add_color_stop_rgba(1,0,0,0,0)
    c.set_source(g); c.arc(0,0,1,0,2*math.pi); c.fill(); c.restore()
def strip(c,label,price,t,t0=0,y=1180):
    """Yellow Get Fixed price strip, text kept inside the camera's crop."""
    k=eo((t-t0)/0.3)
    if k<=0: return
    c.save(); c.translate(-(1-k)*W,0)
    c.set_source_rgb(*YEL); c.rectangle(-100,y,W+200,130); c.fill(); c.set_source_rgb(*NAVY); c.rectangle(90,y+18,10,94); c.fill()
    font(c,34); fs=min(34,34*700/ext(c,label).x_advance)
    text(c,label,125,y+52,fs,NAVY,"Archivo Medium","l"); text(c,price,125,y+110,54,NAVY,"Archivo Black","l")
    lg=brand_logo(); sc=140/lg.get_width(); c.save(); c.translate(W-250,y+14); c.scale(sc,sc); c.set_source_surface(lg,0,0); c.paint(); c.restore(); c.restore()
def cy(y,s): return min(y,1270-90*s)   # keep Drip above the caption band (y 1385-1505)
def dr(c,x,y,s,T,**kw):
    y=cy(y,s); shadow(c,x,y+70*s,170*s); D.drip(c,x,y,s,T,**kw)
_sh=shades
def shades(c,x,y,s): _sh(c,x,cy(y,s),s)

# ---------------- characters & props ----------------
def kev(c,x,y,s,T,brow=0.0,point=0.0,palm=0.0,look=(0.0,0.0),talking=True):
    """Kev: an original cartoon plumbing boss. x,y = bottom centre (chest cut off by frame)."""
    shadow(c,x,y,300*s,0.18)
    c.save(); c.translate(x,y); c.scale(s,s)
    # body / shirt
    c.new_path(); c.move_to(-330,0); c.curve_to(-330,-230,-260,-300,-150,-320); c.line_to(150,-320); c.curve_to(260,-300,330,-230,330,0); c.close_path()
    c.set_source_rgb(*NAVY); c.fill()
    c.set_source_rgb(*HIVIS); c.rectangle(-330,-150,660,46); c.fill(); c.set_source_rgb(0.85,0.87,0.9); c.rectangle(-330,-132,660,10); c.fill()
    c.set_source_rgb(*SKIN); c.rectangle(-55,-360,110,70); c.fill()
    c.set_source_rgb(0.08,0.12,0.45); c.move_to(-70,-320); c.line_to(0,-250); c.line_to(70,-320); c.close_path(); c.fill()
    # head
    hy=-520; c.set_source_rgb(*SKIN); c.save(); c.translate(0,hy); c.scale(1,1.12); c.arc(0,0,165,0,2*math.pi); c.restore(); c.fill()
    for sx in (-1,1): c.arc(sx*165,hy+10,34,0,2*math.pi); c.fill()
    c.set_source_rgb(0.72,0.72,0.74)
    for sx in (-1,1):
        c.new_path(); c.save(); c.translate(sx*128,hy-40); c.scale(0.55,1); c.arc(0,0,70,0,2*math.pi); c.restore(); c.fill()
    c.set_source_rgba(1,1,1,0.45); c.save(); c.translate(-50,hy-140); c.rotate(-0.4); c.scale(1.8,0.7); c.arc(0,0,22,0,2*math.pi); c.restore(); c.fill()
    # eyes (half-lidded deadpan)
    blink=(T%3.7)<0.1
    for ex in (-62,62):
        lx,ly=look
        c.set_source_rgb(1,1,1); c.save(); c.translate(ex,hy-30); c.scale(1,0.8); c.arc(0,0,34,0,2*math.pi); c.restore(); c.fill()
        c.set_source_rgb(0.15,0.1,0.08); c.arc(ex+lx*12,hy-24+ly*6,13,0,2*math.pi); c.fill()
        lid=1.0 if blink else 0.55
        c.set_source_rgb(*[v*0.93 for v in SKIN]); c.rectangle(ex-40,hy-62,80,64*lid); c.fill()
        c.set_source_rgb(0.5,0.3,0.25); c.set_line_width(5); c.move_to(ex-36,hy-62+64*lid); c.line_to(ex+36,hy-62+64*lid); c.stroke()
    # brows (right one rises with brow)
    c.set_source_rgb(0.5,0.5,0.52); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(22)
    c.move_to(-100,hy-78); c.line_to(-28,hy-74); c.stroke()
    c.move_to(28,hy-74-brow*40); c.line_to(100,hy-82-brow*55); c.stroke()
    # nose
    c.set_source_rgb(0.95,0.62,0.5); c.arc(0,hy+20,34,0,2*math.pi); c.fill()
    # mouth (under the moustache)
    m=kmouth(GT[0]) if talking else 0.0
    c.set_source_rgb(0.3,0.08,0.1); c.save(); c.translate(0,hy+100); c.scale(52,6+46*m); c.arc(0,0,1,0,2*math.pi); c.restore(); c.fill()
    # moustache
    c.set_source_rgb(0.62,0.62,0.64); c.new_path(); c.move_to(-120,hy+95)
    c.curve_to(-110,hy+40,-30,hy+40,0,hy+62); c.curve_to(30,hy+40,110,hy+40,120,hy+95); c.curve_to(80,hy+78,30,hy+82,0,hy+80); c.curve_to(-30,hy+82,-80,hy+78,-120,hy+95); c.fill()
    # arms
    if point>0:
        a=-0.25; L=330*point; c.set_source_rgb(*NAVY); c.set_line_width(80); c.move_to(-250,-200); c.line_to(-250-L*math.cos(a),-200+L*math.sin(a)); c.stroke()
        hx,hy2=-250-L*math.cos(a)-40,-200+L*math.sin(a); c.set_source_rgb(*SKIN); c.arc(hx,hy2,48,0,2*math.pi); c.fill(); rr(c,hx-110,hy2-16,90,32,16); c.fill()
    if palm>0:
        k=eo(palm); px,py=150-100*k,-200+(hy+180)*k*0.0-260*k
        c.set_source_rgb(*NAVY); c.set_line_width(80); c.move_to(250,-200); c.line_to(px+40,py+80); c.stroke()
        c.set_source_rgb(*SKIN); c.save(); c.translate(px-20,py-60*k); c.scale(1.4,1); c.arc(0,0,70,0,2*math.pi); c.restore(); c.fill()
    c.restore()
def hivis(c,x,y,s,hat=True,tilt=0.25):
    """Oversized vest + too-big hard hat on Drip (call after drip, same x,y,s)."""
    y=cy(y,s); c.save(); c.translate(x,y); c.scale(s,s)
    for sx in (-1,1):
        c.new_path(); c.move_to(sx*150,-150); c.curve_to(sx*175,-60,sx*178,30,sx*120,92); c.line_to(sx*40,104); c.line_to(sx*70,0); c.line_to(sx*118,-150); c.close_path()
        c.set_source_rgb(*HIVIS); c.fill()
        c.set_source_rgb(0.92,0.94,0.97); c.new_path(); c.move_to(sx*170,30); c.line_to(sx*62,38); c.line_to(sx*58,56); c.line_to(sx*168,50); c.close_path(); c.fill()
    if hat:
        c.save(); c.translate(-20,-300); c.rotate(tilt)
        c.set_source_rgb(*YEL); c.new_path(); c.arc(0,0,175,math.pi,2*math.pi); c.close_path(); c.fill()
        c.set_source_rgb(0.9,0.72,0.05); rr(c,-215,-14,430,36,18); c.fill(); c.set_source_rgb(0.95,0.8,0.1); rr(c,-20,-170,40,165,16); c.fill()
        c.restore()
    c.restore()
def plunger(c,x,y,s,rot=0.0):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s)
    c.set_source_rgb(0.6,0.38,0.2); rr(c,-16,-420,32,420,14); c.fill()
    c.set_source_rgb(0.85,0.12,0.15); c.new_path(); c.move_to(-120,40); c.curve_to(-120,-60,-40,-70,0,-70); c.curve_to(40,-70,120,-60,120,40); c.close_path(); c.fill()
    c.set_source_rgba(1,1,1,0.35); c.arc(-50,-30,16,0,2*math.pi); c.fill(); c.restore()
def kitchen(c,t,tapx=820,tapy=1060):
    grad(c,(0.98,0.97,0.94),(0.88,0.86,0.82))
    c.set_source_rgba(0.75,0.78,0.82,0.6); c.set_line_width(3)
    for yy in range(300,1150,60): c.new_path(); c.move_to(0,yy); c.line_to(W,yy); c.stroke()
    for i,yy in enumerate(range(300,1150,60)):
        for xx in range(-60+(i%2)*60,W,120): c.new_path(); c.move_to(xx,yy); c.line_to(xx,yy+60); c.stroke()
    c.set_source_rgb(1,1,1); rr(c,110,330,380,430,14); c.fill(); grad_win(c,130,350,340,390,t)
    c.set_source_rgb(0.25,0.22,0.2); c.rectangle(0,1150,W,60); c.fill(); c.set_source_rgb(0.42,0.36,0.3); c.rectangle(0,1210,W,H); c.fill()
    # tap + drip
    c.set_source_rgb(0.75,0.77,0.8); rr(c,tapx-20,tapy-150,40,150,16); c.fill(); rr(c,tapx-20,tapy-160,170,40,18); c.fill()
    c.set_source_rgb(0.9,0.92,0.95); rr(c,tapx-10,tapy-150,12,130,6); c.fill()
    ph=(t*1.4)%1; c.set_source_rgb(*LBLUE); c.new_path(); yy=tapy-110+ph*140; xx=tapx+130
    c.move_to(xx,yy-22); c.curve_to(xx+13,yy,xx+12,yy+14,xx,yy+14); c.curve_to(xx-12,yy+14,xx-13,yy,xx,yy-22); c.fill()
def grad_win(c,x,y,w,h,t):
    g=cairo.LinearGradient(0,y,0,y+h); g.add_color_stop_rgb(0,0.45,0.72,1); g.add_color_stop_rgb(0.65,0.75,0.9,1); g.add_color_stop_rgb(0.66,0.1,0.45,0.75); g.add_color_stop_rgb(1,0.15,0.55,0.8)
    c.set_source(g); c.rectangle(x,y,w,h); c.fill()
    c.set_source_rgba(1,1,1,0.6); c.set_line_width(3)
    for i in range(3): c.new_path(); yy=y+h*0.75+i*22; c.move_to(x,yy); c.curve_to(x+w/3,yy-8+5*math.sin(t*2+i),x+2*w/3,yy+8,x+w,yy); c.stroke()
    c.set_source_rgb(1,1,1); c.set_line_width(12); c.move_to(x+w/2,y); c.line_to(x+w/2,y+h); c.stroke()
def quotecard(c,x,y,s,t,t0,price,extra=None,rot=-0.06):
    k=max(0.01,back((t-t0)/0.35)); c.save(); c.translate(x,y); c.rotate(rot+0.02*math.sin(t*3)); c.scale(k*s,k*s)
    c.set_source_rgba(0,0,0,0.2); rr(c,-196,-246,400,500,16); c.fill()
    c.set_source_rgb(1,1,1); rr(c,-200,-250,400,500,16); c.fill()
    text(c,"QUOTE",0,-175,44,NAVY); c.set_source_rgb(0.85,0.87,0.92)
    for i in range(3): rr(c,-150,-120+i*40,300,14,7); c.fill()
    text(c,price,0,90,88,RED)
    if extra:
        kk=max(0.01,back((t-extra[1])/0.3)); c.save(); c.translate(40,190); c.rotate(0.12); c.scale(kk,kk)
        c.set_source_rgb(*YEL); rr(c,-190,-46,380,80,14); c.fill(); text(c,extra[0],0,12,44,NAVY); c.restore()
    c.restore()

# ---------------- Reel A: Boss vs New Guy (trend copy) ----------------
def a0(c,t):  # payoff first: the quote + the stare
    kitchen(c,t); kev(c,330,1400,1.15,t,brow=eo(t/0.8)*0.9,look=(0.8,0.3),talking=False)
    dr(c,880,1420,0.55,t,mood="happy",look=(-0.8,-0.3)); hivis(c,880,1420,0.55)
    quotecard(c,800,820,0.72,t,0.0,"$1,200",rot=0.08)
    pop_text(c,"NEW GUY QUOTED",W/2,250,80,WHITE,t,0.05); pop_text(c,"$1,200 FOR A TAP",W/2,350,80,YEL,t,0.2)
def a1(c,t):
    kitchen(c,t); kev(c,W/2-60,1420,1.25,t,look=(0.6,0.2)); tag(c,"COOGEE · DAY ONE",W/2,250,t,0.0,col=NAVY,fg=YEL)
def a2(c,t):
    kitchen(c,t); talk(True); s=0.95+0.03*math.sin(t*10); dr(c,W/2,1380,s,t,mood="happy",look=(-0.5,-0.4),squash=0.15*math.sin(t*14)); hivis(c,W/2,1380,s)
    quotecard(c,W/2+290,760,0.7,t,0.2,"$1,200",rot=0.1)
def a3(c,t):
    kitchen(c,t); kev(c,W/2,1480,1.55,t,brow=eo(t/0.5),look=(0.7,0.2))
    if t>0.7: pop_text(c,"...A TAP WASHER?",W/2,280,84,WHITE,t,0.7)
def a4(c,t):
    kitchen(c,t); talk(True); dr(c,W/2-120,1380,0.9,t,mood="talk",look=(0.6,-0.5)); hivis(c,W/2-120,1380,0.9,tilt=0.35+0.1*math.sin(t*6))
    quotecard(c,W/2+250,780,0.75,t,0.0,"$1,200",extra=("+ VIBE FEE",0.6),rot=0.1)
def a5(c,t):
    kitchen(c,t); kev(c,330,1460,1.1,t,brow=0.3,look=(0.9,0.0))
    pricetag(c,W/2+200,700,0.75,t,0.4,"$150–$350",rot=-0.05)
    tag(c,"Most jobs: about $200",W/2+180,900,t,1.0,col=WHITE,fg=NAVY,size=38)
    strip(c,"Dripping tap repair, fair price in Sydney","$150–$350",t,1.5)
def a6(c,t):
    kitchen(c,t); talk(True); dr(c,W/2,1400,0.75,t,mood="shock",look=(-0.6,-0.2),squash=0.1*math.sin(t*20)); hivis(c,W/2,1400,0.75,tilt=0.6)
    sweat(c,W/2,980,t)
def a7(c,t):
    kitchen(c,t); kev(c,W/2+120,1480,1.4,t,point=eo(t/0.35),look=(-0.9,0.1))
def a8(c,t):  # wait, what?
    kitchen(c,t); hop=abs(math.sin(t*9))*40*(1-clamp(t/1.2))
    x=-200+eo(t/0.5)*(W/2+40+200); talk(True)
    dr(c,x,1380-hop,0.85,t,mood="happy",look=(0.3,-0.4),wave=1.0); hivis(c,x,1380-hop,0.85,hat=False)
    plunger(c,x-10,cy(1380-hop,0.85)-300*0.85,0.85,rot=0.15*math.sin(t*5))
    kev(c,170,1560,0.75,t,palm=clamp((t-0.9)/0.4),talking=False)
    if t>0.6: pop_text(c,"GOT IT, BOSS!",W/2,280,96,YEL,t,0.6,rot=-0.04)
def a9(c,t):
    talk(False); endcard(c,t,"KNOW THE FAIR PRICE.","SNAP IT."); pop_text(c,"$1,200 OR $200?",W/2,250,96,YEL,t,0.2)
REEL_A=dict(tempo=1.1,name='jan-A-boss-vs-new-guy-dripping-tap',scenes=[
    (1.3,a0,WHITE,None,None),(1.5,a1,WHITE,'jan-A-kev/K1','kev'),(1.2,a2,WHITE,'jan-A/D1','drip'),(1.4,a3,WHITE,'jan-A-kev/K2','kev'),
    (1.4,a4,WHITE,'jan-A/D2','drip'),(2.6,a5,WHITE,'jan-A-kev/K3','kev'),(1.4,a6,WHITE,'jan-A/D3','drip'),(1.2,a7,WHITE,'jan-A-kev/K4','kev'),
    (2.0,a8,WHITE,'jan-A/D4','drip'),(1.9,a9,NAVY,None,None)],
    sfx={0:[(0.05,'whoosh'),(0.3,'scratch')],1:[(0.1,'pop')],2:[(0.2,'chime')],3:[(0.3,'boing')],4:[(0.6,'stamp')],5:[(0.4,'pop'),(1.5,'whoosh')],6:[(0.2,'boing')],7:[(0.2,'swish')],8:[(0.0,'bounce'),(0.9,'stamp')],9:[(0.2,'chime')]})

# ---------------- Reel B: Fix It in 60, sliding door track ----------------
def apartment(c,t,open_=0.0):
    grad(c,(0.97,0.95,0.9),(0.9,0.86,0.8))
    grad_win(c,120,330,840,900,t)  # the view through the glass
    c.set_source_rgb(0.35,0.37,0.42); c.set_line_width(22); c.rectangle(120,330,840,900); c.stroke()
    px=540+open_*400; c.set_source_rgba(0.8,0.92,1,0.35); c.rectangle(px,340,410,880); c.fill()
    c.set_source_rgb(0.35,0.37,0.42); c.set_line_width(16); c.rectangle(px,340,410,880); c.stroke()
    c.set_source_rgb(0.2,0.2,0.24); rr(c,px+30,700,22,150,10); c.fill()
    c.set_source_rgba(1,1,1,0.35); c.move_to(px+60,380); c.line_to(px+160,380); c.line_to(px+40,640); c.close_path(); c.fill()
    c.set_source_rgb(0.62,0.48,0.32); c.rectangle(0,1240,W,H); c.fill()
    c.set_source_rgb(0.5,0.52,0.56); c.rectangle(100,1225,880,22); c.fill()
def track(c,t,clean=0.0,sparkle=0.0,earring=True,foam=0.0):
    grad(c,(0.62,0.48,0.32),(0.45,0.33,0.22))
    c.set_source_rgb(0.7,0.72,0.76); rr(c,-20,560,W+40,520,20); c.fill()
    c.set_source_rgb(0.5,0.52,0.56)
    for yy in (640,820,1000): c.rectangle(-20,yy,W+40,24); c.fill()
    cx=W*clean; rnd=random.Random(5); c.save(); c.rectangle(cx,560,W,520); c.clip()
    for i in range(700):
        xx=rnd.random()*W; yy=600+rnd.random()*450; c.set_source_rgb(*[v*(0.85+0.25*rnd.random()) for v in SAND]); c.arc(xx,yy,3+rnd.random()*7,0,2*math.pi); c.fill()
    for i in range(10):
        c.save(); c.translate(rnd.random()*W,620+rnd.random()*400); c.rotate(rnd.random()*6); c.set_source_rgb(0.55,0.45,0.2); c.scale(1,0.35); c.arc(0,0,40,0,2*math.pi); c.restore(); c.fill()
    c.restore()
    if earring:
        ex,ey=640,820; c.set_source_rgb(0.95,0.75,0.2); c.set_line_width(12); c.new_path(); c.arc(ex,ey,40,0,2*math.pi); c.stroke()
        if sparkle>0:
            for a in range(4):
                c.save(); c.translate(ex+30,ey-40); c.rotate(a*math.pi/2+t*2); c.set_source_rgba(1,1,1,sparkle); c.move_to(0,0); c.line_to(10,-70*sparkle); c.line_to(-10,-70*sparkle); c.close_path(); c.fill(); c.restore()
    if foam>0:
        rnd=random.Random(7)
        for i in range(60):
            c.set_source_rgba(1,1,1,0.8*foam); c.arc(rnd.random()*W,600+rnd.random()*450,10+rnd.random()*26,0,2*math.pi); c.fill()
def nozzle(c,x,y):
    c.set_source_rgb(0.25,0.25,0.3); c.new_path(); c.move_to(x,y); c.line_to(x+70,y-30); c.line_to(x+260,y-420); c.line_to(x+200,y-450); c.line_to(x+10,y-60); c.close_path(); c.fill()
    c.set_source_rgb(*RED); rr(c,x+180,y-700,90,300,30); c.fill()
def toothbrush(c,x,y,rot):
    c.save(); c.translate(x,y); c.rotate(rot); c.set_source_rgb(*BLUE); rr(c,-20,-460,40,420,20); c.fill()
    c.set_source_rgb(1,1,1); rr(c,-40,-40,80,70,10); c.fill(); c.set_source_rgb(0.4,0.8,1)
    for i in range(5): c.rectangle(-34+i*15,20,8,40); c.fill()
    c.restore()
def spraycan(c,x,y,t,on):
    c.save(); c.translate(x,y); c.set_source_rgb(0.92,0.93,0.96); rr(c,-80,-380,160,380,30); c.fill(); c.set_source_rgb(*BLUE); rr(c,-80,-300,160,170,10); c.fill()
    text(c,"SILICONE",0,-205,34,WHITE); text(c,"spray",0,-160,30,YEL,"Archivo Medium"); c.set_source_rgb(*DGREY); rr(c,-35,-440,70,70,10); c.fill(); c.restore()
    if on:
        rnd=random.Random(int(t*30))
        for i in range(40):
            d=rnd.random(); c.set_source_rgba(1,1,1,0.7*(1-d)); c.arc(x-40-d*420,y-420+rnd.uniform(-1,1)*d*160,4+d*10,0,2*math.pi); c.fill()
def b0(c,t):  # payoff first: glide, then the stuck door, then the sand
    if t<1.1:
        apartment(c,t,open_=eo(t/0.7)*0.9); x=640+eo(t/0.7)*230; dr(c,x,1380,0.7,t,mood="happy",look=(0.6,-0.4)); shades(c,x,1380,0.7)
        pop_text(c,"ONE FINGER.",W/2,250,100,WHITE,t,0.0,shadow=NAVY)
    elif t<2.4:
        tt=t-1.1; jud=8*math.sin(tt*40); apartment(c,t,open_=0.02+0.01*math.sin(tt*40))
        talk(True); dr(c,520+jud,1380,0.75,t,mood="angry",look=(0.8,0),squash=0.35*abs(math.sin(tt*8))); sweat(c,520,1000,t)
        pop_text(c,"BUT YOURS?",W/2,250,100,YEL,t,1.1,shadow=NAVY)
    else:
        track(c,t); pop_text(c,"IT'S FULL OF BONDI",W/2,300,90,WHITE,t,2.4,shadow=NAVY)
def b1(c,t):
    cl=eo(t/max(0.1,2.2)); track(c,t,clean=cl,earring=False); nozzle(c,W*cl-30,820)
    pop_text(c,"STEP 1",W/2,250,90,WHITE,t,0,shadow=NAVY); tag(c,"VACUUM THE TRACK",W/2,370,t,0.15)
def b2(c,t):
    track(c,t,clean=0.45,sparkle=eo((t-0.2)/0.3)); c.save(); c.set_source_rgba(0,0,0,0.25); c.paint(); c.restore()
    c.save(); c.translate(640,820); c.scale(1+0.6*eo(t/0.4),1+0.6*eo(t/0.4)); c.translate(-640,-820); track(c,t,clean=0.45,sparkle=1.0) if False else None; c.restore()
    pop_text(c,"WAIT...",W/2,250,90,WHITE,t,0,shadow=NAVY); pop_text(c,"IS THAT AN EARRING?!",W/2,420,82,YEL,t,0.5,rot=-0.04)
    talk(True); dr(c,220,1620,0.5,t,mood="shock",look=(0.8,-0.8))
def b3(c,t):
    track(c,t,clean=1.0,earring=False,foam=clamp(1-t/3)); toothbrush(c,300+math.sin(t*14)*160,860,0.5+0.1*math.sin(t*14))
    pop_text(c,"STEP 2",W/2,250,90,WHITE,t,0,shadow=NAVY); tag(c,"SOAPY WATER + OLD TOOTHBRUSH",W/2,370,t,0.15,size=40)
    if t>1.6: tag(c,"Scrub. Rinse. Dry.",W/2,1180,t,1.6,col=NAVY,fg=YEL)
def b4(c,t):
    track(c,t,clean=1.0,earring=False); spraycan(c,W-220,1220,t,0.3<t<1.6)
    pop_text(c,"STEP 3",W/2,250,90,WHITE,t,0,shadow=NAVY); tag(c,"SILICONE SPRAY FOR TRACKS",W/2,370,t,0.15,size=40)
def b5(c,t):
    apartment(c,t,open_=eo(t/0.6)*0.9); x=640+eo(t/0.6)*230; dr(c,x,1380,0.7,t,mood="happy",look=(0.6,-0.4)); shades(c,x,1380,0.7)
    flash(c,t,0.62,0.12); pop_text(c,"SMOOTH.",W/2,260,120,YEL,t,0.6,shadow=NAVY)
def b6(c,t):
    grad(c,BLUE,NAVY); rays(c,W/2,700,t,a=0.08)
    pop_text(c,"STILL STICKING?",W/2,260,90,WHITE,t,0); tag(c,"Worn rollers or a bent track",W/2,380,t,0.4,col=WHITE,fg=NAVY,size=40)
    pricetag(c,W/2,680,1.0,t,0.8,"$150–$600")
    strip(c,"Sliding door repair, Sydney price guide","$150–$600",t,1.4)
def b7(c,t): talk(False); endcard(c,t,"STUCK DOOR?","SNAP IT."); pop_text(c,"IS YOURS FULL OF SAND?",W/2,250,72,YEL,t,0.2)
REEL_B=dict(tempo=1.25,name='jan-B-fix-it-in-60-sliding-door',scenes=[
    (3.6,b0,WHITE,'jan-B/B1','drip'),(2.4,b1,WHITE,'jan-B/B2','drip'),(1.8,b2,WHITE,'jan-B/B3','drip'),(3.4,b3,WHITE,'jan-B/B4','drip'),
    (2.6,b4,WHITE,'jan-B/B5','drip'),(1.6,b5,WHITE,'jan-B/B6','drip'),(5.4,b6,NAVY,'jan-B/B7','drip'),(1.9,b7,NAVY,None,None)],
    sfx={0:[(0.05,'slide'),(0.7,'ding'),(1.2,'creak'),(2.4,'whoosh')],1:[(0.0,'vacuum')],2:[(0.3,'chime')],3:[(0.0,'trim')],4:[(0.3,'spray')],5:[(0.1,'slide'),(0.62,'ding')],6:[(0.8,'pop'),(1.4,'whoosh')],7:[(0.2,'chime')]})

# ---------------- Reel C: Quoted vs Fair, $20,000 vs $0 ----------------
SRC="Story: Yahoo News Australia, 3 Sep 2026"
def credit(c): text(c,SRC,W/2,1350,30,WHITE,"Archivo Medium",alpha=0.85)
def backyard(c,t,brown=0.0):
    grad(c,(0.5,0.78,1),(0.85,0.94,1)); c.set_source_rgb(0.7,0.36,0.26); c.rectangle(0,420,W,520); c.fill()
    c.set_source_rgba(0,0,0,0.1); c.set_line_width(3)
    for yy in range(420,940,36): c.new_path(); c.move_to(0,yy); c.line_to(W,yy); c.stroke()
    c.set_source_rgb(1,1,1); rr(c,150,520,260,220,8); c.fill(); c.set_source_rgb(*SKY); rr(c,165,535,230,190,6); c.fill()
    c.set_source_rgb(0.25,0.25,0.3); c.rectangle(0,380,W,50); c.fill()
    c.set_source_rgb(0.76,0.6,0.42); c.rectangle(0,940,W,240); c.fill(); c.set_source_rgba(0,0,0,0.12)
    for xx in range(0,W,90): c.rectangle(xx,940,4,240); c.fill()
    pc=tuple(a*(1-brown)+b*brown for a,b in zip((0.2,0.7,0.95),(0.42,0.33,0.18)))
    c.set_source_rgb(0.92,0.92,0.95); rr(c,40,1180,W-80,330,30); c.fill(); c.set_source_rgb(*pc); rr(c,70,1200,W-140,290,24); c.fill()
    for i in range(4):
        c.new_path(); c.set_source_rgba(1,1,1,0.3); yy=1240+i*60+math.sin(t*2+i)*6; c.move_to(80,yy)
        for x in range(80,W-80,60): c.line_to(x,yy+math.sin(x*0.02+t*3)*8)
        c.set_line_width(5); c.stroke()
    if brown>0.3:
        rnd=random.Random(int(t*6))
        for i in range(8): c.set_source_rgba(0.3,0.22,0.1,0.8); c.arc(100+rnd.random()*(W-200),1220+rnd.random()*250,8+rnd.random()*14,0,2*math.pi); c.fill()
def longquote(c,t,t0):
    k=eo((t-t0)/1.2); L=200+k*900
    c.set_source_rgba(0,0,0,0.18); rr(c,W/2-150+10,520+10,300,L,8); c.fill(); c.set_source_rgb(1,1,1); rr(c,W/2-150,520,300,L,8); c.fill()
    c.set_source_rgb(0.85,0.87,0.92)
    for yy in range(600,int(520+L)-30,44): rr(c,W/2-110,yy,220,14,7); c.fill()
    text(c,"QUOTE",W/2,575,40,NAVY)
def c0(c,t):
    backyard(c,t); talk(True); dr(c,W/2,1420,0.75,t,mood="shock",look=(0,-0.8),squash=0.2*math.sin(t*12))
    sh=6*math.sin(t*60)*max(0,1-t*2); c.save(); c.translate(sh,0)
    pricetag(c,W/2,520,0.95,t,0.0,"$20,000",rot=-0.05,col=RED)
    if t>0.45: c.set_source_rgb(*NAVY); c.set_line_width(24); k=eo((t-0.45)/0.15); c.move_to(200,470); c.line_to(200+680*k,570); c.stroke()
    pop_text(c,"$0",W/2,860,230,YEL,t,0.65,shadow=NAVY,rot=-0.06); c.restore()
    tag(c,"FOR A BLOCKED DRAIN?!",W/2,250,t,0.1,col=NAVY,fg=YEL,size=52); credit(c)
def c1(c,t):
    backyard(c,t); longquote(c,t,0.2); talk(True); dr(c,220,1470,0.6,t,mood="shock",look=(0.6,-0.8))
    tag(c,"SYDNEY'S SOUTH-WEST",W/2,250,t,0.0,col=NAVY,fg=YEL); pop_text(c,"RIP UP THE ALFRESCO?",W/2,370,74,WHITE,t,0.6,shadow=NAVY); credit(c)
def c2(c,t):
    grad(c,(0.12,0.14,0.32),(0.03,0.04,0.12)); rays(c,W/2,800,t,a=0.05)
    k=card(c,110,640,W-220,360,WHITE,t,0.1)
    if k:
        c.set_source_rgb(*YEL); c.arc(260,820,80,0,2*math.pi); c.fill()
        c.save(); c.translate(260,820); c.rotate(-0.7); c.set_source_rgb(*NAVY); rr(c,-14,-60,28,120,10); c.fill(); c.arc(0,-62,30,0,2*math.pi); c.fill(); c.set_source_rgb(*YEL); rr(c,-12,-100,24,40,6); c.fill(); c.restore()
        text(c,"Luca Leonardi",620,790,58,NAVY,"Archivo Black"); text(c,"Nardi Plumbing",620,860,44,BLUE,"Archivo Medium"); text(c,"(as he told Yahoo News)",620,925,32,DGREY,"Archivo Medium")
        card_end(c,k)
    pop_text(c,"THEN A SECOND PLUMBER",W/2,300,74,WHITE,t,0,shadow=None); pop_text(c,"TOOK A LOOK",W/2,390,74,YEL,t,0.15,shadow=None)
def c3(c,t):
    grad(c,(0.85,0.72,0.55),(0.62,0.48,0.32))
    c.set_source_rgb(0.7,0.36,0.26); c.rectangle(60,300,330,300); c.fill(); c.set_source_rgb(0.25,0.25,0.3); c.move_to(30,300); c.line_to(225,170); c.line_to(420,300); c.close_path(); c.fill()
    c.set_source_rgb(*WHITE); c.set_line_width(56); c.move_to(225,600); c.line_to(225,860); c.line_to(420,860); c.line_to(420,1100); c.stroke()
    c.set_source_rgb(*NAVY); c.set_line_width(120); c.move_to(-50,1130); c.line_to(W+50,1130); c.stroke()
    tag(c,"HIS PIPE",560,860,t,0.2,col=WHITE,fg=NAVY,size=40)
    c.set_source_rgb(0.25,0.22,0.15)
    if t>0.8:
        k=back((t-0.8)/0.4); c.save(); c.translate(760,1130); c.scale(k,k)
        for i in range(7): c.arc(math.cos(i)*30,math.sin(i*1.7)*36,32,0,2*math.pi); c.fill()
        c.set_source_rgb(0.4,0.3,0.18); c.set_line_width(8)
        for i in range(6): c.new_path(); c.move_to(0,0); c.curve_to(60*math.cos(i),40*math.sin(i),90*math.cos(i+1),70,120*math.cos(i),60*math.sin(i)); c.stroke()
        c.restore(); tag(c,"BLOCKED HERE",760,990,t,1.0,col=RED,fg=WHITE,size=42)
    tag(c,"SYDNEY WATER'S MAIN",W/2,1280,t,0.5,col=YEL,fg=NAVY,size=44)
    pop_text(c,"NOT HIS PIPES",W/2,250,96,NAVY,t,0.0,shadow=WHITE)
def c4(c,t):
    grad(c,BLUE,NAVY); rays(c,W/2,800,t,a=0.08)
    a=eo(t/1.2)*2*math.pi*0.25; c.set_source_rgb(1,1,1); c.arc(W/2,700,230,0,2*math.pi); c.fill(); c.set_source_rgb(*NAVY); c.set_line_width(14); c.arc(W/2,700,230,0,2*math.pi); c.stroke()
    c.set_source_rgb(*YEL); c.move_to(W/2,700); c.arc(W/2,700,200,-math.pi/2,-math.pi/2+a); c.close_path(); c.fill()
    text(c,"15 MIN",W/2,730,90,NAVY); rr(c,W/2-40,430,80,40,10)
    if t>1.3: verdict(c,"OWNER PAID $0",GREEN,W/2,1130,t,1.3,size=96)
    pop_text(c,"SYDNEY WATER FIXED IT",W/2,280,76,WHITE,t,0.0)
def c5(c,t):  # wait, what?
    b=eo((t-0.3)/1.0); backyard(c,t,brown=b); talk(True)
    dr(c,W/2+40,1110,0.6,t,mood="shock" if t>0.8 else "happy",look=(0,0.6))
    c.set_source_rgb(*NAVY)
    if t>0.9: rr(c,W/2+40-36,cy(1110,0.6)-0.6*150,72,30,14); c.fill()
    pop_text(c,"...THE SEWAGE",W/2,260,96,WHITE,t,0.2,shadow=NAVY); pop_text(c,"WENT IN THE POOL",W/2,370,86,YEL,t,0.5,shadow=NAVY)
    if t>2.2: tag(c,"Sydney Water covered that too",W/2,520,t,2.2,col=WHITE,fg=NAVY,size=40)
    credit(c)
def c6(c,t):
    grad(c,BLUE,NAVY); confetti(c,t,40)
    pop_text(c,"BLOCKED DRAIN, SYDNEY",W/2,260,78,YEL,t,0,shadow=None)
    pricetag(c,W/2,600,1.0,t,0.25,"$200–$750"); tag(c,"Most jobs: about $350",W/2,850,t,0.8,col=WHITE,fg=NAVY,size=44)
    tag(c,"2nd opinion before anyone digs",W/2,970,t,1.6,col=YEL,fg=NAVY,size=42)
    strip(c,"Blocked drain, fair price in Sydney","$200–$750",t,2.2)
def c7(c,t):
    talk(False); endcard(c,t,"GOT A BIG QUOTE?","SNAP IT."); pop_text(c,"WOULD YOU HAVE DUG?",W/2,250,80,YEL,t,0.2)
REEL_C=dict(tempo=1.25,name='jan-C-quoted-vs-fair-20000-drain',scenes=[
    (2.4,c0,WHITE,'jan-C/C1','drip'),(2.8,c1,WHITE,'jan-C/C2','drip'),(3.0,c2,NAVY,'jan-C/C3','drip'),(3.0,c3,WHITE,'jan-C/C4','drip'),
    (3.6,c4,NAVY,'jan-C/C5','drip'),(3.6,c5,WHITE,'jan-C/C6','drip'),(5.4,c6,NAVY,'jan-C/C7','drip'),(1.9,c7,NAVY,None,None)],
    sfx={0:[(0.05,'chime'),(0.45,'swish'),(0.65,'ding')],1:[(0.2,'slide')],2:[(0.1,'whoosh')],3:[(0.8,'burp')],4:[(0.0,'tap'),(1.3,'stamp')],5:[(0.3,'burp'),(0.9,'boing')],6:[(0.25,'pop'),(2.2,'whoosh')],7:[(0.2,'chime')]})

# ---------------- Reel D: Snap It. Fixed. floor sanding ----------------
def floor(c,t,done=0.0,gloss=0.0,sander=None):
    grad(c,(0.96,0.94,0.9),(0.86,0.82,0.76))
    c.set_source_rgb(0.92,0.9,0.86); c.rectangle(0,300,W,420); c.fill()
    c.set_source_rgb(0.4,0.25,0.3); rr(c,W/2-120,320,240,380,10); c.fill()
    for i,col in enumerate([(0.9,0.3,0.3),(0.3,0.6,0.9),(0.95,0.8,0.3),(0.4,0.75,0.4)]):
        c.set_source_rgba(*col,0.85); c.rectangle(W/2-90+(i%2)*95,350+(i//2)*120,85,105); c.fill()
    # floorboards in perspective
    vy=700; rnd=random.Random(2)
    for i in range(-10,11):
        x0=W/2+i*30; x1=W/2+i*260
        c.new_path(); c.move_to(x0,vy); c.line_to(x0+30,vy); c.line_to(x1+260,H); c.line_to(x1,H); c.close_path()
        g=OLDWOOD if True else TIMBER; c.set_source_rgb(*[v*(0.9+0.15*rnd.random()) for v in g]); c.fill()
    c.save(); c.new_path(); c.move_to(0,H); c.line_to(0,H-(H-vy)*done); c.line_to(W,H-(H-vy)*done); c.line_to(W,H); c.close_path(); c.clip()
    rnd=random.Random(2)
    for i in range(-10,11):
        x0=W/2+i*30; x1=W/2+i*260
        c.new_path(); c.move_to(x0,vy); c.line_to(x0+30,vy); c.line_to(x1+260,H); c.line_to(x1,H); c.close_path()
        c.set_source_rgb(*[v*(0.9+0.12*rnd.random()) for v in TIMBER]); c.fill_preserve(); c.set_source_rgba(0.4,0.25,0.1,0.35); c.set_line_width(3); c.stroke()
    if gloss>0:
        g=cairo.LinearGradient(0,vy,0,H); g.add_color_stop_rgba(0,1,1,1,0); g.add_color_stop_rgba(0.5,1,1,1,0.35*gloss); g.add_color_stop_rgba(1,1,1,1,0)
        c.set_source(g); c.move_to(W/2-60,vy); c.line_to(W/2+60,vy); c.line_to(W/2+400,H); c.line_to(W/2-400,H); c.close_path(); c.fill()
    c.restore()
    if done<1:  # scratches on the old part
        c.set_source_rgba(0.3,0.3,0.3,0.5); c.set_line_width(3); rnd=random.Random(9)
        for i in range(40):
            yy=vy+rnd.random()*(H-vy)*(1-done); xx=rnd.random()*W
            if yy<H-(H-vy)*done: c.new_path(); c.move_to(xx,yy); c.line_to(xx+rnd.uniform(-60,60),yy+rnd.uniform(-10,10)); c.stroke()
    if sander is not None:
        y=H-(H-vy)*sander; s=0.5+0.8*(y-vy)/(H-vy)
        c.save(); c.translate(W/2,y); c.scale(s,s)
        c.set_source_rgb(0.15,0.15,0.18); rr(c,-260,-120,520,170,30); c.fill(); c.set_source_rgb(*RED); rr(c,-240,-220,480,120,26); c.fill()
        c.set_source_rgb(0.2,0.2,0.25); c.set_line_width(26); c.move_to(0,-220); c.line_to(0,-520); c.stroke(); rr(c,-120,-560,240,50,20); c.fill()
        rnd=random.Random(int(t*20))
        for i in range(30): c.set_source_rgba(0.9,0.8,0.6,0.5); c.arc(rnd.uniform(-300,300),rnd.uniform(-200,80),6+rnd.random()*14,0,2*math.pi); c.fill()
        c.restore()
def d0(c,t):
    k=eo(t/2.2); floor(c,t,done=k,sander=k); pop_text(c,"ONE PASS.",W/2,250,110,NAVY,t,0.0,shadow=WHITE)
    if t>1.2: tag(c,"100 YEARS OF GRIME",W/2,380,t,1.2,col=NAVY,fg=YEL)
def d1(c,t):
    floor(c,t,done=0.0); talk(True); dr(c,W/2,1450,0.7,t,mood="angry",look=(0,0.8))
    tag(c,"PADDINGTON TERRACE",W/2,250,t,0.0,col=NAVY,fg=YEL); pop_text(c,"GREY + SCRATCHED",W/2,380,84,NAVY,t,0.4,shadow=WHITE)
def d2(c,t):
    floor(c,t,done=0.0); c.save(); c.set_source_rgba(0,0,0,0.35); c.paint(); c.restore()
    c.set_source_rgb(0.05,0.07,0.2); c.set_line_width(40); rr(c,W/2-300,900-540,600,1080,70); c.stroke()
    c.set_source_rgb(1,1,1); c.set_line_width(4)
    for gx in (W/2-100,W/2+100): c.new_path(); c.move_to(gx,380); c.line_to(gx,1420); c.stroke()
    flash(c,t,0.5,0.15); pop_text(c,"SNAP IT.",W/2,250,130,YEL,t,0.1)
def d3(c,t):
    floor(c,t,done=1.0,gloss=eo(t/1.8)); n=min(3,int(t/0.8)+1)
    pop_text(c,"FIXED.",W/2,250,120,GREEN,t,0.0,shadow=WHITE)
    for i in range(n): tag(c,f"COAT {i+1}",W/2-260+i*260,400,t,i*0.8,col=NAVY,fg=YEL,size=44)
def d4(c,t):  # wait, what?
    floor(c,t,done=1.0,gloss=1.0); x=-150+eo(t/1.0)*(W+260); talk(True)
    if t<1.0:
        c.save(); c.translate(x,1350); c.rotate(-0.15); c.translate(-x,-1350); dr(c,x,1350,0.6,t,mood="happy",look=(1,0),wave=1.0); c.restore()
        c.set_source_rgb(1,1,1); rr(c,x-60,1350+40,50,36,16); c.fill(); rr(c,x+10,1350+40,50,36,16); c.fill()
    else:
        flash(c,t,1.0,0.1); sh=10*math.sin(t*50)*max(0,1-(t-1)*3); c.save(); c.translate(sh,0); floor(c,t,done=1.0,gloss=1.0); c.restore()
        pop_text(c,"BONK!",W-260,1000,130,RED,t,1.0,shadow=WHITE,rot=0.2)
        for i in range(5):
            a=t*4+i*1.25; c.set_source_rgb(*YEL); c.arc(W-160+math.cos(a)*80,1150+math.sin(a)*30,14,0,2*math.pi); c.fill()
    pop_text(c,"WHEEE!",W/2,300,130,YEL,t,0.0,shadow=NAVY,rot=-0.05)
def d5(c,t):
    grad(c,BLUE,NAVY); confetti(c,t,40)
    pop_text(c,"FLOOR SANDING, SYDNEY",W/2,260,76,YEL,t,0,shadow=None); tag(c,"One room, about 20 m²",W/2,380,t,0.3,col=WHITE,fg=NAVY,size=40)
    pricetag(c,W/2,640,1.0,t,0.5,"$600–$2,000"); tag(c,"Most: about $1,000",W/2,890,t,1.1,col=WHITE,fg=NAVY,size=44)
    strip(c,"Sand + polish one room, fair price in Sydney","$600–$2,000",t,1.8)
def d6(c,t): talk(False); endcard(c,t,"FLOORS LOOKING TIRED?","SNAP IT."); pop_text(c,"POLISH IT OR CARPET IT?",W/2,250,72,YEL,t,0.2)
REEL_D=dict(tempo=1.15,name='jan-D-snap-it-fixed-floor-sanding',scenes=[
    (2.6,d0,WHITE,'jan-D/F1','drip'),(2.4,d1,WHITE,'jan-D/F2','drip'),(1.2,d2,WHITE,None,None),(2.6,d3,WHITE,'jan-D/F3','drip'),
    (2.0,d4,WHITE,'jan-D/F4','drip'),(5.6,d5,NAVY,'jan-D/F5','drip'),(1.9,d6,NAVY,None,None)],
    sfx={0:[(0.0,'vacuum'),(1.6,'ding')],1:[(0.4,'scratch')],2:[(0.5,'shutter')],3:[(0.0,'swish'),(0.8,'swish'),(1.6,'swish'),(1.8,'ding')],4:[(0.0,'slide'),(1.0,'stamp'),(1.05,'boing')],5:[(0.5,'pop'),(1.8,'whoosh')],6:[(0.2,'chime')]})
REELS={'A':REEL_A,'B':REEL_B,'C':REEL_C,'D':REEL_D}

# ---------------- build ----------------
def build(key,mode):
    global KENV
    R=REELS[key]; sc=R['scenes']; lines={}
    for _,_,_,v,_ in sc:
        if v: lines[v]=json.load(open(os.path.join(HERE,'voice','requests',v.split('/')[0]+'.json')))['lines'][v.split('/')[1]]
    paths={i:os.path.join(V,v+'.mp3') for i,(_,_,_,v,_) in enumerate(sc) if v and os.path.exists(os.path.join(V,v+'.mp3'))}
    tempo=R.get('tempo',1.0); os.makedirs('/tmp/janvo',exist_ok=True)
    for i,p0 in list(paths.items()):  # trim silences and tighten the pace (pitch kept)
        q=f"/tmp/janvo/{key}_{i}.wav"
        subprocess.run(["ffmpeg","-y","-loglevel","error","-i",p0,"-af",f"silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo={tempo}",q],check=True); paths[i]=q
    vd={i:w53.dur(p) for i,p in paths.items()}
    base=[(d,f,b) for d,f,b,_,_ in sc]
    if paths: base=fit(base,vd,pad=0.3)
    starts=[];T=0
    for d,_,_ in base: starts.append(T); T+=d
    evs=[(starts[i]+0.15,vd.get(i,base[i][0]*0.8),w53.caption_words(lines[v])) for i,(_,_,_,v,_) in enumerate(sc) if v]
    n=int(T*FPS)+2; envs={'drip':np.zeros(n),'kev':np.zeros(n)}
    if paths:
        for i,p in paths.items():
            a=load_audio(p); hop=44100//FPS; e=envs[sc[i][4]]
            for j in range(len(a)//hop):
                k=int((starts[i]+0.15)*FPS)+j
                if k<n: e[k]=max(e[k],np.sqrt(np.mean(a[j*hop:(j+1)*hop]**2)))
        for k_,e in envs.items():
            if e.max()>0: e[:]=np.convolve(np.clip(e/(np.percentile(e[e>0],95)+1e-9),0,1),[0.25,0.5,0.25],'same')
    else:  # no voice: gentle talking motion on the speaker's scenes
        for i,(_,_,_,v,who) in enumerate(sc):
            if v:
                a=int(starts[i]*FPS); b=int((starts[i]+base[i][0]*0.8)*FPS); envs[who][a:b]=0.35+0.35*np.abs(np.sin(np.arange(b-a)*0.9))
    D.ENV=envs['drip']; D.FPS_=FPS; KENV=envs['kev']
    def wrapf(i,f,d):
        cam=w53.camera(i,f,d)
        def g(c,t):
            D.OFF=starts[i]; GT[0]=starts[i]+t; cam(c,t)
            if evs: w53.captions(c,starts[i]+t,evs)
            grade(c,starts[i]+t)
        return g
    scenes=[(d,wrapf(i,f,d),b) for i,(d,f,b) in enumerate(base)]
    os.makedirs(OUTD,exist_ok=True)
    if mode=='stills':
        from PIL import Image
        ims=[]
        for i,(d,_,_) in enumerate(scenes):
            for frac in (0.25,0.8):
                still(scenes,starts[i]+d*frac,'/tmp/s.png'); ims.append(Image.open('/tmp/s.png').resize((216,384)).copy())
        cols=8; rows=(len(ims)+cols-1)//cols; o=Image.new('RGB',(224*cols,392*rows),'white')
        for i,im in enumerate(ims): o.paste(im,((i%cols)*224,(i//cols)*392))
        o.save(f'{OUTD}/st_jan_{key}.png'); print(key,'stills',round(T,1),'s'); return
    out=f"{OUTD}/{R['name']}.mp4"; tmp=out.replace('.mp4','_v.tmp.mp4')
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p",tmp],stdin=subprocess.PIPE)
    for k in range(int(round(T*FPS))): p.stdin.write(bytes(frame(scenes,starts,k/FPS,False).get_data()))
    p.stdin.close(); p.wait()
    wav=out.replace('.mp4','.wav'); w53.mix(T,starts,paths,R['sfx'],wav)
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",tmp,"-i",wav,"-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",out],check=True)
    os.remove(tmp); os.remove(wav); print(key,out,round(T,1),'s, voice clips:',len(paths))
if __name__=="__main__":
    for k in sys.argv[2:]: build(k,sys.argv[1])
