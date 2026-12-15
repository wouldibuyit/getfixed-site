import sys
from engine import *

# ---------- Reel A: Don't DIY this ----------
def a1(c,t):
    logo(c)
    headline(c,["IT'S ILLEGAL","TO DO THIS","IN YOUR","OWN HOME."],600,140,t,cols=[WHITE,WHITE,YEL,YEL],shadow=NAVY)
    para(c,"Yes, even if you own it. (NSW)",1260,52,SOFT,t,0.7)
def a2(c,t):
    logo(c)
    # a power point drawing
    k=max(0.01,eo(t/0.35)); c.save(); c.translate(W/2,620); c.scale(k,k)
    c.set_source_rgb(*WHITE); rr(c,-210,-210,420,420,50); c.fill()
    c.set_source_rgb(*NAVY)
    for dx in (-70,70):
        c.save(); c.translate(dx,-30); c.rotate(0.6 if dx<0 else -0.6); rr(c,-12,-45,24,90,8); c.fill(); c.restore()
    rr(c,-12,40,24,80,8); c.fill(); c.restore()
    if t>0.5: cross(c,W/2+200,440,170,RED)
    headline(c,["CHANGING A","POWER POINT"],1000,110,t,0.2)
    para(c,"Any electrical wiring needs a licensed electrician in NSW. That includes swapping a power point or a light switch.",1250,48,SOFT,t,0.6)
def a3(c,t):
    logo(c,dark=True)
    para(c,"Get caught and it's a fine of up to",560,58,NAVY,t,0,"Archivo Black",maxw=900)
    headline(c,["$22,000"],860,230,t,0.3,cols=[NAVY],shadow=WHITE)
    para(c,"Plus your insurance may not pay out if it causes a fire.",1060,52,NAVY,t,0.8)
def a4(c,t):
    logo(c)
    headline(c,["WHAT YOU","CAN DO"],420,120,t,cols=[WHITE,YEL])
    items=["Fix a dripping tap","Replace a showerhead","Change a light bulb","Reset the safety switch"]
    for i,s in enumerate(items):
        k=card(c,110,640+i*170,W-220,140,WHITE,t,0.4+i*0.25)
        if k:
            tick(c,200,640+i*170+70,70,GREEN); text(c,s,270,640+i*170+88,50,NAVY,"Archivo Black","l"); card_end(c,k)
def a5(c,t): endcard(c,t,"ALWAYS CHECK THE LICENCE.","WE DO IT FOR YOU.")
A=[(3.0,a1,BLUE),(3.6,a2,NAVY),(2.8,a3,YEL),(4.2,a4,BLUE),(2.4,a5,NAVY)]

# ---------- Reel B: Fix it in 30 seconds (safety switch) ----------
def b1(c,t):
    logo(c)
    headline(c,["POWER","KEEPS","TRIPPING?"],620,170,t,cols=[WHITE,WHITE,YEL],shadow=NAVY)
    para(c,"Try this before you call anyone.",1180,56,SOFT,t,0.6)
def bstep(n,title,sub,bg_dark=True):
    def f(c,t):
        logo(c,dark=not bg_dark)
        col=WHITE if bg_dark else NAVY
        text(c,f"STEP {n}",W/2,660,64,YEL if bg_dark else BLUE,alpha=eo(t/0.3))
        ls=wrap(c,title,120,"Archivo Black",920)
        headline(c,ls,840,120,t,0.1,cols=[col]*len(ls))
        para(c,sub,840+len(ls)*118+60,50,SOFT if bg_dark else NAVY,t,0.5)
    return f
def b5(c,t):
    logo(c)
    headline(c,["STILL","TRIPS?"],520,150,t,cols=[WHITE,YEL])
    para(c,"If it trips with nothing plugged in, it's the wiring. That's a job for a licensed electrician.",900,54,SOFT,t,0.4)
    k=card(c,110,1240,W-220,170,YEL,t,1.0)
    if k:
        text(c,"Fair price in Sydney",W/2,1300,40,NAVY,"Archivo Medium"); text(c,"$150–$600",W/2,1385,80,NAVY); card_end(c,k)
def b6(c,t): endcard(c,t)
B=[(2.8,b1,BLUE),(2.6,bstep(1,"Unplug everything","Turn off every appliance at the wall."),NAVY),
   (2.6,bstep(2,"Reset the switch","Flip the safety switch back up at your switchboard.",False),YEL),
   (2.8,bstep(3,"Plug in one at a time","Wait a few seconds between each one."),NAVY),
   (2.8,bstep(4,"It trips? Found it.","That appliance is the culprit. Get it checked or replaced.",False),YEL),
   (4.0,b5,BLUE),(2.4,b6,NAVY)]

