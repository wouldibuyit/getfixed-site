import sys, math, random, subprocess, os, numpy as np
from engine import *
import drip as D
from drip import drip, bill, LBLUE, GREY, DGREY, BROWN, MONEY
V='/home/claude/gf-repo/_studio/voice/out'
def talk(on): D.MUTE = not on
def title(c,lines,y,size,t,cols=None,shadow=NAVY): headline(c,lines,y,size,t,cols=cols,shadow=shadow)
def pricecard(c,label,price,y,t,t0,col=YEL,fg=NAVY):
    k=card(c,110,y,W-220,190,col,t,t0)
    if k: text(c,label,W/2,y+70,40,fg,"Archivo Medium"); text(c,price,W/2,y+155,84,fg); card_end(c,k)
def verdict(c,word,col,x,y,t,t0,rot=-0.15,size=120):
    d=t-t0
    if d<0: return
    k=max(0.01,1+2.0*(1-eo(d/0.2))); c.save(); c.translate(x,y); c.rotate(rot); c.scale(k,k)
    font(c,size); w=ext(c,word).x_advance+70; h=size*1.2
    c.set_source_rgb(*col); rr(c,-w/2,-h*0.78,w,h,20); c.fill(); text(c,word,0,0,size,WHITE); c.restore()
# ---------- Terry the Tap (talking-object skit) ----------
def terry(c,x,y,s,T,talking,mood="grump"):
    c.save(); c.translate(x,y); c.scale(s,s)
    chrome=cairo.LinearGradient(-200,0,200,0); chrome.add_color_stop_rgb(0,0.62,0.66,0.74); chrome.add_color_stop_rgb(0.5,0.95,0.96,0.99); chrome.add_color_stop_rgb(1,0.55,0.6,0.7)
    c.new_path(); rr(c,-60,-120,120,420,40); c.set_source(chrome); c.fill_preserve(); c.set_source_rgb(*NAVY); c.set_line_width(8); c.stroke()  # stem
    c.new_path(); rr(c,-230,-280,460,170,85); c.set_source(chrome); c.fill_preserve(); c.set_source_rgb(*NAVY); c.stroke()  # head
    c.new_path(); rr(c,-40,-360,80,90,20); c.set_source(chrome); c.fill_preserve(); c.set_source_rgb(*NAVY); c.stroke()  # handle
    c.new_path(); rr(c,-280,-330,560,40,20); c.set_source(chrome); c.fill_preserve(); c.set_source_rgb(*NAVY); c.stroke()
    # spout
    c.new_path(); rr(c,-300,-180,120,240,50); c.set_source(chrome); c.fill_preserve(); c.set_source_rgb(*NAVY); c.stroke()
    # face on head
    for ex in (-60,60):
        c.new_path(); c.set_source_rgb(1,1,1); c.arc(ex,-215,30,0,2*math.pi); c.fill()
        c.new_path(); c.set_source_rgb(*NAVY); c.arc(ex+6,-210,13,0,2*math.pi); c.fill()
        c.new_path(); c.set_line_width(9); c.move_to(ex-30,-262+(10 if ex<0 else -10)*(mood=="grump")); c.line_to(ex+30,-262-(10 if ex<0 else -10)*(mood=="grump")); c.stroke()
    m=D.mouth_at(T) if talking else 0
    c.new_path(); c.set_source_rgb(0.12,0.05,0.25); c.save(); c.translate(0,-150); c.scale(50+10*m,4+34*m); c.arc(0,0,1,0,2*math.pi); c.restore(); c.fill()
    # moustache
    c.new_path(); c.set_source_rgb(*NAVY); c.save(); c.translate(0,-172); c.scale(70,14); c.arc(0,0,1,math.pi,2*math.pi); c.restore(); c.fill()
    c.restore()
    # drips
    for i in range(3):
        ph=((T*1.4)+i/3)%1; yy=y+s*60+ph*520
        c.new_path(); c.set_source_rgba(*LBLUE,1-ph*0.6); c.arc(x-240*s,yy,16*s+6,0,2*math.pi); c.fill()
