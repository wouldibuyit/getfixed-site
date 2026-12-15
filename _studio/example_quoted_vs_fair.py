import sys, math
from engine import *
def shake(t,t0,amp=14,dur=0.35):
    d=t-t0
    if d<0 or d>dur: return 0,0
    k=(1-d/dur)*amp; return math.sin(d*90)*k, math.cos(d*70)*k
def stamp(c,word,x,y,t,t0,col=RED,rot=-0.18,size=110):
    d=t-t0
    if d<0: return
    k=max(0.01, 1+2.2*(1-eo(d/0.22)))   # starts big, slams down
    a=clamp(d/0.12)
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(k,k)
    font(c,size); e=ext(c,word); w=e.x_advance+60; h=size*1.15
    c.set_line_width(12); c.set_source_rgba(*col,a); rr(c,-w/2,-h*0.78,w,h,18); c.stroke()
    text(c,word,0,0,size,col,alpha=a); c.restore()
def q1(c,t):
    logo(c)
    k=max(0.01,eo(t/0.25)); text(c,"YOU'RE QUOTED",W/2,560,70,SOFT,alpha=k)
    dx,dy=shake(t,0.35)
    if t>0.3:
        s=max(0.01,back((t-0.3)/0.3,2.6)); c.save(); c.translate(W/2+dx,900+dy); c.scale(s,s); text(c,"$1,800",8,10,250,NAVY if False else (0.05,0.07,0.3)); text(c,"$1,800",0,0,250,YEL); c.restore()
    para(c,"to clear a blocked drain in Bondi.",1100,60,WHITE,t,0.7,"Archivo Black")
def q2(c,t):
    logo(c,dark=True)
    headline(c,["IS THAT","FAIR?"],560,190,t,cols=[NAVY,NAVY],shadow=WHITE)
    # meter
    cx,cy,R=W/2,1330,300
    c.set_line_width(46); c.set_line_cap(cairo.LINE_CAP_BUTT)
    for a0,a1,col in [(math.pi,1.4*math.pi,GREEN),(1.4*math.pi,1.65*math.pi,(0.95,0.6,0.1)),(1.65*math.pi,2*math.pi,RED)]:
        c.new_path(); c.set_source_rgb(*col); c.arc(cx,cy,R,a0,a1); c.stroke()
    swing=math.sin(t*7)*0.5*max(0,1-t/1.6)
    ang=math.pi+ (0.15+0.75*clamp((t-0.3)/1.2)+swing*0.2)*math.pi
    c.new_path(); c.set_source_rgb(*NAVY); c.set_line_width(16); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(cx,cy); c.line_to(cx+math.cos(ang)*(R-40),cy+math.sin(ang)*(R-40)); c.stroke()
    c.new_path(); c.arc(cx,cy,30,0,2*math.pi); c.fill()
    text(c,"FAIR",cx-R+20,cy+80,44,GREEN,anchor="l"); text(c,"RIP-OFF",cx+R-10,cy+80,44,RED,anchor="r")
def q3(c,t):
    logo(c)
    text(c,"FAIR PRICE IN SYDNEY",W/2,420,58,YEL,alpha=eo(t/0.3))
    headline(c,["$200–$750"],640,170,t,0.15,cols=[WHITE],shadow=NAVY)
    para(c,"Most jobs land around $350.",760,58,SOFT,t,0.5,"Archivo Black")
    # the quote, crossed out
    if t>0.9:
        a=eo((t-0.9)/0.3); text(c,"$1,800",W/2,1150,170,(0.75,0.78,0.95),alpha=a)
        if t>1.2:
            p=eo((t-1.2)/0.25); c.set_source_rgb(*RED); c.set_line_width(18); c.move_to(W/2-300,1100); c.line_to(W/2-300+600*p,1100-40*p); c.stroke()
    stamp(c,"OVERPRICED",W/2,1380,t,1.5)
def q4(c,t):
    logo(c)
    headline(c,["IT ONLY COSTS","MORE IF..."],440,110,t,cols=[WHITE,YEL])
    for i,s in enumerate(["Tree roots are in the pipe","They need a camera inspection","The pipe needs repair or relining"]):
        k=card(c,110,650+i*190,W-220,150,WHITE,t,0.35+i*0.3)
        if k: text(c,s,W/2,650+i*190+92,44,NAVY); card_end(c,k)
    para(c,"Ask them to show you why.",1290,56,YEL,t,1.4,"Archivo Black")
def q5(c,t):
    logo(c,dark=True)
    headline(c,["GOT A","QUOTE?"],560,190,t,cols=[NAVY,BLUE],shadow=WHITE)
    para(c,"Comment the job and the price. We'll tell you if it's fair.",920,62,NAVY,t,0.4,"Archivo Black",maxw=900)
    # comment bubble
    k=card(c,140,1200,W-280,170,WHITE,t,0.9,r=40)
    if k:
        text(c,"e.g. Hot water, Coogee, $2,400",W/2,1300,46,NAVY,"Archivo Medium"); card_end(c,k)
def q6(c,t): endcard(c,t,"KNOW THE FAIR PRICE","BEFORE YOU CALL.")
SC=[(3.0,q1,BLUE),(2.6,q2,YEL),(4.0,q3,BLUE),(3.8,q4,NAVY),(3.4,q5,YEL),(2.4,q6,NAVY)]
if __name__=="__main__":
    from PIL import Image
    ts=[2.6,5.0,9.2,12.8,16.2,18.6]; ims=[]
    for t in ts: still(SC,t,'/tmp/s.png'); ims.append(Image.open('/tmp/s.png').resize((270,480)).copy())
    o=Image.new('RGB',(280*6,480),'white')
    for i,im in enumerate(ims): o.paste(im,(i*280,0))
    o.save('qvf_st.png')