# ---------- Reel C: What is it? (efflorescence) ----------
def bricks(c,y0,h,fuzz):
    import random; rnd=random.Random(4)
    bw,bh=200,84
    for r in range(int(h/bh)+1):
        off=0 if r%2==0 else -bw/2
        for i in range(-1,7):
            x=off+i*bw; y=y0+r*bh
            sh=0.55+rnd.random()*0.15
            c.set_source_rgb(0.62*sh/0.6,0.30*sh/0.6,0.22*sh/0.6); rr(c,x+6,y+6,bw-12,bh-12,8); c.fill()
    if fuzz>0:
        rnd=random.Random(9)
        for _ in range(260):
            x=rnd.random()*W; y=y0+h*0.25+rnd.random()*h*0.6
            r=8+rnd.random()*34; c.set_source_rgba(1,1,1,0.55*fuzz*rnd.random()); c.arc(x,y,r,0,2*math.pi); c.fill()
def c1(c,t):
    bricks(c,0,H,1.0)
    c.set_source_rgba(*NAVY,0.35); c.rectangle(0,0,W,H); c.fill()
    logo(c)
    headline(c,["WHAT IS","THIS?"],760,190,t,cols=[WHITE,YEL],shadow=NAVY)
    para(c,"White powder on your brick wall. Common all over Sydney.",1120,54,WHITE,t,0.5)
def c2(c,t):
    bricks(c,0,H,1.0); c.set_source_rgba(*NAVY,0.5); c.rectangle(0,0,W,H); c.fill(); logo(c)
    text(c,"Pause and guess 👇" if False else "Pause and guess.",W/2,620,70,WHITE)
    n=3-int(t/0.8)
    if n>0:
        k=max(0.01,back((t%0.8)/0.3)); c.save(); c.translate(W/2,1000); c.scale(k,k); text(c,str(n),0,0,380,YEL); c.restore()
def c3(c,t):
    logo(c,dark=True)
    para(c,"It's called",470,60,NAVY,t,0,"Archivo Black")
    headline(c,["EFFLOR-","ESCENCE"],700,170,t,0.2,cols=[NAVY,NAVY],shadow=WHITE)
    para(c,"Salt left behind when water moves through the brick and dries on the surface.",1080,54,NAVY,t,0.7)
def c4(c,t):
    logo(c)
    headline(c,["HARMLESS.","BUT..."],480,140,t,cols=[WHITE,YEL])
    para(c,"It means water is getting into the wall. Leaking gutters, a broken downpipe or rising damp.",820,54,SOFT,t,0.4)
    k=card(c,110,1200,W-220,200,YEL,t,1.2)
    if k:
        text(c,"Fix the water first.",W/2,1285,56,NAVY); text(c,"Then brush it off dry.",W/2,1360,46,NAVY,"Archivo Medium"); card_end(c,k)
def c5(c,t): endcard(c,t,"NOT SURE WHAT IT IS?","SNAP IT.")
C=[(3.0,c1,NAVY),(2.6,c2,NAVY),(3.4,c3,YEL),(4.4,c4,BLUE),(2.4,c5,NAVY)]

# ---------- Reel D: Fair Price Friday (blocked drain) ----------
def d1(c,t):
    logo(c)
    k=back(t/0.35)
    if k>0.01:
        c.save(); c.translate(W/2,430); c.scale(k,k); c.set_source_rgb(*YEL); rr(c,-300,-60,600,90,45); c.fill(); text(c,"FAIR PRICE FRIDAY",0,4,46,NAVY); c.restore()
    headline(c,["WHAT A","BLOCKED DRAIN","SHOULD COST","IN SYDNEY"],720,118,t,0.2,cols=[WHITE,YEL,WHITE,WHITE],shadow=NAVY)
def d2(c,t):
    logo(c,dark=True)
    text(c,"Most jobs",W/2,520,64,NAVY,alpha=eo(t/0.3))
    v=int(350*eo((t-0.1)/0.9)); headline(c,[f"${v}"],820,280,t,0.0,cols=[NAVY],shadow=WHITE)
    # range bar
    a=eo((t-0.6)/0.5); x0,x1=140,W-140; y=1050
    c.set_source_rgba(*NAVY,a); rr(c,x0,y,(x1-x0)*a,40,20); c.fill()
    if a>0.9:
        px=x0+(x1-x0)*(350-200)/(750-200); c.set_source_rgb(*WHITE); c.arc(px,y+20,34,0,2*math.pi); c.fill(); c.set_source_rgb(*NAVY); c.arc(px,y+20,18,0,2*math.pi); c.fill()
        text(c,"$200",x0,y+120,56,NAVY,anchor="l"); text(c,"$750",x1,y+120,56,NAVY,anchor="r")
    para(c,"Includes the call-out and clearing the blockage.",1300,48,NAVY,t,1.0)