def bathroom(c):
    c.set_source_rgb(0.92,0.95,1); c.paint(); c.set_source_rgb(0.84,0.88,0.97); c.set_line_width(4)
    for x in range(0,W,120): c.new_path(); c.move_to(x,0); c.line_to(x,H); c.stroke()
    for y in range(0,H,120): c.new_path(); c.move_to(0,y); c.line_to(W,y); c.stroke()
    c.set_source_rgb(0.98,0.98,1); c.rectangle(0,1350,W,H); c.fill(); c.set_source_rgb(*GREY); c.rectangle(0,1330,W,40); c.fill()
def tap1(c,t):
    bathroom(c); talk(True); terry(c,W/2+60,900,1.0,t,True)
    text(c,"TERRY THE TAP",W/2,260,70,NAVY,alpha=eo(t/0.3))
def tap2(c,t):
    bathroom(c); talk(False); terry(c,W/2+250,820,0.7,t,False,"shock")
    talk(True); drip(c,W/2-250,1320,0.7,t,mood="shock",look=(0.6,-0.4))
    k=max(0.01,back((t-0.4)/0.35)); c.save(); c.translate(W/2,330); c.scale(k,k); text(c,"2,000 L",6,8,170,NAVY); text(c,"2,000 L",0,0,170,BLUE); c.restore()
    text(c,"wasted a month",W/2,450,60,NAVY,alpha=eo((t-0.6)/0.3))
def tap3(c,t):
    bathroom(c); talk(True); terry(c,W/2+60,900,1.0+0.05*math.sin(t*20),t,True,"shock")
    verdict(c,"GET ME A PLUMBER!",RED,W/2,300,t,0.6,rot=-0.06,size=72)
def tap4(c,t):
    c.set_source_rgb(*BLUE); c.paint()
    talk(False); terry(c,W/2+270,800,0.55,t,False,"happy")
    talk(True); drip(c,W/2-240,1150,0.8,t,mood="happy",wave=1.0)
    text(c,"FAIR PRICE IN SYDNEY",W/2,260,56,YEL,alpha=eo(t/0.3))
    headline(c,["$150–$350"],420,150,t,0.2,cols=[WHITE],shadow=NAVY)
    pricecard(c,"Snap it on","getfixed.com.au",1380,t,0.8)
TAP=[(3.0,tap1,WHITE,'w2-tap-terry/T1.mp3'),(3.4,tap2,WHITE,'w2-tap-drip/T2.mp3'),(2.6,tap3,WHITE,'w2-tap-terry/T3.mp3'),(4.0,tap4,BLUE,'w2-tap-drip/T4.mp3'),(2.4,lambda c,t:(talk(False),endcard(c,t,"DRIPPING TAP?","SNAP IT.")),NAVY,None)]
# ---------- Skip it vs Fix it (gutters, split screen) ----------
def house(c,x0,x1,t,state):
    w=x1-x0; cx=(x0+x1)/2
    sky=(0.55,0.6,0.75) if state=="skip" else (0.6,0.8,1.0)
    c.set_source_rgb(*sky); c.rectangle(x0,0,w,H); c.fill()
    if state=="skip":
        rnd=random.Random(7)
        c.set_source_rgba(1,1,1,0.7); c.set_line_width(4)
        for i in range(60):
            x=x0+rnd.random()*w; y=(rnd.random()*H+t*900)%H
            c.new_path(); c.move_to(x,y); c.line_to(x-8,y+40); c.stroke()
    else:
        c.new_path(); c.set_source_rgb(*YEL); c.arc(x1-90,220,60,0,2*math.pi); c.fill()
    # house
    c.set_source_rgb(0.97,0.94,0.88); c.rectangle(cx-200,900,400,420); c.fill()
    c.new_path(); c.set_source_rgb(0.75,0.3,0.25); c.move_to(cx-250,910); c.line_to(cx,690); c.line_to(cx+250,910); c.close_path(); c.fill()
    c.set_source_rgb(*NAVY); rr(c,cx-60,1150,120,170,10); c.fill()
    c.set_source_rgb(0.7,0.85,1); rr(c,cx-160,980,100,90,8); c.fill(); rr(c,cx+60,980,100,90,8); c.fill()
    # gutter
    c.set_source_rgb(*DGREY); rr(c,cx-260,900,520,30,10); c.fill()
    if state=="skip":
        for i in range(7):
            c.new_path(); c.set_source_rgb(0.4,0.5,0.2); c.arc(cx-220+i*70,895,22,math.pi,2*math.pi); c.fill()
        ph=(t*2)%1
        for i in range(5):
            c.new_path(); c.set_source_rgba(*LBLUE,0.8); c.arc(cx-230+i*110,930+((ph+i*0.2)%1)*360,10,0,2*math.pi); c.fill()
    else:
        c.set_source_rgb(*DGREY); rr(c,cx+245,900,24,420,8); c.fill()
    c.set_source_rgb(0.45,0.7,0.35); c.rectangle(x0,1320,w,H-1320); c.fill()
