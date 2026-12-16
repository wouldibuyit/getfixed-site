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

def render(out_png, next_name, next_img=None):
    portrait = (f'<div class="pic" style="background-image:url(data:image/png;base64,{b64(next_img)})"></div>'
                if next_img and os.path.exists(next_img) else '<div class="pic mystery">?</div>')
    page = f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:A;src:url(data:font/woff2;base64,{b64(FONT)});font-weight:100 900;font-stretch:62% 125%}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:720px;height:1280px;overflow:hidden;font-family:A;color:#fff;
 background:radial-gradient(ellipse 80% 55% at 50% 62%,#2f45e6 0%,#1F2FC9 45%,#0E1660 100%)}}
.c{{position:absolute;left:0;right:0;text-align:center}}
.k{{top:70px;font-weight:800;font-size:22px;letter-spacing:.22em;color:#FFD23F}}
.s{{top:102px;font-weight:700;font-size:17px;letter-spacing:.18em;color:#C5CAF5}}
.pic{{position:absolute;top:150px;left:50%;margin-left:-105px;width:210px;height:210px;border-radius:50%;
 background-size:122%;background-position:50% 52%;box-shadow:0 0 0 6px #FFD23F,0 18px 40px rgba(0,0,0,.35)}}
.mystery{{background:radial-gradient(circle at 50% 40%,#3a4bd8,#10196b);color:#FFD23F;font-weight:900;font-size:130px;
 display:flex;align-items:center;justify-content:center;font-stretch:125%}}
.n{{top:388px;font-weight:900;font-stretch:112%;font-size:50px;line-height:1}}
.h{{top:448px;font-weight:500;font-size:24px;color:#DCE0FF;font-style:italic}}
.rule{{position:absolute;top:510px;left:200px;right:200px;height:2px;background:linear-gradient(90deg,transparent,#FFD23F,transparent)}}
.drip{{position:absolute;top:522px;left:50%;margin-left:-150px;width:300px;height:250px;
 background:url(data:image/png;base64,{b64(DRIP)}) 50% 45%/300px auto no-repeat;
 -webkit-mask-image:radial-gradient(ellipse 50% 50% at 50% 50%,#000 70%,transparent 100%)}}
.q{{top:770px;font-weight:800;font-size:40px}}
.logo{{top:822px;font-weight:900;font-stretch:125%;font-size:84px;letter-spacing:-.01em;line-height:1}}
.logo span{{color:#FFD23F}}
.t{{top:922px;font-weight:700;font-size:24px;color:#E4E7FF}}
.url{{position:absolute;top:972px;left:50%;transform:translateX(-50%);background:#fff;color:#0E1660;font-weight:900;
 font-stretch:112%;font-size:30px;padding:12px 30px;border-radius:999px;box-shadow:0 0 0 4px #FFD23F}}
.sp{{position:absolute;color:#FFE79A;font-size:22px;opacity:.7}}
</style></head><body>
<div class="c k">NEXT WEEK ON</div>
<div class="c s">THE REAL HOUSE BREAKS OF SYDNEY</div>
{portrait}
<div class="c n">{html.escape(next_name)}</div>
<div class="c h">has something to say…</div>
<div class="rule"></div>
<div class="drip"></div>
<div class="c q">Need it fixed?</div>
<div class="c logo">GET <span>FIXED</span></div>
<div class="c t">Find it. Snap it. Get fixed.</div>
<div class="url">getfixed.com.au</div>
<div class="sp" style="left:120px;top:190px">✦</div><div class="sp" style="left:580px;top:250px;font-size:30px">✦</div>
<div class="sp" style="left:90px;top:640px;font-size:16px">✦</div><div class="sp" style="left:610px;top:600px">✦</div>
</body></html>'''
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 720, 'height': 1280})
        pg.set_content(page); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
        pg.screenshot(path=out_png); b.close()

if __name__ == '__main__':
    import sys
    render(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
