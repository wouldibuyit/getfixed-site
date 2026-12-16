"""End card for The Real House Breaks of Sydney, in Get Fixed branding (real site wordmark: Archivo expanded 900,
"GET" white + "FIXED" yellow, brand blue). Rendered with Playwright so the type matches the website.
usage (from assemble.py): render(out_png, next_name, next_img=None). next_img = the next character's sheet; if it
doesn't exist yet, a mystery silhouette is shown (good for teasing a new housewife)."""
import os, base64, html
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', 'fonts', 'Archivo-wdth.woff2')
DRIP = os.path.join(HERE, '..', 'veo', 'out', 'veo-test-1', 'drip_sheet.png')

def b64(p): return base64.b64encode(open(p, 'rb').read()).decode()

LOGO = os.path.join(HERE, 'neon-logo.png')  # made by: python3 intro.py --still neon-logo.png

def render(out_png, next_name, next_img=None):
    portrait = (f'<div class="pic" style="background-image:url(data:image/png;base64,{b64(next_img)})"></div>'
                if next_img and os.path.exists(next_img) else '<div class="pic mystery">?</div>')
    page = f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:A;src:url(data:font/woff2;base64,{b64(FONT)});font-weight:100 900;font-stretch:62% 125%}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:720px;height:1280px;overflow:hidden;font-family:A;color:#fff;
 background:radial-gradient(ellipse 80% 55% at 50% 62%,#2f45e6 0%,#1F2FC9 45%,#0E1660 100%)}}
.c{{position:absolute;left:0;right:0;text-align:center}}
.wall{{position:absolute;top:0;left:0;right:0;height:640px;
 background:repeating-linear-gradient(0deg,#1c1418 0 54px,#120c10 54px 58px),#1c1418;
 -webkit-mask-image:linear-gradient(#000 82%,transparent)}}
.wall::before{{content:"";position:absolute;inset:0;background:repeating-linear-gradient(90deg,transparent 0 112px,#0c080a 112px 116px);opacity:.55}}
.k{{top:44px;font-weight:800;font-size:20px;letter-spacing:.26em;color:#ffd1ec;text-shadow:0 0 10px #ff3ea5}}
.neon{{position:absolute;top:70px;left:50%;width:440px;margin-left:-220px;height:270px;
 background:url(data:image/png;base64,{b64(LOGO)}) center/contain no-repeat}}
.pic{{position:absolute;top:350px;left:50%;margin-left:-80px;width:160px;height:160px;border-radius:50%;
 background-size:122%;background-position:50% 52%;box-shadow:0 0 0 5px #ffd1ec,0 0 22px 6px #ff3ea5,0 18px 40px rgba(0,0,0,.35)}}
.mystery{{background:radial-gradient(circle at 50% 40%,#3a4bd8,#10196b);color:#FFD23F;font-weight:900;font-size:100px;
 display:flex;align-items:center;justify-content:center;font-stretch:125%}}
.n{{top:532px;font-weight:900;font-stretch:112%;font-size:44px;line-height:1}}
.h{{top:584px;font-weight:500;font-size:22px;color:#DCE0FF;font-style:italic}}
.drip{{position:absolute;top:628px;left:50%;margin-left:-120px;width:240px;height:200px;
 background:url(data:image/png;base64,{b64(DRIP)}) 50% 45%/240px auto no-repeat;
 -webkit-mask-image:radial-gradient(ellipse 50% 50% at 50% 50%,#000 70%,transparent 100%)}}
.q{{top:830px;font-weight:800;font-size:40px}}
.logo{{top:880px;font-weight:900;font-stretch:125%;font-size:84px;letter-spacing:-.01em;line-height:1}}
.logo span{{color:#FFD23F}}
.t{{top:978px;font-weight:700;font-size:24px;color:#E4E7FF}}
.url{{position:absolute;top:1024px;left:50%;transform:translateX(-50%);background:#fff;color:#0E1660;font-weight:900;
 font-stretch:112%;font-size:30px;padding:12px 30px;border-radius:999px;box-shadow:0 0 0 4px #FFD23F}}
.sp{{position:absolute;color:#FFE79A;font-size:22px;opacity:.7}}
</style></head><body>
<div class="wall"></div>
<div class="c k">NEXT WEEK ON</div>
<div class="neon"></div>
{portrait}
<div class="c n">{html.escape(next_name)}</div>
<div class="c h">has something to say…</div>
<div class="drip"></div>
<div class="c q">Need it fixed?</div>
<div class="c logo">GET <span>FIXED</span></div>
<div class="c t">Find it. Snap it. Get fixed.</div>
<div class="url">getfixed.com.au</div>
<div class="sp" style="left:90px;top:700px;font-size:16px">✦</div><div class="sp" style="left:610px;top:690px">✦</div>
</body></html>'''
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 720, 'height': 1280})
        pg.set_content(page); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
        pg.screenshot(path=out_png); b.close()

if __name__ == '__main__':
    import sys
    render(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