def skip1(c,t):
    house(c,0,W/2,t,"skip"); house(c,W/2,W,t,"fix")
    c.set_source_rgb(*NAVY); c.rectangle(W/2-6,0,12,H); c.fill()
    verdict(c,"SKIP IT",RED,W/4,320,t,0.2,rot=-0.08,size=80); verdict(c,"FIX IT",GREEN,3*W/4,320,t,0.5,rot=0.06,size=80)
    talk(True); drip(c,W/2,1760,0.45,t,look=(0,-0.5))
def skip2(c,t):
    house(c,0,W,t,"skip"); verdict(c,"SKIP IT",RED,W/2,260,t,0,rot=-0.05,size=90)
    pricecard(c,"Roof leak","up to $1,250",1380,t,0.6,col=WHITE,fg=RED)
    pricecard(c,"Ceiling stain","up to $900",1600,t,1.6,col=WHITE,fg=RED)
    talk(True); drip(c,170,1320,0.4,t,mood="shock",look=(0.6,-0.6))
def skip3(c,t):
    house(c,0,W,t,"fix"); verdict(c,"FIX IT",GREEN,W/2,260,t,0,rot=0.05,size=90)
    pricecard(c,"Gutter clean, Sydney","$180–$450",1400,t,0.5)
    talk(True); drip(c,W-170,1320,0.4,t,mood="happy",wave=1.0)
def skip4(c,t): talk(True); endcard(c,t,"SKIP IT OR FIX IT?","SNAP IT."); drip(c,W/2,1700,0.55,t,mood="happy",wave=1.0)
SKIP=[(2.6,skip1,NAVY,'w2-skip/S1.mp3'),(5.2,skip2,NAVY,'w2-skip/S2.mp3'),(3.4,skip3,NAVY,'w2-skip/S3.mp3'),(2.6,skip4,NAVY,'w2-skip/S4.mp3')]
# ---------- Legal or Not? ----------
def board(c,t,item,draw_item):
    c.set_source_rgb(*NAVY); c.paint()
    text(c,"LEGAL OR NOT?",W/2,200,80,YEL)
    k=card(c,110,300,W-220,760,WHITE,t,0.0,r=40)
    if k: draw_item(c,t); para(c,item,960,46,NAVY,1,0,'Archivo Black',maxw=780,lh=1.15); card_end(c,k)
def bottle(c,x,y,col,label,s=1):
    c.save(); c.translate(x,y); c.scale(s,s); c.set_source_rgb(*col); rr(c,-70,-200,140,260,30); c.fill(); rr(c,-30,-260,60,70,12); c.fill()
    c.set_source_rgb(1,1,1); rr(c,-55,-130,110,90,10); c.fill(); text(c,label,0,-70,30,NAVY); c.restore()
def it_soda(c,t):
    bottle(c,W/2-150,780,(0.95,0.95,0.95),"SODA"); bottle(c,W/2+150,780,(0.85,0.92,1),"VINEGAR")
    for i in range(12):
        ph=(t*1.5+i/12)%1; c.new_path(); c.set_source_rgba(0.9,0.95,1,1-ph); c.arc(W/2+math.sin(i*7)*80,820-ph*300,12+ph*20,0,2*math.pi); c.fill()
def it_bleach(c,t):
    bottle(c,W/2-150,780,(0.98,0.98,0.6),"BLEACH"); bottle(c,W/2+150,780,(0.9,0.4,0.3),"DRAIN")
    for i in range(10):
        ph=(t*1.2+i/10)%1; c.new_path(); c.set_source_rgba(0.6,0.85,0.3,0.6*(1-ph)); c.arc(W/2+math.sin(i*3+t)*120,700-ph*300,40+ph*60,0,2*math.pi); c.fill()
