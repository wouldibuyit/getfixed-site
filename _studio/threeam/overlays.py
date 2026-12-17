"""Text overlays for "The 3am Sound" (transparent 1080x1920 PNGs), in the site's Archivo type.
Look: quiet horror-trailer captions, white, small caps tracking, no boxes. Brand only on the last card."""
import os, base64
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', 'fonts', 'Archivo-wdth.woff2')
OUT = os.path.join(HERE, 'build'); os.makedirs(OUT, exist_ok=True)
F = base64.b64encode(open(FONT, 'rb').read()).decode()

BASE = f'''<style>@font-face{{font-family:A;src:url(data:font/woff2;base64,{F});font-weight:100 900;font-stretch:62% 125%}}
*{{margin:0;padding:0}} body{{width:1080px;height:1920px;overflow:hidden;font-family:A;color:#fff;background:transparent}}
.c{{position:absolute;left:80px;right:80px;text-align:center}}
.sh{{text-shadow:0 2px 24px rgba(0,0,0,.9),0 0 3px rgba(0,0,0,.8)}}
.tc{{top:300px;font-weight:600;font-stretch:112%;font-size:40px;letter-spacing:.32em;opacity:.85}}
.tc b{{color:#ff3b30;font-weight:900}}
.big{{font-weight:900;font-stretch:100%;font-size:110px;line-height:1.02;letter-spacing:-.01em}}
.mid{{font-weight:700;font-stretch:100%;font-size:66px;line-height:1.15}}
.y{{color:#FFD23F}}
</style>'''

CARDS = {
 'tc':     '<div class="c tc sh"><b>●</b>&nbsp; 3:07 AM &nbsp;·&nbsp; BONDI</div>',
 'hear':   '<div class="c tc sh"><b>●</b>&nbsp; 3:07 AM &nbsp;·&nbsp; BONDI</div><div class="c big sh" style="top:1180px">Hear that?</div>',
 'ghost':  '<div class="c big sh" style="top:420px">It’s not<br>a ghost.</div>',
 'hammer': '<div class="c big sh" style="top:420px">It’s <span class="y">water<br>hammer.</span></div>',
 'why':    '<div class="c mid sh" style="top:640px">Water stops too fast<br>and slams your pipes.</div>',
 'leak':   '<div class="c mid sh" style="top:640px">Water stops too fast<br>and slams your pipes.</div>'
           '<div class="c mid sh" style="top:900px;opacity:.9">Ignore it and the joints<br>can start to <span class="y">leak.</span></div>',
}

END = f'''<!doctype html><html><head>{BASE}</head><body style="background:radial-gradient(ellipse 85% 55% at 50% 48%,#2f45e6 0%,#1F2FC9 45%,#0E1660 100%)">
<div class="c" style="top:610px;font-weight:800;font-size:72px;line-height:1.1">Got an issue?</div>
<div class="c" style="top:720px;font-weight:900;font-stretch:125%;font-style:italic;letter-spacing:-.03em;font-size:118px;line-height:1;left:0;right:0;white-space:nowrap">GET <span class="y">FIXED</span><svg width="34" height="44" viewBox="0 0 20 26" style="margin-left:6px"><path d="M10 0 C10 0 20 12 20 17 A10 9 0 0 1 0 17 C0 12 10 0 10 0Z" fill="#FFD23F"/></svg></div>
<div class="c" style="top:930px;font-weight:700;font-stretch:112%;font-size:46px;letter-spacing:.08em">Find it. Snap it. <span class="y">Fix it.</span></div>
<div style="position:absolute;top:1060px;left:50%;transform:translateX(-50%);background:#fff;color:#0E1660;font-weight:900;font-stretch:112%;font-size:50px;padding:20px 52px;border-radius:999px;box-shadow:0 0 0 6px #FFD23F;white-space:nowrap">getfixed.com.au</div>
</body></html>'''

with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1920})
    for k, v in CARDS.items():
        pg.set_content(f'<!doctype html><html><head>{BASE}</head><body>{v}</body></html>')
        pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(150)
        pg.screenshot(path=f'{OUT}/{k}.png', omit_background=True)
    pg.set_content(END); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(150)
    pg.screenshot(path=f'{OUT}/end.png')
    b.close()
print('ok')
