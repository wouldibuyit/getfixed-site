import sys, math, random, subprocess, os, numpy as np
from engine import *
LBLUE=(0.42,0.62,1.0); GREY=(0.86,0.88,0.93); DGREY=(0.55,0.58,0.68); BROWN=(0.45,0.33,0.18); MONEY=(0.35,0.72,0.35)
ENV=None; FPS_=30; OFF=0.0; MUTE=False
def mouth_at(T):
    if ENV is None or MUTE: return 0.0
    i=int((T+OFF)*FPS_); return float(ENV[i]) if 0<=i<len(ENV) else 0.0
def drip(c,x,y,s,T,mood="talk",look=(0,0),wave=0.0,squash=0.0):
    """Original mascot: a water droplet. x,y = bottom centre."""
    c.save(); c.translate(x,y)
    sq=squash; c.scale(s*(1+sq*0.12), s*(1-sq*0.12))
    # body
    c.new_path(); c.move_to(0,-330)
    c.curve_to(60,-230,160,-150,160,-60); c.curve_to(160,30,90,90,0,90)
    c.curve_to(-90,90,-160,30,-160,-60); c.curve_to(-160,-150,-60,-230,0,-330); c.close_path()
    g=cairo.LinearGradient(-160,-330,160,90); g.add_color_stop_rgb(0,*LBLUE); g.add_color_stop_rgb(1,*BLUE)
    c.set_source(g); c.fill_preserve(); c.set_source_rgb(*NAVY); c.set_line_width(10); c.stroke()
    # shine
    c.new_path(); c.set_source_rgba(1,1,1,0.55); c.save(); c.translate(-80,-140); c.rotate(-0.5); c.scale(1,2.2); c.arc(0,0,18,0,2*math.pi); c.restore(); c.fill()
    # eyes
    blink = (T%3.1)<0.12
    for ex in (-55,55):
        c.new_path()
        if blink:
            c.set_source_rgb(*NAVY); c.set_line_width(8); c.move_to(ex-26,-95); c.line_to(ex+26,-95); c.stroke(); continue
        big=1.35 if mood=="shock" else 1.0
        c.save(); c.translate(ex,-95); c.scale(big,big)
        c.set_source_rgb(1,1,1); c.save(); c.scale(1,1.25); c.arc(0,0,30,0,2*math.pi); c.restore(); c.fill()
        c.set_source_rgb(*NAVY); c.arc(look[0]*10,look[1]*10+4,14 if mood!="shock" else 9,0,2*math.pi); c.fill()
        c.set_source_rgb(1,1,1); c.arc(look[0]*10+5,look[1]*10-2,4,0,2*math.pi); c.fill()
        c.restore()
    # brows
    c.set_source_rgb(*NAVY); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for ex,sgn in ((-55,1),(55,-1)):
        c.new_path()
        if mood=="angry": c.move_to(ex-28,-150-sgn*8); c.line_to(ex+28,-150+sgn*8)
        elif mood=="shock": c.move_to(ex-26,-165); c.line_to(ex+26,-170 if sgn>0 else -165)
        else: c.move_to(ex-24,-148); c.curve_to(ex-8,-156,ex+8,-156,ex+24,-148)
        c.stroke()
    # mouth (lip-sync)
    m=mouth_at(T); c.new_path()
    if mood=="happy" and m<0.08:
        c.set_line_width(9); c.arc(0,-30,40,0.15*math.pi,0.85*math.pi); c.stroke()
    else:
        h=6+70*m + (30 if mood=="shock" else 0); w=36+18*m
        c.set_source_rgb(0.12,0.05,0.25); c.save(); c.translate(0,-25); c.scale(w,h/2 if h>0 else 1); c.arc(0,0,1,0,2*math.pi); c.restore(); c.fill()
        if h>30:
            c.set_source_rgb(0.95,0.35,0.45); c.save(); c.translate(0,-25+h*0.28); c.scale(w*0.55,h*0.18); c.arc(0,0,1,0,math.pi); c.restore(); c.fill()
    # arms
    c.set_source_rgb(*NAVY); c.set_line_width(14)
    for side in (-1,1):
        c.new_path(); sx=side*150
        if side==1 and wave:
            a=-1.2+math.sin(T*12)*0.45*wave
            ex,ey=sx+90*math.cos(a), -20+90*math.sin(a)
        else:
            ex,ey=sx+side*55, 40
        c.move_to(sx,-30); c.line_to(ex,ey); c.stroke()
        c.set_source_rgb(1,1,1); c.arc(ex,ey,22,0,2*math.pi); c.fill_preserve(); c.set_source_rgb(*NAVY); c.set_line_width(7); c.stroke(); c.set_line_width(14)
    c.restore()