def it_switch(c,t):
    c.set_source_rgb(0.95,0.95,0.97); rr(c,W/2-170,420,340,460,30); c.fill(); c.set_source_rgb(*DGREY); c.set_line_width(6); rr(c,W/2-170,420,340,460,30); c.stroke()
    on=(int(t*2)%2)==0; c.set_source_rgb(1,1,1); rr(c,W/2-60,520,120,260,20); c.fill(); c.set_source_rgb(*NAVY); rr(c,W/2-60,520 if on else 650,120,130,20); c.fill()
    c.set_source_rgb(*YEL); c.set_line_width(10)
    for i in range(4):
        a=i*1.6+t*3; c.new_path(); c.move_to(W/2+200+20*math.cos(a),500+20*math.sin(a)); c.line_to(W/2+250+30*math.cos(a),470+30*math.sin(a)); c.stroke()
def leg1(c,t):
    c.set_source_rgb(*YEL); c.paint(); title(c,["LEGAL,","DODGY OR","DEADLY?"],520,150,t,cols=[NAVY,NAVY,RED],shadow=WHITE)
    talk(True); drip(c,W/2,1650,0.8,t,mood="talk",look=(0,-0.4))
def leg2(c,t): board(c,t,"Baking soda + vinegar, slow drain",it_soda); verdict(c,"SAFE",GREEN,W/2,1300,t,1.6); talk(True); drip(c,180,1800,0.4,t,mood="happy")
def leg3(c,t): board(c,t,"Bleach + drain cleaner",it_bleach); verdict(c,"DANGER",RED,W/2,1300,t,1.4); talk(True); drip(c,180,1800,0.4,t,mood="shock")
def leg4(c,t): board(c,t,"Swapping your own light switch",it_switch); verdict(c,"ILLEGAL",RED,W/2,1300,t,1.4); text(c,"NSW fines up to $22,000",W/2,1530,52,YEL,alpha=eo((t-2.2)/0.3)); talk(True); drip(c,180,1800,0.4,t,mood="angry")
def leg5(c,t): talk(True); endcard(c,t,"NOT SURE?","SNAP IT."); drip(c,W/2,1700,0.55,t,mood="happy",wave=1.0)
LEGAL=[(2.8,leg1,YEL,'w2-legal/L1.mp3'),(3.4,leg2,NAVY,'w2-legal/L2.mp3'),(4.0,leg3,NAVY,'w2-legal/L3.mp3'),(4.2,leg4,NAVY,'w2-legal/L4.mp3'),(2.4,leg5,NAVY,'w2-legal/L5.mp3')]
# ---------- Fix It in 60: shower head ----------
def shower(c,t,flow,bag=False):
    bathroom(c)
    c.set_source_rgb(*DGREY); rr(c,W/2+120,300,40,260,16); c.fill(); rr(c,W/2-40,300,200,40,16); c.fill()
    c.save(); c.translate(W/2-40,360); c.rotate(0.35); c.set_source_rgb(0.8,0.83,0.9); rr(c,-110,-20,220,80,30); c.fill(); c.restore()
    rnd=random.Random(3)
    n=int(4+flow*40)
    for i in range(n):
        ph=(t*2.2*(0.6+flow)+rnd.random())%1; x=W/2-120+rnd.random()*160+ph*(-60+120*rnd.random()); y=450+ph*900
        c.new_path(); c.set_source_rgba(*LBLUE,0.9*(1-ph*0.5)); c.set_line_width(6); c.move_to(x,y); c.line_to(x-4,y+30+flow*20); c.stroke()
    if bag:
        c.new_path(); c.set_source_rgba(0.85,0.92,1,0.75); c.save(); c.translate(W/2-40,420); c.scale(150,130); c.arc(0,0,1,0,2*math.pi); c.restore(); c.fill()
        c.set_source_rgb(*RED); c.set_line_width(10); c.new_path(); c.move_to(W/2-150,330); c.line_to(W/2+60,330); c.stroke()
