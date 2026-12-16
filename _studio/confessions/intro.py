"""3-second title sequence for The Real House Breaks of Sydney: the "Bondi Neon" logo (chosen by Jayden, 16 Dec 2026).
A neon sign on a dark brick wall buzzes on tube by tube; the A in BREAKS sputters, sparks and dies (the house break);
then this episode's housewives pop in under it with their names.
usage: python3 intro.py out.mp4 "Barry the Switchboard=<sheet.png>" "Grant the Grout=<sheet.png>" ...   (star first)
Opener (the default since 17 Dec 2026): python3 intro.py --open open.mp4 "if your house could talk…"
Also: python3 intro.py --still logo.png   renders the finished logo alone (for the end card / profile)."""
import sys, os, base64, html, subprocess, tempfile
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(HERE, '..', 'fonts')
def b64(p): return base64.b64encode(open(p, 'rb').read()).decode()
FPS, SEC = 24, 3.0

def page(cast, still=False, opener=None):
    cards = ''
    n = max(1, len(cast)); size = 230 if n <= 2 else 180
    for k, (name, img) in enumerate(cast):
        first, _, rest = name.partition(' the ')
        cards += (f'<div class="card" data-k="{k}"><div class="pic" style="width:{size}px;height:{size}px;'
                  f'background-image:url(data:image/png;base64,{b64(img)})"></div>'
                  f'<div class="nm">{html.escape(first)}</div><div class="rl">the {html.escape(rest)}</div></div>')
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Mon;src:url(data:font/woff2;base64,{b64(FD+'/Monoton.woff2')})}}
@font-face{{font-family:Yt;src:url(data:font/woff2;base64,{b64(FD+'/Yellowtail.woff2')})}}
@font-face{{font-family:A;src:url(data:font/woff2;base64,{b64(FD+'/Archivo-wdth.woff2')});font-weight:100 900;font-stretch:62% 125%}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:720px;height:1280px;overflow:hidden;position:relative;
 background:repeating-linear-gradient(0deg,#1c1418 0 54px,#120c10 54px 58px),#1c1418}}
body::before{{content:"";position:absolute;inset:0;background:repeating-linear-gradient(90deg,transparent 0 112px,#0c080a 112px 116px);opacity:.55}}
body::after{{content:"";position:absolute;inset:0;background:radial-gradient(ellipse 70% 45% at 50% 34%,rgba(25,227,208,var(--glow,0)) 0%,transparent 70%),radial-gradient(ellipse at 50% 50%,transparent 40%,rgba(0,0,0,.65) 100%)}}
.logo{{position:absolute;top:{'330' if still else ('290' if opener else '170')}px;left:0;right:0;text-align:center;padding:{'40px 0 50px' if still else '0'}}}
.l{{position:relative;display:block}}
.dim,.lit{{display:block}}
.lit{{position:absolute;inset:0}}
.the{{font:104px/1 Yt;transform:rotate(-6deg);margin-bottom:-6px}}
.the .dim{{color:#4a3341}} .the .lit{{color:#ffd1ec;text-shadow:0 0 6px #fff,0 0 18px #ff3ea5,0 0 40px #ff3ea5,0 0 80px #ff3ea5}}
.hb{{font:118px/1.08 Mon}}
.hb .dim{{color:#2c3b3a}} .hb .lit{{color:#c9fff8;text-shadow:0 0 6px #fff,0 0 20px #19e3d0,0 0 46px #19e3d0,0 0 90px #19e3d0}}
.hb .lit span{{transition:none}}
.syd{{font:84px/1 Yt;margin-top:4px}}
.syd .dim{{color:#4a3341}} .syd .lit{{color:#ffd1ec;text-shadow:0 0 6px #fff,0 0 18px #ff3ea5,0 0 40px #ff3ea5}}
.spark{{position:absolute;color:#fff6a0;text-shadow:0 0 18px #ffe600,0 0 40px #ffb300;opacity:0}}
.cast{{position:absolute;top:760px;left:0;right:0;display:flex;justify-content:center;gap:44px}}
.card{{text-align:center;transform:scale(0);opacity:0}}
.pic{{border-radius:50%;background-size:122%;background-position:50% 52%;margin:0 auto;
 box-shadow:0 0 0 5px #ffd1ec,0 0 22px 6px #ff3ea5,0 0 60px 10px rgba(255,62,165,.5)}}
.nm{{margin-top:22px;font:104px/1 Yt;font-size:58px;color:#ffd1ec;text-shadow:0 0 6px #fff,0 0 18px #ff3ea5}}
.rl{{font:800 20px/1 A;letter-spacing:.2em;text-transform:uppercase;color:#c9fff8;text-shadow:0 0 10px #19e3d0;margin-top:4px}}
.tagl{{position:absolute;top:800px;left:0;right:0;text-align:center;font:800 46px A;color:#fff;opacity:0;text-shadow:0 2px 12px rgba(0,0,0,.8)}}
.prod{{position:absolute;bottom:110px;left:0;right:0;text-align:center;font:600 22px A;letter-spacing:.18em;color:#bfb3c4;opacity:0}}
{'body{background:transparent!important}body::before,body::after{display:none}' if still else ''}
</style></head><body>
<div class="logo">
 <div class="l the"><span class="dim">The Real</span><span class="lit" id="the">The Real</span></div>
 <div class="l hb"><span class="dim">HOUSE<br>BREAKS</span><span class="lit"><span id="house">HOUSE</span><br><span id="bre">BRE</span><span id="a">A</span><span id="ks">KS</span></span></div>
 <div class="l syd"><span class="dim">of Sydney</span><span class="lit" id="syd">of Sydney</span></div>
 <div class="spark" id="s1" style="left:372px;top:236px;font-size:62px">✦</div>
 <div class="spark" id="s2" style="left:436px;top:206px;font-size:34px">✦</div>
 <div class="spark" id="s3" style="left:336px;top:290px;font-size:26px">✦</div>
</div>
<div class="cast">{cards}</div>
<div class="prod" id="prod">a Get Fixed production</div>
<div class="tagl" id="tagl">{html.escape(opener or "")}</div>
<script>
const OPEN={'true' if opener else 'false'};
// flicker-on: dark until t0, then a stutter, then steady
function on(t,t0){{ if(t<t0) return 0; const d=t-t0; const pat=[1,0,.9,0,.35,1,.2,1]; const i=Math.floor(d/0.04); return i<pat.length?pat[i]:1; }}
// the A: comes on with BREAKS, then sputters and dies at 1.35 s
function aBright(t){{ const b=on(t,0.55); if(t<1.35) return b; const d=t-1.35; const pat=[0,1,.1,.8,0,.5,0,.25,0]; const i=Math.floor(d/0.05); return i<pat.length?pat[i]:0; }}
function pop(x){{ x=Math.max(0,Math.min(1,x)); return x<1? 1+2.2*Math.pow(x-1,3)+1.2*Math.pow(x-1,2) : 1; }}
window.setT=function(t){{
  const raw=t; if(OPEN) t=t/0.55;
  const set=(id,v)=>document.getElementById(id).style.opacity=v;
  set('the',on(t,0.05)); set('house',on(t,0.35)); set('bre',on(t,0.55)); set('ks',on(t,0.55)); set('a',aBright(t)); set('syd',on(t,0.85));
  document.body.style.setProperty('--glow',(0.10*on(t,0.35)).toFixed(3));
  const sp=(t>1.35&&t<1.9)?Math.max(0,1-(t-1.35)/0.55):0;
  ['s1','s2','s3'].forEach((s,i)=>{{const e=document.getElementById(s); e.style.opacity=sp*(i==0?1:(Math.sin(t*40+i)>0?1:.3)); e.style.transform=`translate(${{(i-1)*30*(1-sp)}}px,${{-40*(1-sp)}}px) scale(${{0.6+0.6*sp}})`;}});
  document.querySelectorAll('.card').forEach(c=>{{const k=+c.dataset.k; const s=pop((t-1.25-k*0.22)/0.4); c.style.transform=`scale(${{s}})`; c.style.opacity=s>0?1:0;}});
  set('prod',OPEN?0:Math.max(0,Math.min(1,(t-1.9)/0.3)));
  set('tagl',OPEN?Math.max(0,Math.min(1,(raw-0.55)/0.25)):0);
}};
</script></body></html>'''

def render_still(out_png):
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 720, 'height': 1280})
        pg.set_content(page([], still=True)); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
        pg.evaluate('setT(2.5)'); pg.evaluate("document.querySelector('.prod').style.display='none'")
        pg.locator('.logo').screenshot(path=out_png, omit_background=True); b.close()

def render(out, cast, opener=None):
    SECS = 2.0 if opener else SEC
    tmp = tempfile.mkdtemp(); n = int(FPS * SECS)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 720, 'height': 1280})
        pg.set_content(page(cast, opener=opener)); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
        for i in range(n):
            pg.evaluate(f'setT({i / FPS})'); pg.screenshot(path=f'{tmp}/f{i:03d}.png')
        b.close()
    # sound: neon hum + a zap on each tube, the A's death crackle, then a sparkly sting as the cast lands
    def zap(t0, d=0.16, a=0.35): return f"{a}*(random(0)*2-1)*exp(-30*(t-{t0}))*between(t,{t0},{t0 + d})"
    hum = "0.05*sin(2*PI*100*t)*between(t,0.05,3)+0.03*sin(2*PI*200*t)*between(t,0.35,3)"
    k = 0.55 if opener else 1.0
    zaps = '+'.join(zap(x * k) for x in (0.05, 0.35, 0.55, 0.85)) + '+' + '+'.join(zap((1.35 + 0.05 * i) * k, 0.05, 0.5) for i in range(0, 8, 2))
    if opener: hum = hum.replace('0.05*sin', '0.03*sin'); zaps = zaps.replace('0.35*', '0.2*').replace('0.5*', '0.3*')
    sting = ("0.18*sin(2*PI*1046.5*t)*exp(-2*(t-1.3))*between(t,1.3,3)+0.15*sin(2*PI*1318.5*t)*exp(-2*(t-1.52))*between(t,1.52,3)"
             "+0.15*sin(2*PI*1568*t)*exp(-1.6*(t-1.74))*between(t,1.74,3)")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{tmp}/f%03d.png',
                    '-f', 'lavfi', '-i', f"aevalsrc='{hum}+{zaps}" + ("" if opener else f"+{sting}") + f"':s=48000:d={SECS}",
                    '-filter_complex', f'[1:a]aformat=channel_layouts=stereo,afade=t=out:st={SECS - 0.4}:d=0.4[a]',
                    '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                    '-r', str(FPS), '-c:a', 'aac', '-ar', '48000', '-t', str(SECS), out], check=True)
    print('ok', out)

if __name__ == '__main__':
    if sys.argv[1] == '--still': render_still(sys.argv[2])
    elif sys.argv[1] == '--open': render(sys.argv[2], [], opener=sys.argv[3])  # 2 s opener: sign + one line saying what the show is
    else: render(sys.argv[1], [a.split('=', 1) for a in sys.argv[2:]])