def bubbles(c,x0,x1,ytop,T,n=14,col=(0.6,0.48,0.3)):
    rnd=random.Random(5)
    for i in range(n):
        ph=(T*0.9+rnd.random())%1; x=x0+rnd.random()*(x1-x0); y=ytop+30-ph*60
        c.new_path(); c.set_source_rgba(*col,0.8*(1-ph)); c.arc(x,y,8+rnd.random()*14,0,2*math.pi); c.fill()
def sink(c,T,level):
    # wall tiles
    c.set_source_rgb(0.93,0.95,1); c.rectangle(0,0,W,1150); c.fill()
    c.set_source_rgb(0.84,0.87,0.96); c.set_line_width(4)
    for x in range(0,W,135): c.new_path(); c.move_to(x,0); c.line_to(x,1150); c.stroke()
    for y in range(0,1150,135): c.new_path(); c.move_to(0,y); c.line_to(W,y); c.stroke()
    # tap
    c.set_source_rgb(*DGREY); rr(c,W/2-25,560,50,200,20); c.fill(); rr(c,W/2-25,560,190,50,25); c.fill()
    # drip falling
    ph=(T*1.3)%1; c.new_path(); c.set_source_rgb(*LBLUE); c.arc(W/2+140,640+ph*300,12,0,2*math.pi); c.fill()
    # bench
    c.set_source_rgb(0.98,0.98,1); c.rectangle(0,1150,W,H-1150); c.fill()
    c.set_source_rgb(*GREY); c.rectangle(0,1120,W,60); c.fill()
    # basin
    c.new_path(); c.set_source_rgb(*DGREY); c.save(); c.translate(W/2,1150); c.scale(380,95); c.arc(0,0,1,0,2*math.pi); c.restore(); c.fill()
    c.new_path(); c.set_source_rgb(0.97,0.98,1); c.save(); c.translate(W/2,1150); c.scale(350,78); c.arc(0,0,1,0,2*math.pi); c.restore(); c.fill()
    # gross water
    if level>0:
        c.new_path(); c.set_source_rgba(*BROWN,0.85); c.save(); c.translate(W/2,1150+10-level*10); c.scale(330*min(1,0.6+level*0.4),60*min(1,0.5+level*0.5)); c.arc(0,0,1,0,2*math.pi); c.restore(); c.fill()
        bubbles(c,W/2-250,W/2+250,1130-level*10,T)
def bill(c,x,y,rot,s=1):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s)
    c.set_source_rgb(*MONEY); rr(c,-80,-42,160,84,8); c.fill()
    c.set_source_rgb(0.2,0.5,0.22); c.set_line_width(5); rr(c,-70,-32,140,64,6); c.stroke()
    text(c,"$",0,18,52,(0.15,0.42,0.18)); c.restore()
def invoice(c,x,y,rot,s,T,stamped):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s)
    c.set_source_rgba(0,0,0,0.15); rr(c,-250+14,-330+18,500,660,20); c.fill()
    c.set_source_rgb(1,1,1); rr(c,-250,-330,500,660,20); c.fill()
    text(c,"QUOTE",0,-240,64,NAVY); c.set_source_rgb(*GREY)
    for i in range(5): rr(c,-190,-170+i*55,380-(i%2)*120,20,10); c.fill()
    text(c,"Clear blocked drain",0,170,34,DGREY,"Archivo Medium")
    text(c,"$1,800",0,270,110,RED)
    c.restore()