def sh1(c,t): shower(c,t,0.05); talk(True); drip(c,W/2+260,1700,0.6,t,mood="angry",look=(-0.7,-0.6)); title(c,["WEAK","SHOWER?"],1150,140,t,cols=[NAVY,BLUE],shadow=WHITE)
def sh2(c,t):
    c.set_source_rgb(*YEL); c.paint(); title(c,["STEP 1"],300,90,t,cols=[NAVY],shadow=None)
    c.save(); c.translate(W/2,900); c.rotate(math.sin(t*3)*0.05)
    c.set_source_rgba(0.85,0.92,1,0.9); rr(c,-200,-260,400,520,40); c.fill(); c.set_source_rgb(*NAVY); c.set_line_width(8); rr(c,-200,-260,400,520,40); c.stroke()
    lvl=eo(t/1.5); c.set_source_rgba(0.95,0.93,0.8,0.9); rr(c,-190,250-lvl*380,380,lvl*380+5,30); c.fill(); c.restore()
    text(c,"White vinegar in a bag",W/2,1350,60,NAVY); talk(True); drip(c,180,1800,0.45,t,mood="talk")
def sh3(c,t): shower(c,t,0.0,bag=True); title(c,["STEP 2"],1100,90,t,cols=[NAVY],shadow=WHITE); text(c,"Tie it on. Leave 1 hour.",W/2,1250,56,NAVY,alpha=eo(t/0.3)); talk(True); drip(c,W/2+300,1750,0.45,t,mood="happy")
def sh4(c,t): shower(c,t,min(1,t/0.8)); verdict(c,"PRESSURE'S BACK!",GREEN,W/2,1200,t,0.8,size=80); talk(True); drip(c,W/2+290,1750,0.5,t,mood="happy",wave=1.0)
def sh5(c,t): talk(True); endcard(c,t,"STILL WEAK?","SNAP IT."); drip(c,W/2,1700,0.55,t,mood="happy",wave=1.0)
SHOWER=[(3.0,sh1,WHITE,'w2-shower/F1.mp3'),(2.6,sh2,YEL,'w2-shower/F2.mp3'),(3.0,sh3,WHITE,'w2-shower/F3.mp3'),(3.4,sh4,WHITE,'w2-shower/F4.mp3'),(2.4,sh5,NAVY,'w2-shower/F5.mp3')]
# ---------- Satisfying lawn ----------
def lawn(c,t,cut):
    c.set_source_rgb(0.6,0.82,1); c.rectangle(0,0,W,600); c.fill()
    c.set_source_rgb(0.97,0.94,0.88); c.rectangle(80,330,420,270); c.fill(); c.new_path(); c.set_source_rgb(0.75,0.3,0.25); c.move_to(50,340); c.line_to(290,180); c.line_to(530,340); c.close_path(); c.fill()
    rows=8; rh=(H-600)/rows
    for r in range(rows):
        y=600+r*rh; frac=clamp(cut*rows-r)
        c.set_source_rgb(0.3,0.58,0.24); c.rectangle(0,y,W,rh+1); c.fill()
        c.set_source_rgb(*((0.38,0.7,0.3) if r%2 else (0.47,0.78,0.38))); c.rectangle(0,y,W*frac if r%2==0 else W,rh); c.fill()
        if r%2==1 and frac<1: c.set_source_rgb(0.38,0.7,0.3); c.rectangle(W*(1-frac),y,W*frac,rh); c.fill()
        # long grass on uncut part
        rnd=random.Random(r)
        x0,x1=(W*frac,W) if r%2==0 else (0,W*(1-frac))
        for i in range(int((x1-x0)/14)):
            x=x0+i*14+rnd.random()*6; hgt=60+rnd.random()*60
            c.new_path(); c.set_source_rgb(0.22,0.5+rnd.random()*0.15,0.18); c.set_line_width(7); c.move_to(x,y+rh); c.curve_to(x,y+rh-hgt*0.6,x+12*math.sin(t*3+i),y+rh-hgt,x+18*math.sin(t*3+i),y+rh-hgt-10); c.stroke()
        if 0<frac<1:
            mx=W*frac if r%2==0 else W*(1-frac)
            c.set_source_rgb(*RED); rr(c,mx-70,y+rh/2-50,140,90,20); c.fill(); c.set_source_rgb(*NAVY); c.arc(mx-40,y+rh/2+45,18,0,2*math.pi); c.fill(); c.new_path(); c.arc(mx+40,y+rh/2+45,18,0,2*math.pi); c.fill()
            for i in range(8):
                ph=(t*4+i/8)%1; c.new_path(); c.set_source_rgba(0.3,0.6,0.25,1-ph); c.arc(mx+(-1 if r%2==0 else 1)*(-80-ph*120),y+rh/2-ph*80+math.sin(i)*30,6,0,2*math.pi); c.fill()
