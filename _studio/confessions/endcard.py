"""End card for The Real House Breaks of Sydney, in Get Fixed branding (real site wordmark: Archivo expanded 900,
"GET" white + "FIXED" yellow, brand blue). Rendered with Playwright so the type matches the website.
usage (from assemble.py): render(out_png, next_name, next_img=None). next_img = the next character's sheet; if it
doesn't exist yet, a mystery silhouette is shown (good for teasing a new housewife)."""
import os, base64, html
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', 'fonts', 'Archivo-wdth.woff2')
DRIP = os.path.join(HERE, '..', 'veo', 'out', 'veo-test-1', 'drip_sheet.png')
BRAND = os.path.join(HERE, '..', 'brand', 'getfixed-logo.png')  # official logo (Jayden, 17 Dec 2026): stacked GET / FIXED. with a drop

def b64(p): return base64.b64encode(open(p, 'rb').read()).decode()

LOGO = os.path.join(HERE, 'neon-logo.png')  # made by: python3 intro.py --still neon-logo.png

def render(out_png, next_name, next_img=None):
    # Jayden 26 Dec 2026: the last slide on every video says "Need a tradie? Snap it on Get Fixed, free!",
    # with the official logo and www.getfixed.com.au. Bold, no neon. next_name / next_img are ignored.
    page = f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:A;src:url(data:font/woff2;base64,{b64(FONT)});font-weight:100 900;font-stretch:62% 125%}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:720px;height:1280px;overflow:hidden;font-family:A;color:#fff;padding-bottom:140px;
 background:radial-gradient(ellipse 85% 55% at 50% 45%,#2f45e6 0%,#1F2FC9 45%,#0E1660 100%);
 display:flex;flex-direction:column;align-items:center;justify-content:center;gap:30px}}
.q{{font-weight:900;font-stretch:105%;font-size:75px;letter-spacing:-.01em}}
.s{{font-weight:800;font-stretch:100%;font-size:44px;color:#FFD23F;margin-top:-14px}}
.logo{{width:470px;height:200px;background:url(data:image/png;base64,{b64(BRAND)}) center/contain no-repeat}}
.url{{background:#fff;color:#0E1660;font-weight:900;font-stretch:110%;font-size:43px;padding:15px 38px;border-radius:999px;box-shadow:0 0 0 5px #FFD23F}}
</style></head><body>
<div class="q">Need a tradie?</div>
<div class="s">Snap it on Get Fixed, free!</div>
<div class="logo"></div>
<div class="url">www.getfixed.com.au</div>
</body></html>'''
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 720, 'height': 1280})
        pg.set_content(page); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
        pg.screenshot(path=out_png); b.close()

if __name__ == '__main__':
    import sys
    render(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