def drip_scenes():
    def s1(c,t):
        lvl=min(1,t/2.0); sink(c,t,lvl)
        up=eo((t-0.2)/0.5); bob=math.sin(t*6)*8
        drip(c,W/2,1060-up*260+bob,0.9,t,mood="angry",look=(0,-0.3),squash=math.sin(t*10)*0.3*(1-up))
        k=max(0.01,back((t-0.1)/0.35)); c.save(); c.translate(W/2,330); c.scale(k,k); text(c,"BLOCKED",6,8,150,NAVY); text(c,"BLOCKED",0,0,150,RED); c.restore()
        text(c,"DRAIN?!",W/2,470,110,NAVY,alpha=eo((t-0.3)/0.3))
    def s2(c,t):
        c.set_source_rgb(*YEL); c.paint()
        # rays
        c.save(); c.translate(W/2,760); c.rotate(t*0.4)
        for i in range(16):
            c.new_path(); c.set_source_rgba(1,1,1,0.25); c.move_to(0,0); c.arc(0,0,1400,i*2*math.pi/16,i*2*math.pi/16+0.12); c.close_path(); c.fill()
        c.restore()
        k=eo(t/0.4); invoice(c,W/2,700+(1-k)*900,-0.08+(1-k)*0.6,1.0,t,True)
        for i in range(9):
            ph=t*0.9+i*0.37; bill(c,(i*131+t*220)%(W+200)-100, 1700-((ph*520)%1500), ph*2.2, 0.9)
        drip(c,W/2-280,1720,0.62,t,mood="shock",look=(0.6,-0.6),squash=0.3*math.sin(t*14)*max(0,1-t))
        stamp_t=t-0.9
        if stamp_t>0:
            kk=max(0.01,1+1.8*(1-eo(stamp_t/0.2))); c.save(); c.translate(W/2+170,1160); c.rotate(-0.25); c.scale(kk,kk)
            c.set_source_rgb(*RED); c.set_line_width(12); rr(c,-210,-80,420,110,16); c.stroke(); text(c,"WHAT?!",0,0,90,RED); c.restore()
    def s3(c,t):
        c.set_source_rgb(*BLUE); c.paint()
        # confetti
        rnd=random.Random(2)
        for i in range(60):
            x=rnd.random()*W; sp=0.5+rnd.random(); y=((t*300*sp+rnd.random()*H)%H)
            c.save(); c.translate(x,y); c.rotate(t*3*sp+i); c.set_source_rgb(*[YEL,WHITE,LBLUE,MONEY][i%4]); c.rectangle(-9,-5,18,10); c.fill(); c.restore()
        text(c,"FAIR PRICE IN SYDNEY",W/2,330,56,YEL,alpha=eo(t/0.3))
        # big price tag
        k=max(0.01,back((t-0.15)/0.45)); c.save(); c.translate(W/2,640); c.rotate(math.sin(t*2.5)*0.05); c.scale(k,k)
        c.new_path(); c.move_to(-330,-150); c.line_to(250,-150); c.line_to(360,0); c.line_to(250,150); c.line_to(-330,150); c.close_path()
        c.set_source_rgb(*YEL); c.fill_preserve(); c.set_source_rgb(*NAVY); c.set_line_width(10); c.stroke()
        c.new_path(); c.set_source_rgb(*BLUE); c.arc(300,0,22,0,2*math.pi); c.fill()
        text(c,"$200–$750",-60,34,88,NAVY); c.restore()
        text(c,"Most jobs: about $350",W/2,900,60,WHITE,alpha=eo((t-0.7)/0.3))
        drip(c,W/2,1600,0.85,t,mood="happy",look=(0,-0.4),wave=1.0)
    def s4(c,t):
        c.set_source_rgb(*NAVY); c.paint()
        pw,ph=560,960; px=W/2-pw/2; py=380
        k=eo(t/0.4)
        c.save(); c.translate(0,(1-k)*1000)
        c.set_source_rgb(0.05,0.07,0.25); rr(c,px,py,pw,ph,70); c.fill(); c.set_source_rgb(*WHITE); rr(c,px+22,py+22,pw-44,ph-44,52); c.fill()
        c.save(); rr(c,px+22,py+22,pw-44,ph-44,52); c.clip()
        font(c,46); a_=ext(c,"GET "); b_=ext(c,"FIXED"); x0=W/2-(a_.x_advance+b_.x_advance)/2
        c.set_source_rgb(*NAVY); c.move_to(x0,py+130); c.show_text("GET "); c.set_source_rgb(*BLUE); c.move_to(x0+a_.x_advance,py+130); c.show_text("FIXED")
        for i in range(3):
            kk=eo((t-0.8-i*0.25)/0.3)
            if kk>0:
                yy=py+200+i*200+(1-kk)*120; c.set_source_rgba(*SOFT,kk); rr(c,px+50,yy,pw-100,170,24); c.fill()
                c.set_source_rgba(*YEL,kk); c.arc(px+110,yy+85,36,0,2*math.pi); c.fill()
                text(c,"Plumber",px+170,yy+75,34,NAVY,"Archivo Black","l",alpha=kk); text(c,"Checked",px+170,yy+120,26,DGREY,"Archivo Medium","l",alpha=kk)
                c.set_source_rgba(*GREEN,kk); rr(c,px+pw-180,yy+55,110,60,30); c.fill(); text(c,"Call",px+pw-125,yy+97,30,WHITE,alpha=kk)
        c.restore(); c.restore()
        fl=1-clamp(abs(t-0.55)/0.15)
        drip(c,W/2-330,1640,0.6,t,mood="happy",look=(0.7,-0.5))
        if fl>0: c.set_source_rgba(1,1,1,fl*0.9); c.paint()
        headline(c,["SNAP IT."],250,130,t,0.0,cols=[YEL])
    def s5(c,t):
        endcard(c,t)
        drip(c,W/2,1700,0.55,t,mood="happy",wave=1.0)
    return [s1,s2,s3,s4,s5]