def m1(c,t): lawn(c,t,0); verdict(c,"WARNING",RED,W/2,360,t,0.1,size=90); text(c,"Extremely satisfying",W/2,520,56,NAVY,alpha=eo((t-0.4)/0.3)); talk(True); drip(c,W-170,560,0.35,t,mood="shock")
def m2(c,t): lawn(c,t,0); title(c,["FROM JUNGLE..."],380,100,t,cols=[NAVY],shadow=WHITE)
def m3(c,t): lawn(c,t,clamp(t/3.4)); title(c,["...TO STRIPES"],380,100,t,cols=[NAVY],shadow=WHITE)
def m4(c,t): lawn(c,t,1.0); pricecard(c,"One-off mow, Sydney","$60–$170",1250,t,0.2,col=WHITE); talk(True); drip(c,W/2,1700,0.5,t,mood="happy",wave=1.0)
def m5(c,t): talk(False); endcard(c,t,"OVERGROWN?","SNAP IT.")
LAWN=[(2.6,m1,WHITE,'w2-lawn/M1.mp3'),(1.6,m2,WHITE,'w2-lawn/M2.mp3'),(3.6,m3,WHITE,'w2-lawn/M3.mp3'),(4.4,m4,WHITE,'w2-lawn/M4.mp3'),(2.2,m5,NAVY,None)]
REELS={'tap':(TAP,'Get Fixed - Terry the Tap skit.mp4'),'skip':(SKIP,'Get Fixed - Skip It or Fix It gutters.mp4'),'legal':(LEGAL,'Get Fixed - Legal or Not.mp4'),'shower':(SHOWER,'Get Fixed - Fix It in 60 shower head.mp4'),'lawn':(LAWN,'Get Fixed - Satisfying lawn.mp4')}
def dur(p): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p],capture_output=True,text=True).stdout)
def run(key,stills=False):
    sc,name=REELS[key]
    paths={i:f'{V}/{v}' for i,(_,_,_,v) in enumerate(sc) if v and os.path.exists(f'{V}/{v}')}
    base=[(d,f,b) for d,f,b,_ in sc]
    if stills:
        D.ENV=np.array([0.6]*5000)
        starts=[];T=0
        for d,_,_ in base: starts.append(T); T+=d
        from PIL import Image
        ims=[]
        for i,(d,_,_) in enumerate(base):
            still(base,starts[i]+d*0.85,'/tmp/s.png'); ims.append(Image.open('/tmp/s.png').resize((216,384)).copy())
        o=Image.new('RGB',(224*len(ims),384),'white')
        for i,im in enumerate(ims): o.paste(im,(i*224,0))
        o.save(f'st_{key}.png'); return
    sc2=fit(base,{i:dur(p) for i,p in paths.items()},pad=0.6)
    starts=[];T=0
    for d,_,_ in sc2: starts.append(T); T+=d
    n=int(T*30)+2; env=np.zeros(n)
    for i,p in paths.items():
        a=load_audio(p); hop=44100//30
        for j in range(len(a)//hop):
            k=int((starts[i]+0.15)*30)+j
            if k<n: env[k]=max(env[k],np.sqrt(np.mean(a[j*hop:(j+1)*hop]**2)))
    env=np.clip(env/(np.percentile(env[env>0],95)+1e-9),0,1); D.ENV=np.convolve(env,[0.25,0.5,0.25],'same')
    def wrap(i,f):
        def g(c,t): D.OFF=starts[i]; f(c,t)
        return g
    sc3=[(d,wrap(i,f),b) for i,(d,f,b) in enumerate(sc2)]
    print(key,round(render(sc3,'voiced/'+name,voice=paths),1))
if __name__=="__main__":
    mode=sys.argv[1]
    for k in sys.argv[2:]: run(k, stills=(mode=="stills"))