def d3(c,t):
    logo(c)
    headline(c,["YOU'LL PAY","MORE IF..."],440,130,t,cols=[WHITE,YEL])
    for i,s in enumerate(["Tree roots are in the pipe","They need a high-pressure jetter","The pipe is hard to reach"]):
        k=card(c,110,700+i*190,W-220,150,WHITE,t,0.4+i*0.3)
        if k: text(c,s,W/2,700+i*190+92,46,NAVY); card_end(c,k)
def d4(c,t):
    logo(c)
    headline(c,["ASK THIS","FIRST"],520,150,t,cols=[WHITE,YEL])
    k=card(c,110,820,W-220,300,WHITE,t,0.4)
    if k:
        text(c,"“Is the call-out",W/2,940,66,NAVY); text(c,"fee included?”",W/2,1030,66,NAVY); card_end(c,k)
    para(c,"Some quotes leave it out, then add $100+ on the day.",1240,50,SOFT,t,0.9)
def d5(c,t): endcard(c,t,"FAIR PRICE + THE BEST 3","LOCAL PLUMBERS.")
D=[(3.2,d1,BLUE),(3.6,d2,YEL),(3.8,d3,NAVY),(3.6,d4,BLUE),(2.4,d5,NAVY)]

# ---------- Reel E: Sydney homes (coastal rust) ----------
def e1(c,t):
    logo(c)
    headline(c,["WHY HOMES","NEAR THE","BEACH RUST","SO FAST"],620,140,t,cols=[WHITE,WHITE,YEL,YEL],shadow=NAVY)
    para(c,"Bondi. Coogee. Maroubra. Manly.",1280,52,SOFT,t,0.7)
def wave_draw(c,t,y):
    c.set_source_rgba(*WHITE,0.9); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(3):
        c.move_to(80,y+k*70)
        for x in range(80,W-60,20): c.line_to(x,y+k*70+math.sin(x/70+t*4+k)*22)
        c.stroke()
def e2(c,t):
    logo(c); wave_draw(c,t,470)
    for i in range(40):
        ph=((t*0.6)+i/40)%1; x=100+((i*97)%880)+ph*120; y=720-ph*-500
        c.set_source_rgba(*YEL,0.8*(1-ph)); c.arc(x,y,7,0,2*math.pi); c.fill()
    headline(c,["SALT SPRAY"],1180,120,t,0.2,cols=[YEL])
    para(c,"The wind carries salt off the surf and onto everything metal: railings, screws, gates, aircon units.",1320,48,SOFT,t,0.5)
def e3(c,t):
    logo(c,dark=True)
    headline(c,["NORMAL STEEL","CAN RUST IN","MONTHS"],620,120,t,cols=[NAVY,NAVY,BLUE],shadow=WHITE)
    para(c,"Even cheaper stainless steel gets orange spots near the coast.",1080,54,NAVY,t,0.6)
def e4(c,t):
    logo(c)
    headline(c,["THE FIX"],420,150,t,cols=[YEL])
    for i,(a,b) in enumerate([("Ask for 316 stainless","Marine grade. Look for “316”."),("Rinse metal with fresh water","Every few weeks. Salt builds up."),("Check balcony railings","Rust there is a safety issue.")]):
        k=card(c,110,620+i*240,W-220,200,WHITE,t,0.4+i*0.35)
        if k:
            text(c,a,W/2,620+i*240+90,48,NAVY); text(c,b,W/2,620+i*240+150,38,NAVY,"Archivo Medium"); card_end(c,k)
def e5(c,t): endcard(c,t,"RUSTY RAILING?","SNAP IT.")
E=[(3.0,e1,BLUE),(3.6,e2,NAVY),(3.0,e3,YEL),(4.6,e4,BLUE),(2.4,e5,NAVY)]

REELS={'A':(A,"Get Fixed W1 - Dont DIY this.mp4"),'B':(B,"Get Fixed W1 - Fix it in 30 seconds.mp4"),'C':(C,"Get Fixed W1 - What is it.mp4"),
       'D':(D,"Get Fixed W1 - Fair Price Friday.mp4"),'E':(E,"Get Fixed W1 - Sydney homes rust.mp4")}
if __name__=="__main__":
    mode=sys.argv[1]
    if mode=="stills":
        from PIL import Image
        for key,(sc,_) in REELS.items():
            ts=[]; T=0
            for d,f,bg in sc: ts.append(T+d*0.85); T+=d
            ims=[]
            for j,t in enumerate(ts):
                still(sc,t,f"/tmp/s.png"); ims.append(Image.open("/tmp/s.png").resize((270,480)).copy())
            o=Image.new('RGB',(280*len(ims),480),'white')
            for j,im in enumerate(ims): o.paste(im,(j*280,0))
            o.save(f"st_{key}.png")
    else:
        for key in mode:
            sc,name=REELS[key]; print(key,render(sc,name))