if __name__=="__main__":
    V='/home/claude/gf-repo/_studio/voice/out/drip-1'
    fns=drip_scenes(); bgs=[WHITE,YEL,BLUE,NAVY,NAVY]
    if sys.argv[1]=="stills":
        ENV=np.array([0.7]*3000)
        globals()['ENV']=ENV
        sc=[(3.0,f,b) for f,b in zip(fns,bgs)]
        from PIL import Image
        ims=[]
        for t in (1.8,4.6,7.6,10.8,13.5):
            still(sc,t,'/tmp/s.png'); ims.append(Image.open('/tmp/s.png').resize((270,480)).copy())
        o=Image.new('RGB',(280*5,480),'white')
        for i,im in enumerate(ims): o.paste(im,(i*280,0))
        o.save('drip_st.png'); sys.exit()
    def dur(p): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p],capture_output=True,text=True).stdout)
    paths={i:f'{V}/D{i+1}.mp3' for i in range(5)}
    base=[3.0,3.2,4.0,4.0,2.6]
    sc=fit([(d,f,b) for d,f,b in zip(base,fns,bgs)],{i:dur(p) for i,p in paths.items()},pad=0.6)
    starts=[];T=0
    for d,_,_ in sc: starts.append(T); T+=d
    n=int(T*FPS_)+2; env=np.zeros(n)
    for i,p in paths.items():
        a=load_audio(p); hop=44100//FPS_
        for j in range(len(a)//hop):
            k=int((starts[i]+0.15)*FPS_)+j
            if k<n: env[k]=max(env[k],np.sqrt(np.mean(a[j*hop:(j+1)*hop]**2)))
    env=np.clip(env/ (np.percentile(env[env>0],95)+1e-9),0,1); env=np.convolve(env,[0.25,0.5,0.25],'same')
    globals()['ENV']=env
    import engine; engine_frame=engine.frame
    # mouth needs global time: wrap each scene fn
    def wrap(i,f):
        def g(c,t):
            globals()['OFF']=starts[i]; f(c,t)
        return g
    sc=[(d,wrap(i,f),b) for i,(d,f,b) in enumerate(sc)]
    print(render(sc,'voiced/Get Fixed - Drip cartoon 1 blocked drain.mp4',voice=paths))
